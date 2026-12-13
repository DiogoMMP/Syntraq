"""Tests for run_evals.py. Run: python scripts/test_run_evals.py"""
import contextlib
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).parent))
import run_evals  # noqa: E402

REAL_RUN = subprocess.run
GIT_ID = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]


def make_repo(files):
    """Write `files` (path -> text) into a fresh git repository and return its root."""
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    make_repo.keep.append(tmp)
    for name, text in files.items():
        write(root, name, text)
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=root, check=True)
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    return root


make_repo.keep = []


def write(root, name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def commit_all(root, message):
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    subprocess.run(["git", *GIT_ID, "commit", "-q", "-m", message], cwd=root, check=True)


def plugin_repo(extra=None):
    files = {
        "plugins/p/.claude-plugin/plugin.json": "{}",
        "plugins/p/skills/a/SKILL.md": "Text.\n",
        "plugins/p/evals/a--trigger/prompt.md": "Text.\n",
    }
    files.update(extra or {})
    return make_repo(files)


def fake_run(*returncodes):
    """A subprocess.run that really runs git and only pretends to run claude (one return code per call, the last repeats)."""
    codes = list(returncodes) or [0]

    def run(cmd, *args, **kwargs):
        if cmd[0] == "git":
            return REAL_RUN(cmd, *args, **kwargs)
        return SimpleNamespace(returncode=codes.pop(0) if len(codes) > 1 else codes[0])
    return mock.Mock(side_effect=run)


def claude_calls(run):
    return [c for c in run.call_args_list if c.args[0][0] != "git"]


def options(**changes):
    values = dict(runs=3, threshold=0.66, max_cost_usd=5.0, model="sonnet", judge_model=None)
    values.update(changes)
    return SimpleNamespace(**values)


class PluginSkillsTests(unittest.TestCase):
    def test_plugin_skills_lists_skills_with_skill_md(self):
        root = make_repo({
            "plugins/p/.claude-plugin/plugin.json": "{}",
            "plugins/p/skills/a/SKILL.md": "x",
            "plugins/p/skills/b/SKILL.md": "x",
            "plugins/p/skills/c/notes.md": "x",
        })
        self.assertEqual(run_evals.plugin_skills(root), {"p": ["a", "b"]})


class ChangedSkillsTests(unittest.TestCase):
    SKILLS = {"p": ["a", "b"]}

    def test_changed_skills_maps_skill_and_eval_paths(self):
        files = ["plugins/p/skills/a/SKILL.md", "plugins/p/evals/b--trigger/prompt.md"]
        self.assertEqual(run_evals.changed_skills(files, self.SKILLS), [("p", "a"), ("p", "b")])

    def test_changed_skills_shared_files_select_all_plugin_skills(self):
        self.assertEqual(run_evals.changed_skills(["plugins/p/references/x.md"], self.SKILLS), [("p", "a"), ("p", "b")])

    def test_changed_skills_ignores_other_paths(self):
        files = [
            "plugins/p/README.md",
            "plugins/p/CHANGELOG.md",
            "plugins/p/evals/results/x/report.html",
            "scripts/x.py",
        ]
        self.assertEqual(run_evals.changed_skills(files, self.SKILLS), [])

    def test_changed_skills_prefix_names_are_distinct(self):
        skills = {"r": ["report-review", "report-review-word"]}
        files = ["plugins/r/evals/report-review-word--trigger/prompt.md"]
        self.assertEqual(run_evals.changed_skills(files, skills), [("r", "report-review-word")])


class ChangedFilesTests(unittest.TestCase):
    def test_changed_files_includes_committed_uncommitted_and_untracked(self):
        root = make_repo({"plugins/p/skills/a/SKILL.md": "1\n", "plugins/p/skills/b/SKILL.md": "1\n"})
        commit_all(root, "first")
        subprocess.run(["git", "checkout", "-q", "-b", "feature"], cwd=root, check=True)
        write(root, "plugins/p/skills/a/SKILL.md", "2\n")
        commit_all(root, "second")
        subprocess.run(["git", "checkout", "-q", "main"], cwd=root, check=True)
        write(root, "plugins/p/skills/z/SKILL.md", "1\n")
        commit_all(root, "main moves on")
        subprocess.run(["git", "checkout", "-q", "feature"], cwd=root, check=True)
        write(root, "plugins/p/skills/b/SKILL.md", "2\n")
        write(root, "plugins/p/evals/c--trigger/prompt.md", "x\n")
        files = run_evals.changed_files(root, "main")
        self.assertEqual(
            files,
            ["plugins/p/evals/c--trigger/prompt.md", "plugins/p/skills/a/SKILL.md", "plugins/p/skills/b/SKILL.md"],
        )
        self.assertNotIn("plugins/p/skills/z/SKILL.md", files)

    def test_changed_files_unknown_base_exits(self):
        root = make_repo({"x.txt": "1\n"})
        commit_all(root, "first")
        with self.assertRaises(SystemExit) as caught:
            run_evals.changed_files(root, "nope")
        self.assertEqual(str(caught.exception), "cannot find the merge base with nope")


class BuildCommandsTests(unittest.TestCase):
    def test_build_commands_for_skill(self):
        self.assertEqual(
            run_evals.build_commands([("p", "a")], options(), "claude"),
            [("p/a", [
                "claude", "plugin", "eval", "plugins/p", "--trust-plugin", "--no-publish", "--runs", "3",
                "--threshold", "0.66", "--max-cost-usd", "5.0", "--model", "sonnet", "--case", "a--*",
            ])],
        )

    def test_build_commands_for_plugin_with_judge(self):
        [(label, cmd)] = run_evals.build_commands([("p", None)], options(judge_model="haiku"), "claude")
        self.assertEqual(label, "p")
        self.assertNotIn("--case", cmd)
        self.assertEqual(cmd[cmd.index("--judge-model") + 1], "haiku")


class MainTests(unittest.TestCase):
    def run_main(self, root, argv, which="claude", run=None):
        out, err = io.StringIO(), io.StringIO()
        run = run or fake_run()
        with mock.patch.object(run_evals, "repo_root", return_value=root), \
                mock.patch.object(run_evals.shutil, "which", return_value=which), \
                mock.patch.object(run_evals.subprocess, "run", run), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = run_evals.main(argv)
        return code, out.getvalue(), err.getvalue(), run

    def test_main_unknown_skill_returns_2(self):
        code, _, err, _ = self.run_main(plugin_repo(), ["--skill", "x"])
        self.assertEqual(code, 2)
        self.assertIn("unknown skill: x", err)

    def test_main_unknown_plugin_returns_2(self):
        code, _, err, _ = self.run_main(plugin_repo(), ["--plugin", "x"])
        self.assertEqual(code, 2)
        self.assertIn("unknown plugin: x", err)

    def test_main_dry_run_prints_commands(self):
        code, out, _, run = self.run_main(plugin_repo(), ["--skill", "a", "--dry-run"])
        self.assertEqual(code, 0)
        self.assertEqual(len(out.splitlines()), 1)
        self.assertIn("plugin eval plugins/p", out)
        self.assertIn("--case 'a--*'", out)
        self.assertEqual(claude_calls(run), [])

    def test_main_reports_failures(self):
        root = plugin_repo({
            "plugins/p/skills/b/SKILL.md": "Text.\n",
            "plugins/p/evals/b--trigger/prompt.md": "Text.\n",
        })
        code, out, _, run = self.run_main(root, ["--skill", "a", "b"], run=fake_run(0, 1))
        self.assertEqual(code, 1)
        self.assertIn("PASS p/a", out)
        self.assertIn("FAIL p/b (exit 1)", out)
        calls = claude_calls(run)
        self.assertEqual(len(calls), 2)
        self.assertEqual([c.kwargs["cwd"] for c in calls], [root, root])

    def test_main_reports_passes(self):
        code, out, _, _ = self.run_main(plugin_repo(), ["--all"])
        self.assertEqual(code, 0)
        self.assertIn("PASS p", out)

    def test_main_skill_without_cases_is_skipped(self):
        root = make_repo({"plugins/p/.claude-plugin/plugin.json": "{}", "plugins/p/skills/a/SKILL.md": "x"})
        code, out, _, run = self.run_main(root, ["--skill", "a"])
        self.assertEqual(code, 0)
        self.assertIn("p/a: no eval cases, skipped", out)
        self.assertEqual(claude_calls(run), [])

    def test_main_without_claude_returns_2(self):
        code, _, err, _ = self.run_main(plugin_repo(), ["--skill", "a"], which=None)
        self.assertEqual(code, 2)
        self.assertIn("claude not found on PATH", err)

    def test_main_nothing_changed(self):
        root = plugin_repo()
        commit_all(root, "first")
        code, out, _, run = self.run_main(root, ["--base", "main"])
        self.assertEqual(code, 0)
        self.assertIn("No changed skills since main: nothing to run.", out)
        self.assertEqual(claude_calls(run), [])

    def test_main_runs_changed_skills_by_default(self):
        root = plugin_repo()
        commit_all(root, "first")
        write(root, "plugins/p/skills/a/SKILL.md", "Changed.\n")
        code, out, _, run = self.run_main(root, ["--base", "main", "--dry-run"])
        self.assertEqual(code, 0)
        self.assertIn("--case 'a--*'", out)
        self.assertEqual(claude_calls(run), [])

    def test_main_bad_base_returns_2(self):
        root = plugin_repo()
        commit_all(root, "first")
        code, _, err, _ = self.run_main(root, ["--base", "nope"])
        self.assertEqual(code, 2)
        self.assertIn("cannot find the merge base with nope", err)


if __name__ == "__main__":
    unittest.main()
