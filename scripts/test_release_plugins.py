"""Tests for release_plugins.py. Run: python scripts/test_release_plugins.py"""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import release_plugins  # noqa: E402

GIT_ID = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
PLUGIN_JSON = "plugins/p/.claude-plugin/plugin.json"


def make_repo(files):
    """Write `files` (path -> text) into a fresh git repository and return its root."""
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    make_repo.keep.append(tmp)
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    return root


make_repo.keep = []


def commit_all(root, message):
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    subprocess.run(["git", *GIT_ID, "commit", "-q", "-m", message], cwd=root, check=True)
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=True).stdout.strip()


def write(root, name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def set_version(root, version):
    write(root, PLUGIN_JSON, json.dumps({"name": "p", "version": version}))


def changelog(*sections):
    text = "# Histórico de versões — p\n\nMudanças de cada versão do plugin `p`.\n"
    for version, date, body in sections:
        text += f"\n## {version} ({date})\n\n{body}\n"
    return text


def new_repo(version="1.0.0", with_changelog=None):
    files = {".claude-plugin/marketplace.json": json.dumps({"plugins": [{"name": "p", "source": "./plugins/p"}]})}
    files[PLUGIN_JSON] = json.dumps({"name": "p", "version": version})
    if with_changelog:
        files["plugins/p/CHANGELOG.md"] = with_changelog
    root = make_repo(files)
    return root, commit_all(root, "first")


class EntryCommitsTests(unittest.TestCase):
    def test_entry_commits_first_appearance(self):
        root, first = new_repo("1.0.0")
        write(root, "other.txt", "x")
        commit_all(root, "second")
        set_version(root, "1.1.0")
        third = commit_all(root, "third")
        self.assertEqual(release_plugins.entry_commits(root, PLUGIN_JSON), {"1.0.0": first, "1.1.0": third})


class PlanTests(unittest.TestCase):
    def test_plan_lists_untagged_versions(self):
        root, first = new_repo("1.0.0")
        set_version(root, "1.1.0")
        second = commit_all(root, "second")
        write(root, "plugins/p/CHANGELOG.md", changelog(("1.1.0", "2026-02-01", "New."), ("1.0.0", "2026-01-01", "First.")))
        commit_all(root, "changelog")
        subprocess.run(["git", *GIT_ID, "tag", "-a", "p-v1.0.0", first, "-m", "p 1.0.0"], cwd=root, check=True)
        releases, errors = release_plugins.plan(root)
        self.assertEqual(errors, [])
        self.assertEqual(
            releases,
            [
                release_plugins.Release("p", "1.0.0", first, "First.", "p-v1.0.0", True),
                release_plugins.Release("p", "1.1.0", second, "New.", "p-v1.1.0", False),
            ],
        )

    def test_plan_missing_version_errors(self):
        root, _ = new_repo("1.0.0", changelog(("1.1.0", "2026-02-01", "New."), ("1.0.0", "2026-01-01", "First.")))
        releases, errors = release_plugins.plan(root)
        self.assertEqual([r.version for r in releases], ["1.0.0"])
        self.assertEqual(len(errors), 1)
        self.assertIn("p 1.1.0: no commit", errors[0])

    def test_plan_ignores_plugin_without_changelog(self):
        root, _ = new_repo("1.0.0")
        self.assertEqual(release_plugins.plan(root), ([], []))


class PublishTests(unittest.TestCase):
    release = release_plugins.Release("p", "1.0.0", "abc123", "Notes.", "p-v1.0.0", False)

    def fake_run(self, view_code):
        calls = []

        def run(command, **kwargs):
            calls.append((command, kwargs.get("input")))
            code = view_code if command[:3] == ["gh", "release", "view"] else 0
            return SimpleNamespace(returncode=code, stderr="")

        return run, calls

    def test_publish_commands(self):
        run, calls = self.fake_run(1)
        self.assertEqual(release_plugins.publish([self.release], run), [])
        self.assertEqual(
            calls,
            [
                (["git", "tag", "-a", "p-v1.0.0", "abc123", "-m", "p 1.0.0"], None),
                (["git", "push", "origin", "p-v1.0.0"], None),
                (["gh", "release", "view", "p-v1.0.0"], None),
                (["gh", "release", "create", "p-v1.0.0", "--title", "p 1.0.0", "--notes-file", "-", "--latest=false", "--verify-tag"], "Notes."),
            ],
        )

    def test_publish_existing_release_skipped(self):
        run, calls = self.fake_run(0)
        self.assertEqual(release_plugins.publish([self.release._replace(tag_exists=True)], run), [])
        self.assertEqual([c[0] for c in calls], [["gh", "release", "view", "p-v1.0.0"]])

    def test_publish_failure_is_reported_and_continues(self):
        calls = []

        def run(command, **kwargs):
            calls.append(command)
            failed = command[:2] == ["git", "push"] and command[-1] == "p-v1.0.0"
            return SimpleNamespace(returncode=1 if failed else 0, stderr="denied" if failed else "")

        second = self.release._replace(version="1.1.0", tag="p-v1.1.0")
        errors = release_plugins.publish([self.release, second], run)
        self.assertEqual(len(errors), 1)
        self.assertIn("p-v1.0.0: git push origin p-v1.0.0 failed: denied", errors[0])
        self.assertIn(["git", "tag", "-a", "p-v1.1.0", "abc123", "-m", "p 1.1.0"], calls)


class MainTests(unittest.TestCase):
    def test_main_dry_run(self):
        root, first = new_repo("1.0.0", changelog(("1.0.0", "2026-01-01", "First.")))
        buffer = io.StringIO()
        with mock.patch.object(release_plugins, "ROOT", root), contextlib.redirect_stdout(buffer):
            code = release_plugins.main([])
        self.assertEqual(code, 0)
        lines = buffer.getvalue().splitlines()
        self.assertEqual(lines[0], f"p-v1.0.0 -> {first[:7]}")
        self.assertEqual(lines[1], "1 release(s) to create (dry run; pass --publish to create them).")


if __name__ == "__main__":
    unittest.main()
