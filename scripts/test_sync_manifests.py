"""Tests for sync_manifests.py. Run: python scripts/test_sync_manifests.py"""
import contextlib
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import sync_manifests  # noqa: E402

AUTHOR = {"name": "D", "email": "d@x"}
SKILL = "---\nname: s\ndescription: A skill.\n---\n\n# S\n\nBody.\n"


def write(root, rel, text):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="")


def run(args):
    """Run main(args) and return (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = sync_manifests.main(args)
    return code, out.getvalue(), err.getvalue()


class SyncTestCase(unittest.TestCase):
    def make_root(self, plugins, skills=None):
        """Write a Claude Code marketplace and plugin manifests for `plugins` (dicts with name and optional category, version, description, author) plus `skills` (path -> text)."""
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        entries = []
        for p in plugins:
            name = p["name"]
            entry = {"name": name, "source": f"./plugins/{name}", "description": f"Plugin {name}"}
            if "category" in p:
                entry["category"] = p["category"]
            entries.append(entry)
            manifest = {"name": name, "description": p.get("description", f"Plugin {name}"), "version": p.get("version", "1.2.3")}
            if p.get("author", True):
                manifest["author"] = dict(AUTHOR)
            write(root, f"plugins/{name}/.claude-plugin/plugin.json", json.dumps(manifest))
        marketplace = {"name": "syntraq", "owner": dict(AUTHOR), "metadata": {"description": "M"}, "plugins": entries}
        write(root, ".claude-plugin/marketplace.json", json.dumps(marketplace))
        for rel, text in (skills or {}).items():
            write(root, rel, text)
        return root

    def read(self, root, rel):
        return (root / rel).read_bytes().decode("utf-8")

    def sync(self, root):
        code, _, err = run(["--root", str(root)])
        self.assertEqual(code, 0, err)


class GeneratedManifestTests(SyncTestCase):
    def test_agent_plugin_fields(self):
        root = self.make_root([{"name": "p"}])
        self.sync(root)
        data = json.loads(self.read(root, "plugins/p/plugin.json"))
        self.assertEqual(list(data), ["$schema", "name", "version", "description", "author", "repository", "license"])
        self.assertEqual(data["author"], {"name": "D"})
        self.assertEqual(data["$schema"], sync_manifests.AGENT_PLUGINS_SCHEMA)
        self.assertEqual(data["version"], "1.2.3")

    def test_agent_plugin_without_author(self):
        root = self.make_root([{"name": "p", "author": False}])
        self.sync(root)
        self.assertNotIn("author", json.loads(self.read(root, "plugins/p/plugin.json")))

    def test_cursor_plugin_fields(self):
        root = self.make_root([{"name": "p"}])
        self.sync(root)
        data = json.loads(self.read(root, "plugins/p/.cursor-plugin/plugin.json"))
        self.assertEqual(list(data), ["name", "version", "description", "author", "repository", "license", "skills"])
        self.assertEqual(data["author"], AUTHOR)
        self.assertEqual(data["skills"], "./skills/")
        self.assertNotIn("$schema", data)

    def test_hermes_yaml(self):
        root = self.make_root([{"name": "p", "description": 'Say: "hi"'}])
        self.sync(root)
        self.assertEqual(self.read(root, "plugins/p/.hermes-plugin/plugin.yaml"), 'name: "p"\nversion: "1.2.3"\ndescription: "Say: \\"hi\\""\nauthor: "D"\n')

    def load_hermes_init(self, root):
        spec = importlib.util.spec_from_file_location("hermes_init_under_test", root / "plugins/p/.hermes-plugin/__init__.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_hermes_init_registers_skills(self):
        skills = {
            "plugins/p/skills/b/SKILL.md": "---\nname: b\ndescription: Plain\n---\nBody\n",
            "plugins/p/skills/a/SKILL.md": '---\nname: a\ndescription: "Say: hi"\n---\nBody\n',
        }
        root = self.make_root([{"name": "p"}], skills)
        self.sync(root)
        calls = []

        class Ctx:
            def register_skill(self, name, path, description=""):
                calls.append((name, path, description))

        self.load_hermes_init(root).register(Ctx())
        self.assertEqual([c[0] for c in calls], ["a", "b"])
        self.assertIsInstance(calls[0][1], Path)
        self.assertEqual(calls[0][1].resolve(), (root / "plugins/p/skills/a/SKILL.md").resolve())
        self.assertEqual(calls[0][2], "Say: hi")

    def test_hermes_init_without_skills(self):
        root = self.make_root([{"name": "p"}])
        self.sync(root)
        with self.assertRaisesRegex(RuntimeError, "skills/ folder not found"):
            self.load_hermes_init(root).register(object())

    def test_codex_marketplace(self):
        root = self.make_root([{"name": "p", "category": "development"}, {"name": "q", "category": "productivity"}])
        self.sync(root)
        data = json.loads(self.read(root, ".agents/plugins/marketplace.json"))
        self.assertEqual(data["name"], "syntraq")
        self.assertEqual(data["interface"], {"displayName": "Syntraq"})
        self.assertEqual([e["name"] for e in data["plugins"]], ["p", "q"])
        self.assertEqual(data["plugins"][0]["source"], {"source": "local", "path": "./plugins/p"})
        self.assertEqual(data["plugins"][1]["source"], {"source": "local", "path": "./plugins/q"})
        for entry in data["plugins"]:
            self.assertEqual(entry["policy"], sync_manifests.CODEX_POLICY)
        self.assertEqual([e["category"] for e in data["plugins"]], ["Developer Tools", "Productivity"])

    def test_codex_category_default(self):
        root = self.make_root([{"name": "p"}, {"name": "q", "category": "education"}])
        self.sync(root)
        data = json.loads(self.read(root, ".agents/plugins/marketplace.json"))
        self.assertEqual([e["category"] for e in data["plugins"]], ["Developer Tools", "Developer Tools"])

    def test_cursor_marketplace(self):
        root = self.make_root([{"name": "p"}])
        self.sync(root)
        data = json.loads(self.read(root, ".cursor-plugin/marketplace.json"))
        self.assertEqual(data["name"], "syntraq")
        self.assertEqual(data["owner"], AUTHOR)
        self.assertEqual(data["metadata"], {"description": "M"})
        self.assertEqual(data["plugins"], [{"name": "p", "source": "./plugins/p", "description": "Plugin p"}])


class SyncAndCheckTests(SyncTestCase):
    def test_write_then_check_in_sync(self):
        root = self.make_root([{"name": "p"}, {"name": "q"}])
        code, out, _ = run(["--root", str(root)])
        self.assertEqual(code, 0)
        self.assertEqual(out.count("wrote "), 10)
        self.assertIn("10 file(s) written.", out)
        code, out, _ = run(["--check", "--root", str(root)])
        self.assertEqual(code, 0)
        self.assertIn("OK: manifests in sync.", out)

    def test_check_reports_stale_and_writes_nothing(self):
        root = self.make_root([{"name": "p"}])
        self.sync(root)
        generated = ("plugins/p/plugin.json", "plugins/p/.cursor-plugin/plugin.json", "plugins/p/.hermes-plugin/plugin.yaml")
        before = {rel: self.read(root, rel) for rel in generated}
        write(root, "plugins/p/.claude-plugin/plugin.json", json.dumps({"name": "p", "description": "Plugin p", "version": "9.9.9", "author": AUTHOR}))
        code, out, _ = run(["--check", "--root", str(root)])
        self.assertEqual(code, 1)
        for rel in generated:
            self.assertIn(f"out of date: {rel}", out)
        self.assertIn("run python scripts/sync_manifests.py", out.splitlines())
        for rel in generated:
            self.assertEqual(self.read(root, rel), before[rel])

    def test_check_missing_file(self):
        root = self.make_root([{"name": "p"}, {"name": "q"}])
        code, out, _ = run(["--check", "--root", str(root)])
        self.assertEqual(code, 1)
        printed = {line[len("out of date: "):] for line in out.splitlines() if line.startswith("out of date: ")}
        self.assertEqual(printed, set(sync_manifests.expected_files(root)))
        self.assertEqual(len(printed), 10)

    def test_crlf_is_in_sync(self):
        root = self.make_root([{"name": "p"}])
        self.sync(root)
        path = root / "plugins/p/plugin.json"
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        code, out, _ = run(["--check", "--root", str(root)])
        self.assertEqual(code, 0, out)

    def test_written_files_use_lf(self):
        root = self.make_root([{"name": "p"}], {"plugins/p/skills/s/SKILL.md": SKILL})
        self.sync(root)
        for rel in sync_manifests.expected_files(root):
            self.assertNotIn(b"\r", (root / rel).read_bytes(), rel)

    def test_write_only_changes_stale(self):
        root = self.make_root([{"name": "p"}])
        self.sync(root)
        paths = [root / rel for rel in sync_manifests.expected_files(root)]
        old = 1_000_000_000_000_000_000
        for p in paths:
            os.utime(p, ns=(old, old))
        code, out, _ = run(["--root", str(root)])
        self.assertEqual(code, 0)
        self.assertIn("OK: manifests in sync.", out)
        self.assertEqual([p.stat().st_mtime_ns for p in paths], [old] * len(paths))

    def test_source_errors(self):
        def no_marketplace(root):
            (root / ".claude-plugin/marketplace.json").unlink()

        def no_version(root):
            write(root, "plugins/p/.claude-plugin/plugin.json", json.dumps({"name": "p", "description": "d"}))

        def bad_json(root):
            write(root, "plugins/p/.claude-plugin/plugin.json", "{not json")

        scenarios = [
            ("not found", no_marketplace, "sync_manifests: .claude-plugin/marketplace.json: not found\n"),
            ("missing version", no_version, "missing 'version'"),
            ("invalid JSON", bad_json, "invalid JSON"),
        ]
        for label, break_it, expected in scenarios:
            with self.subTest(label):
                root = self.make_root([{"name": "p"}])
                break_it(root)
                code, _, err = run(["--root", str(root)])
                self.assertEqual(code, 2)
                if expected.endswith("\n"):
                    self.assertEqual(err, expected)
                else:
                    self.assertIn(expected, err)

    def test_source_outside_repo(self):
        parent = self.make_root([{"name": "outer"}])
        root = parent / "repo"
        root.mkdir()
        write(root, ".claude-plugin/marketplace.json", json.dumps({"name": "m", "plugins": [{"name": "x", "source": "../x", "description": "d"}]}))
        write(parent, "x/.claude-plugin/plugin.json", json.dumps({"name": "x", "description": "d", "version": "1.0.0"}))
        before = sorted(p.relative_to(parent).as_posix() for p in parent.rglob("*"))
        code, _, err = run(["--root", str(root)])
        self.assertEqual(code, 2)
        self.assertIn("outside the repository", err)
        self.assertEqual(sorted(p.relative_to(parent).as_posix() for p in parent.rglob("*")), before)
        for source in ("/abs/x", "./plugins/../../x"):
            with self.subTest(source):
                write(root, ".claude-plugin/marketplace.json", json.dumps({"name": "m", "plugins": [{"name": "x", "source": source, "description": "d"}]}))
                code, _, err = run(["--root", str(root)])
                self.assertEqual(code, 2)
                self.assertIn("outside the repository", err)

    def test_plugins_not_a_list(self):
        root = self.make_root([{"name": "p"}])
        write(root, ".claude-plugin/marketplace.json", json.dumps({"name": "m", "plugins": {"a": 1}}))
        code, _, err = run(["--root", str(root)])
        self.assertEqual(code, 2)
        self.assertIn("'plugins' must be a list", err)

    def test_plugin_entry_not_an_object(self):
        root = self.make_root([{"name": "p"}])
        write(root, ".claude-plugin/marketplace.json", json.dumps({"name": "m", "plugins": ["p"]}))
        code, _, err = run(["--root", str(root)])
        self.assertEqual(code, 2)
        self.assertIn("plugin entry must be an object", err)

    def test_source_json_not_utf8(self):
        root = self.make_root([{"name": "p"}])
        (root / "plugins/p/.claude-plugin/plugin.json").write_bytes(b'{"name": "\xff"}')
        code, _, err = run(["--root", str(root)])
        self.assertEqual(code, 2)
        self.assertIn("plugins/p/.claude-plugin/plugin.json: not UTF-8", err)

    def test_source_json_unreadable(self):
        root = self.make_root([{"name": "p"}])
        path = root / "plugins/p/.claude-plugin/plugin.json"
        path.unlink()
        path.mkdir()
        code, _, err = run(["--root", str(root)])
        self.assertEqual(code, 2)
        self.assertIn("cannot read", err)

    def test_skill_not_utf8(self):
        root = self.make_root([{"name": "p"}])
        skill = root / "plugins/p/skills/s/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_bytes(b"---\nname: s\n---\n\xff\n")
        code, _, err = run(["--root", str(root)])
        self.assertEqual(code, 2)
        self.assertIn("plugins/p/skills/s/SKILL.md: not UTF-8", err)

    def test_generated_file_not_utf8_is_stale(self):
        root = self.make_root([{"name": "p"}])
        self.sync(root)
        (root / "plugins/p/plugin.json").write_bytes(b"\xff\xfe")
        code, out, _ = run(["--check", "--root", str(root)])
        self.assertEqual(code, 1)
        self.assertIn("out of date: plugins/p/plugin.json", out)

    def test_repo_is_in_sync(self):
        code, out, err = run(["--check"])
        self.assertEqual(code, 0, out + err)


class NotesTests(SyncTestCase):
    path = "plugins/p/skills/s/SKILL.md"

    def test_notes_appended(self):
        root = self.make_root([{"name": "p"}], {self.path: "---\nname: s\n---\nbody\n\n\n"})
        self.sync(root)
        self.assertEqual(self.read(root, self.path), "---\nname: s\n---\nbody" + "\n\n" + sync_manifests.notes_block())

    def test_notes_replaced_in_place(self):
        old = f"---\nname: s\n---\nbody\n\n{sync_manifests.NOTES_START}\nold\n{sync_manifests.NOTES_END}\nafter\n"
        root = self.make_root([{"name": "p"}], {self.path: old})
        self.sync(root)
        self.assertEqual(self.read(root, self.path), "---\nname: s\n---\nbody\n\n" + sync_manifests.notes_block() + "after\n")

    def test_notes_idempotent(self):
        root = self.make_root([{"name": "p"}], {self.path: SKILL})
        self.sync(root)
        first = self.read(root, self.path)
        self.sync(root)
        self.assertEqual(self.read(root, self.path), first)
        code, _, _ = run(["--check", "--root", str(root)])
        self.assertEqual(code, 0)

    def test_notes_stale_detected(self):
        root = self.make_root([{"name": "p"}], {self.path: SKILL})
        code, out, _ = run(["--check", "--root", str(root)])
        self.assertEqual(code, 1)
        self.assertIn(f"out of date: {self.path}", out)

    def test_notes_start_without_end(self):
        root = self.make_root([{"name": "p"}], {self.path: SKILL + sync_manifests.NOTES_START + "\n"})
        code, _, err = run(["--root", str(root)])
        self.assertEqual(code, 2)
        self.assertIn("without", err)

    def test_notes_keep_frontmatter(self):
        root = self.make_root([{"name": "p"}], {self.path: SKILL})
        self.sync(root)
        head = SKILL.split("\n---\n", 1)[0] + "\n---\n"
        self.assertTrue(self.read(root, self.path).startswith(head))


if __name__ == "__main__":
    unittest.main()
