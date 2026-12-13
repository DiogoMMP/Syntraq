"""Tests for lint_skills.py. Run: python scripts/test_lint_skills.py"""
import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import lint_skills  # noqa: E402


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


def plugin_files(name="p", version="1.0.0"):
    return {
        ".claude-plugin/marketplace.json": json.dumps({"plugins": [{"name": name, "source": f"./plugins/{name}"}]}),
        f"plugins/{name}/.claude-plugin/plugin.json": json.dumps({"name": name, "version": version}),
    }


def changelog_file(name="p", version="1.0.0"):
    text = f"# Histórico de versões — {name}\n\nMudanças de cada versão do plugin `{name}`.\n\n## {version} (2026-01-01)\n\nPrimeira versão.\n"
    return {f"plugins/{name}/CHANGELOG.md": text}


def skill(description, name="a"):
    return {f"plugins/p/skills/{name}/SKILL.md": f"---\nname: {name}\ndescription: {description}\n---\n\n# Skill\n"}


def trigger_eval(name="a"):
    return {
        f"plugins/p/evals/{name}--trigger/prompt.md": "---\nmax_turns: 3\nallowed_tools: [Read, Glob, Grep, Skill]\n---\n\nDo it.\n",
        f"plugins/p/evals/{name}--trigger/graders/skill-fired.md": f"---\ntype: tool_used\ntool: Skill\ninput_match: '\"skill\"\\s*:\\s*\"(?:[\\w-]+:)?{name}\"'\n---\n",
    }


class ManifestTests(unittest.TestCase):
    def test_manifests_ok(self):
        self.assertEqual(lint_skills.check_manifests(make_repo(plugin_files())), [])

    def test_manifests_invalid_json(self):
        root = make_repo({".claude-plugin/marketplace.json": "{"})
        problems = lint_skills.check_manifests(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("invalid JSON", problems[0].message)

    def test_manifests_unlisted_folder(self):
        files = plugin_files()
        files["plugins/q/.claude-plugin/plugin.json"] = json.dumps({"name": "q", "version": "1.0.0"})
        problems = lint_skills.check_manifests(make_repo(files))
        self.assertEqual(len(problems), 1)
        self.assertIn("not listed", problems[0].message)

    def test_manifests_name_mismatch(self):
        files = plugin_files()
        files["plugins/p/.claude-plugin/plugin.json"] = json.dumps({"name": "other", "version": "1.0.0"})
        problems = lint_skills.check_manifests(make_repo(files))
        self.assertEqual(len(problems), 1)
        self.assertIn("differs from the marketplace entry", problems[0].message)

    def test_manifests_bad_version(self):
        problems = lint_skills.check_manifests(make_repo(plugin_files(version="1.0")))
        self.assertEqual(len(problems), 1)
        self.assertIn("not MAJOR.MINOR.PATCH", problems[0].message)


class FrontmatterTests(unittest.TestCase):
    def test_frontmatter_ok(self):
        self.assertEqual(lint_skills.check_frontmatter(make_repo(skill("Does X."))), [])

    def test_frontmatter_missing(self):
        root = make_repo({"plugins/p/skills/a/SKILL.md": "# No frontmatter\n"})
        problems = lint_skills.check_frontmatter(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("missing YAML frontmatter", problems[0].message)

    def test_frontmatter_name_mismatch(self):
        root = make_repo({"plugins/p/skills/a/SKILL.md": "---\nname: b\ndescription: Does X.\n---\n"})
        problems = lint_skills.check_frontmatter(root)
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0].line, 2)
        self.assertIn("differs from the folder", problems[0].message)


    def test_frontmatter_quoted_name_ok(self):
        root = make_repo({"plugins/p/skills/a/SKILL.md": '---\nname: "a"\ndescription: Does X.\n---\n'})
        self.assertEqual(lint_skills.check_frontmatter(root), [])

    def test_frontmatter_no_name(self):
        root = make_repo({"plugins/p/skills/a/SKILL.md": "---\ndescription: Does X.\n---\n"})
        problems = lint_skills.check_frontmatter(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("no 'name'", problems[0].message)

    def test_frontmatter_no_description(self):
        root = make_repo({"plugins/p/skills/a/SKILL.md": "---\nname: a\n---\n"})
        problems = lint_skills.check_frontmatter(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("no 'description'", problems[0].message)

    def test_frontmatter_bom_ok(self):
        root = make_repo({"plugins/p/skills/a/SKILL.md": "\ufeff---\nname: a\ndescription: Does X.\n---\n"})
        self.assertEqual(lint_skills.check_frontmatter(root), [])
        self.assertEqual(lint_skills.check_descriptions(root), [])

    def test_frontmatter_trailing_space_on_fences_ok(self):
        root = make_repo({"plugins/p/skills/a/SKILL.md": "---  \nname: a\ndescription: Does X.\n---  \n"})
        self.assertEqual(lint_skills.check_frontmatter(root), [])


class DescriptionTests(unittest.TestCase):
    def test_description_quoted_1024_passes(self):
        root = make_repo(skill('"' + "a" * 1024 + '"'))
        self.assertEqual(lint_skills.check_descriptions(root), [])

    def test_description_1025_fails(self):
        root = make_repo(skill('"' + "a" * 1025 + '"'))
        problems = lint_skills.check_descriptions(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("1025 characters", problems[0].message)

    def test_description_block_fails(self):
        root = make_repo({"plugins/p/skills/a/SKILL.md": "---\nname: a\ndescription: >\n  Does X.\n---\n"})
        problems = lint_skills.check_descriptions(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("block description", problems[0].message)

    def test_description_unquoted_colon_fails(self):
        root = make_repo(skill("Does X: then Y"))
        problems = lint_skills.check_descriptions(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("unquoted description contains ': '", problems[0].message)

    def test_description_quoted_colon_passes(self):
        root = make_repo(skill('"Does X: then Y"'))
        self.assertEqual(lint_skills.check_descriptions(root), [])

    def test_description_unquoted_colon_without_space_passes(self):
        root = make_repo(skill("Does X, e.g. 'http://host'"))
        self.assertEqual(lint_skills.check_descriptions(root), [])


    def test_description_pipe_block_fails(self):
        root = make_repo({"plugins/p/skills/a/SKILL.md": "---\nname: a\ndescription: |\n  Does X.\n---\n"})
        problems = lint_skills.check_descriptions(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("block description", problems[0].message)

    def test_description_single_quoted_1024_passes(self):
        root = make_repo(skill("'" + "a" * 1024 + "'"))
        self.assertEqual(lint_skills.check_descriptions(root), [])

    def test_description_escaped_quote_counted_unescaped(self):
        # 1023 characters plus one escaped quote: 1024 once unescaped, 1026 raw.
        root = make_repo(skill('"' + "a" * 1023 + '\\"' + '"'))
        self.assertEqual(lint_skills.check_descriptions(root), [])


class LinkTests(unittest.TestCase):
    def test_links_ok(self):
        root = make_repo({"README.md": "[x](docs/a.md#top)\n", "docs/a.md": "Text.\n"})
        self.assertEqual(lint_skills.check_links(root), [])

    def test_links_broken(self):
        root = make_repo({"README.md": "[x](docs/nope.md)\n"})
        problems = lint_skills.check_links(root)
        self.assertEqual(len(problems), 1)
        self.assertIn("broken link", problems[0].message)

    def test_links_skill_example_ignored(self):
        root = make_repo({"plugins/p/skills/a/SKILL.md": "[x](attempts/01.md)\n"})
        self.assertEqual(lint_skills.check_links(root), [])

    def test_links_skill_reference_broken(self):
        root = make_repo({"plugins/p/skills/a/SKILL.md": "[x](references/nope.md)\n"})
        self.assertEqual(len(lint_skills.check_links(root)), 1)

    def test_links_in_code_ignored(self):
        text = "Inline `[x](docs/nope.md)` here.\n\n```\n[x](docs/nope.md)\n```\n"
        self.assertEqual(lint_skills.check_links(make_repo({"README.md": text})), [])


    def test_links_ignored_targets(self):
        text = "[x](#top)\n\n[x](https://a.b/c)\n\n[x](<a b>)\n"
        self.assertEqual(lint_skills.check_links(make_repo({"README.md": text})), [])

    def test_links_percent_encoded_path(self):
        root = make_repo({"README.md": "[x](docs/a%20b.md)\n", "docs/a b.md": "Text.\n"})
        self.assertEqual(lint_skills.check_links(root), [])

    def test_links_skill_parent_reference_broken(self):
        root = make_repo({"plugins/p/skills/a/SKILL.md": "[x](../references/nope.md)\n"})
        self.assertEqual(len(lint_skills.check_links(root)), 1)

    def test_links_untracked_file_checked(self):
        root = make_repo({"README.md": "Text.\n"})
        (root / "new.md").write_text("[x](nope.md)\n", encoding="utf-8")
        problems = lint_skills.check_links(root)
        self.assertEqual([p.path for p in problems], ["new.md"])

    def test_links_non_ascii_folder_checked(self):
        root = make_repo({"\u00e9/x.md": "[x](nope.md)\n"})
        problems = lint_skills.check_links(root)
        self.assertEqual([p.path for p in problems], ["\u00e9/x.md"])


class HardWrapTests(unittest.TestCase):
    def test_hard_wrap_detected(self):
        problems = lint_skills.check_hard_wraps(make_repo({"README.md": "First line\nsecond line\n"}))
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0].line, 2)

    def test_list_continuation_ok(self):
        text = "- item\n  continuation\n\nParagraph.\n"
        self.assertEqual(lint_skills.check_hard_wraps(make_repo({"README.md": text})), [])

    def test_code_block_ignored(self):
        text = "```\nline one\nline two\n```\n"
        self.assertEqual(lint_skills.check_hard_wraps(make_repo({"README.md": text})), [])

    def test_frontmatter_not_counted(self):
        text = "---\nname: a\ndescription: b\n---\n\nParagraph.\n"
        self.assertEqual(lint_skills.check_hard_wraps(make_repo({"README.md": text})), [])

    def test_template_excluded(self):
        files = {"templates/x.md": "First line\nsecond line\n", "docs/my-Template.md": "A\nB\n"}
        self.assertEqual(lint_skills.check_hard_wraps(make_repo(files)), [])

    def test_nested_fence(self):
        text = "````\n```\nline one\n````\n\nParagraph.\n"
        self.assertEqual(lint_skills.check_hard_wraps(make_repo({"README.md": text})), [])


    def test_hard_wrap_non_ascii_folder_checked(self):
        root = make_repo({"\u00e9/x.md": "First line\nsecond line\n"})
        problems = lint_skills.check_hard_wraps(root)
        self.assertEqual([p.path for p in problems], ["\u00e9/x.md"])

    def test_hard_wrap_unicode_line_separator_not_a_wrap(self):
        root = make_repo({"README.md": "First line\u2028second line\n"})
        self.assertEqual(lint_skills.check_hard_wraps(root), [])

    def test_hard_wrap_crlf_line_numbers(self):
        root = make_repo({"README.md": "Ok.\r\n\r\nFirst\r\nsecond\r\n"})
        problems = lint_skills.check_hard_wraps(root)
        self.assertEqual([p.line for p in problems], [4])

    def test_nested_fence_inner_prose_ignored(self):
        text = "````\n```\nline one\nline two\n````\n\nParagraph.\n"
        self.assertEqual(lint_skills.check_hard_wraps(make_repo({"README.md": text})), [])


class WordSyncTests(unittest.TestCase):
    SCRIPT = "plugins/reports/scripts/sync_word_skill.py"

    def test_word_sync_no_script(self):
        self.assertEqual(lint_skills.check_word_sync(make_repo({"README.md": "Text.\n"})), [])

    def test_word_sync_script_fails(self):
        root = make_repo({self.SCRIPT: "import sys\nsys.exit(1)\n"})
        problems = lint_skills.check_word_sync(root)
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0].check, "word-sync")

    def test_word_sync_script_passes(self):
        root = make_repo({self.SCRIPT: "import sys\nsys.exit(0)\n"})
        self.assertEqual(lint_skills.check_word_sync(root), [])


GIT_ID = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]


def commit_all(root, message):
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    subprocess.run(["git", *GIT_ID, "commit", "-q", "-m", message], cwd=root, check=True)


class ChangelogTests(unittest.TestCase):
    def changelog(self, name="p", *sections, title=None):
        text = (title or f"# Histórico de versões — {name}") + f"\n\nMudanças de cada versão do plugin `{name}`.\n"
        for version, date, body in sections:
            text += f"\n## {version} ({date})\n\n{body}\n"
        return text

    def repo(self, version, text):
        files = plugin_files(version=version)
        files["plugins/p/CHANGELOG.md"] = text
        return make_repo(files)

    def test_changelog_missing_fails(self):
        problems = lint_skills.check_changelogs(make_repo(plugin_files()))
        self.assertEqual([(p.path, p.line, p.check) for p in problems], [("plugins/p/CHANGELOG.md", 0, "changelog")])
        self.assertIn("missing CHANGELOG.md", problems[0].message)

    def test_changelog_ok(self):
        text = self.changelog("p", ("1.1.0", "2026-02-01", "Text."), ("1.0.0", "2026-01-01", "First."))
        self.assertEqual(lint_skills.check_changelogs(self.repo("1.1.0", text)), [])

    def test_changelog_wrong_title(self):
        text = self.changelog("p", ("1.0.0", "2026-01-01", "Text."), title="# Histórico de versões — q")
        problems = lint_skills.check_changelogs(self.repo("1.0.0", text))
        self.assertEqual([(p.line, p.check) for p in problems], [(1, "changelog")])

    def test_changelog_bad_heading(self):
        for heading in ("## v1.1.0", "## 1.1.0 - 2026-01-01"):
            text = self.changelog("p", ("1.0.0", "2026-01-01", "Text.")) + f"\n{heading}\n\nText.\n"
            problems = lint_skills.check_changelogs(self.repo("1.0.0", text))
            self.assertEqual(len(problems), 1)
            self.assertEqual(problems[0].line, text.splitlines().index(heading) + 1)
            self.assertIn("bad version heading", problems[0].message)

    def test_changelog_top_not_current(self):
        text = self.changelog("p", ("1.1.0", "2026-02-01", "Text."))
        problems = lint_skills.check_changelogs(self.repo("1.2.0", text))
        self.assertEqual(len(problems), 1)
        self.assertIn("plugin.json is at 1.2.0", problems[0].message)

    def test_changelog_order(self):
        text = self.changelog("p", ("1.0.0", "2026-01-01", "Text."), ("1.1.0", "2026-02-01", "Text."))
        problems = lint_skills.check_changelogs(self.repo("1.0.0", text))
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0].line, text.splitlines().index("## 1.1.0 (2026-02-01)") + 1)
        self.assertIn("not lower", problems[0].message)

    def test_changelog_duplicate(self):
        text = self.changelog("p", ("1.0.0", "2026-01-01", "Text."), ("1.0.0", "2026-01-01", "Text."))
        problems = lint_skills.check_changelogs(self.repo("1.0.0", text))
        self.assertEqual(len(problems), 1)
        self.assertIn("not lower", problems[0].message)

    def test_changelog_empty_section(self):
        text = self.changelog("p", ("1.0.0", "2026-01-01", ""))
        problems = lint_skills.check_changelogs(self.repo("1.0.0", text))
        self.assertEqual(len(problems), 1)
        self.assertIn("has no text", problems[0].message)

    def test_changelog_heading_in_code_block_ignored(self):
        text = self.changelog("p", ("1.0.0", "2026-01-01", "Text.\n\n```markdown\n## qualquer coisa\n```"))
        self.assertEqual(lint_skills.check_changelogs(self.repo("1.0.0", text)), [])


class EvalTests(unittest.TestCase):
    def repo(self, extra=None, with_trigger=True):
        files = plugin_files()
        files.update(changelog_file())
        files.update(skill("Does X."))
        if with_trigger:
            files.update(trigger_eval())
        files.update(extra or {})
        return make_repo(files)

    def test_trigger_present_passes(self):
        self.assertEqual(lint_skills.check_evals(self.repo()), [])

    def test_trigger_missing_fails(self):
        problems = lint_skills.check_evals(self.repo(with_trigger=False))
        self.assertEqual([(p.path, p.check) for p in problems], [("plugins/p/skills/a/SKILL.md", "evals")])
        self.assertIn("no trigger eval", problems[0].message)

    def test_trigger_grader_for_other_skill_fails(self):
        other = trigger_eval("b")["plugins/p/evals/b--trigger/graders/skill-fired.md"]
        problems = lint_skills.check_evals(self.repo({"plugins/p/evals/a--trigger/graders/skill-fired.md": other}))
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0].path, "plugins/p/evals/a--trigger")
        self.assertIn("has no skill-fired grader", problems[0].message)

    def test_case_not_named_after_skill_fails(self):
        problems = lint_skills.check_evals(self.repo({"plugins/p/evals/x--y/prompt.md": "Do it.\n"}))
        self.assertEqual(len(problems), 1)
        self.assertIn("must be named", problems[0].message)

    def test_results_and_mocks_dirs_ignored(self):
        extra = {"plugins/p/evals/results/2026/report.html": "x", "plugins/p/evals/mocks/m.json": "{}"}
        self.assertEqual(lint_skills.check_evals(self.repo(extra)), [])


class VersionTests(unittest.TestCase):
    def base_repo(self):
        files = plugin_files()
        files.update(changelog_file())
        files["plugins/p/README.md"] = "Text.\n"
        files["plugins/p/skills/a/SKILL.md"] = "Text.\n"
        files.update(trigger_eval())
        root = make_repo(files)
        commit_all(root, "base")
        subprocess.run(["git", "tag", "base"], cwd=root, check=True)
        return root

    def write(self, root, name, text):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))

    def test_versions_bumped_passes(self):
        root = self.base_repo()
        self.write(root, "plugins/p/skills/a/SKILL.md", "Changed.\n")
        self.write(root, "plugins/p/.claude-plugin/plugin.json", json.dumps({"name": "p", "version": "1.0.1"}))
        commit_all(root, "head")
        self.assertEqual(lint_skills.check_versions(root, "base"), [])

    def test_versions_not_bumped_fails(self):
        root = self.base_repo()
        self.write(root, "plugins/p/skills/a/SKILL.md", "Changed.\n")
        commit_all(root, "head")
        problems = lint_skills.check_versions(root, "base")
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0].check, "versions")
        self.assertIn("still 1.0.0", problems[0].message)

    def test_versions_readme_only_passes(self):
        root = self.base_repo()
        self.write(root, "plugins/p/README.md", "Changed.\n")
        commit_all(root, "head")
        self.assertEqual(lint_skills.check_versions(root, "base"), [])

    def test_versions_changelog_only_passes(self):
        root = self.base_repo()
        self.write(root, "plugins/p/CHANGELOG.md", "Changed.\n")
        commit_all(root, "head")
        self.assertEqual(lint_skills.check_versions(root, "base"), [])

    def test_evals_change_without_bump_passes(self):
        root = self.base_repo()
        self.write(root, "plugins/p/evals/a--trigger/prompt.md", "x")
        commit_all(root, "head")
        self.assertEqual(lint_skills.check_versions(root, "base"), [])

    def test_versions_new_plugin_passes(self):
        root = self.base_repo()
        self.write(root, "plugins/q/.claude-plugin/plugin.json", json.dumps({"name": "q", "version": "1.0.0"}))
        commit_all(root, "head")
        self.assertEqual(lint_skills.check_versions(root, "base"), [])

    def test_versions_unknown_base_fails(self):
        problems = lint_skills.check_versions(self.base_repo(), "nope")
        self.assertEqual(len(problems), 1)
        self.assertIn("cannot find the merge base", problems[0].message)

    def test_main_base_runs_versions(self):
        root = self.base_repo()
        self.write(root, "plugins/p/skills/a/SKILL.md", "Changed.\n")
        commit_all(root, "head")
        buffer = io.StringIO()
        with mock.patch.object(lint_skills, "ROOT", root), contextlib.redirect_stdout(buffer):
            code = lint_skills.main(["--base", "base"])
        self.assertEqual(code, 1)
        self.assertIn("[versions]", buffer.getvalue())


class MainTests(unittest.TestCase):
    def run_main(self, root):
        with mock.patch.object(lint_skills, "ROOT", root), contextlib.redirect_stdout(io.StringIO()):
            return lint_skills.main([])

    def test_main_exit_codes(self):
        files = plugin_files()
        files.update(changelog_file())
        files.update(skill("Does X."))
        files.update(trigger_eval())
        self.assertEqual(self.run_main(make_repo(files)), 0)
        files.update(skill("a" * 1025))
        self.assertEqual(self.run_main(make_repo(files)), 1)

    def test_main_output_sorted_with_summary(self):
        files = plugin_files()
        files.update(changelog_file())
        files["a.md"] = "Ok.\n\n[x](nope.md)\n\n[y](nope2.md)\n"
        files["b.md"] = "First\nsecond\n"
        buffer = io.StringIO()
        with mock.patch.object(lint_skills, "ROOT", make_repo(files)), contextlib.redirect_stdout(buffer):
            code = lint_skills.main([])
        lines = buffer.getvalue().splitlines()
        self.assertEqual(code, 1)
        self.assertEqual([l.split(" ")[0] for l in lines[:-1]], ["a.md:3:", "a.md:5:", "b.md:2:"])
        self.assertEqual(lines[-1], "3 problem(s) found.")

    def test_main_git_failure_returns_2(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        err = io.StringIO()
        with mock.patch.object(lint_skills, "ROOT", Path(tmp.name)), contextlib.redirect_stderr(err):
            self.assertEqual(lint_skills.main([]), 2)
        self.assertIn("lint_skills: cannot list files with git:", err.getvalue())


if __name__ == "__main__":
    unittest.main()
