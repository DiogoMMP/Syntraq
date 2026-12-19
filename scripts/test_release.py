"""Tests for release.py. Run: python scripts/test_release.py"""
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
import lint_skills  # noqa: E402
import release  # noqa: E402

GIT_ID = ["-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false"]
MARKETPLACE = ".claude-plugin/marketplace.json"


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
    write(root, MARKETPLACE, json.dumps({"metadata": {"version": version}, "plugins": [{"name": "p", "source": "./plugins/p"}]}))


def changelog(*sections):
    text = "# Histórico de versões — Syntraq\n\nMudanças de cada versão do Syntraq.\n"
    for version, date, body in sections:
        text += f"\n## {version} ({date})\n\n{body}\n"
    return text


def new_repo(version="1.0.0", with_changelog=None):
    files = {MARKETPLACE: json.dumps({"metadata": {"version": version}, "plugins": [{"name": "p", "source": "./plugins/p"}]})}
    if with_changelog:
        files["CHANGELOG.md"] = with_changelog
    root = make_repo(files)
    return root, commit_all(root, "first")


class EntryCommitsTests(unittest.TestCase):
    def test_entry_commits_first_appearance(self):
        root, first = new_repo("1.0.0")
        write(root, "other.txt", "x")
        commit_all(root, "second")
        set_version(root, "1.1.0")
        third = commit_all(root, "third")
        self.assertEqual(release.entry_commits(root), {"1.0.0": first, "1.1.0": third})

    def test_entry_commits_skips_invalid_and_versionless(self):
        root, first = new_repo("1.0.0")
        write(root, MARKETPLACE, "{")
        commit_all(root, "invalid json")
        write(root, MARKETPLACE, json.dumps({"plugins": []}))
        commit_all(root, "no version")
        self.assertEqual(release.entry_commits(root), {"1.0.0": first})

    def test_entry_commits_revert_keeps_first_appearance(self):
        root, first = new_repo("1.0.0")
        set_version(root, "1.1.0")
        second = commit_all(root, "bump")
        set_version(root, "1.0.0")
        commit_all(root, "revert")
        self.assertEqual(release.entry_commits(root), {"1.0.0": first, "1.1.0": second})

    def test_entry_commits_merge_commit(self):
        root, first = new_repo("1.0.0")
        main = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=root, capture_output=True, text=True, check=True).stdout.strip()
        subprocess.run(["git", "checkout", "-q", "-b", "side"], cwd=root, check=True)
        set_version(root, "1.1.0")
        commit_all(root, "bump on the side")
        subprocess.run(["git", "checkout", "-q", main], cwd=root, check=True)
        write(root, "other.txt", "x")
        commit_all(root, "main moves on")
        subprocess.run(["git", *GIT_ID, "merge", "-q", "--no-ff", "side", "-m", "merge"], cwd=root, check=True)
        merge = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root, capture_output=True, text=True, check=True).stdout.strip()
        self.assertEqual(release.entry_commits(root), {"1.0.0": first, "1.1.0": merge})


class PlanTests(unittest.TestCase):
    def test_plan_lists_untagged_versions(self):
        root, first = new_repo("1.0.0")
        set_version(root, "1.1.0")
        second = commit_all(root, "second")
        write(root, "CHANGELOG.md", changelog(("1.1.0", "2026-02-01", "New."), ("1.0.0", "2026-01-01", "First.")))
        commit_all(root, "changelog")
        subprocess.run(["git", *GIT_ID, "tag", "-a", "v1.0.0", first, "-m", "Syntraq 1.0.0"], cwd=root, check=True)
        releases, errors = release.plan(root)
        self.assertEqual(errors, [])
        self.assertEqual(
            releases,
            [
                release.Release("1.0.0", first, "First.", "v1.0.0", True),
                release.Release("1.1.0", second, "New.", "v1.1.0", False),
            ],
        )

    def test_plan_missing_version_errors(self):
        root, _ = new_repo("1.0.0", changelog(("1.1.0", "2026-02-01", "New."), ("1.0.0", "2026-01-01", "First.")))
        releases, errors = release.plan(root)
        self.assertEqual([r.version for r in releases], ["1.0.0"])
        self.assertEqual(len(errors), 1)
        self.assertIn("Syntraq 1.1.0: no commit", errors[0])

    def test_plan_without_changelog(self):
        root, _ = new_repo("1.0.0")
        self.assertEqual(release.plan(root), ([], ["CHANGELOG.md: not found"]))

    def test_plan_ignores_archive(self):
        text = changelog(("1.0.0", "2026-01-01", "First.")) + f"\n{lint_skills.ARCHIVE_HEADING}\n\n### p\n\n## 0.9.0 (2025-12-01)\n\nOld.\n\n#### 0.8.0 (2025-11-01)\n\nOlder.\n"
        root, first = new_repo("1.0.0", text)
        releases, errors = release.plan(root)
        self.assertEqual(errors, [])
        self.assertEqual(releases, [release.Release("1.0.0", first, "First.", "v1.0.0", False)])

    def test_plan_skips_existing_tag(self):
        root, first = new_repo("1.0.0", changelog(("1.0.0", "2026-01-01", "First.")))
        subprocess.run(["git", *GIT_ID, "tag", "-a", "v1.0.0", first, "-m", "Syntraq 1.0.0"], cwd=root, check=True)
        releases, _ = release.plan(root)
        self.assertEqual([(r.tag, r.tag_exists) for r in releases], [("v1.0.0", True)])


class PublishTests(unittest.TestCase):
    release = release.Release("1.1.0", "abc123", "Notes.", "v1.1.0", False)

    def fake_run(self, view_code):
        calls = []

        def run(command, **kwargs):
            calls.append((command, kwargs.get("input")))
            code = view_code if command[:3] == ["gh", "release", "view"] else 0
            return SimpleNamespace(returncode=code, stderr="")

        return run, calls

    def test_publish_creates_tag_and_release(self):
        run, calls = self.fake_run(1)
        self.assertEqual(release.publish([self.release], run), [])
        self.assertEqual(
            calls,
            [
                (["git", "tag", "-a", "v1.1.0", "abc123", "-m", "Syntraq 1.1.0"], None),
                (["git", "push", "origin", "v1.1.0"], None),
                (["gh", "release", "view", "v1.1.0"], None),
                (["gh", "release", "create", "v1.1.0", "--title", "Syntraq 1.1.0", "--notes-file", "-", "--latest", "--verify-tag"], "Notes."),
            ],
        )

    def test_publish_latest_only_for_newest(self):
        run, calls = self.fake_run(1)
        older = self.release._replace(version="1.0.0", tag="v1.0.0")
        self.assertEqual(release.publish([older, self.release], run), [])
        creates = [c[0] for c in calls if c[0][:3] == ["gh", "release", "create"]]
        self.assertEqual([(c[3], c[-2]) for c in creates], [("v1.0.0", "--latest=false"), ("v1.1.0", "--latest")])

    def test_publish_latest_for_newest_in_any_order(self):
        run, calls = self.fake_run(1)
        older = self.release._replace(version="1.0.0", tag="v1.0.0")
        self.assertEqual(release.publish([self.release, older], run), [])
        creates = [c[0] for c in calls if c[0][:3] == ["gh", "release", "create"]]
        self.assertEqual([(c[3], c[-2]) for c in creates], [("v1.1.0", "--latest"), ("v1.0.0", "--latest=false")])

    def test_publish_existing_tag_missing_release(self):
        run, calls = self.fake_run(1)
        self.assertEqual(release.publish([self.release._replace(tag_exists=True)], run), [])
        self.assertEqual([c[0][:3] for c in calls], [["gh", "release", "view"], ["gh", "release", "create"]])

    def test_publish_missing_tag_existing_release(self):
        run, calls = self.fake_run(0)
        self.assertEqual(release.publish([self.release], run), [])
        self.assertEqual([c[0][:2] for c in calls], [["git", "tag"], ["git", "push"], ["gh", "release"]])
        self.assertEqual(calls[-1][0], ["gh", "release", "view", "v1.1.0"])

    def test_publish_release_failure_is_reported(self):
        def run(command, **kwargs):
            failed = command[:3] == ["gh", "release", "create"]
            return SimpleNamespace(returncode=1 if failed else 0 if command[:3] != ["gh", "release", "view"] else 1, stderr="boom" if failed else "")

        errors = release.publish([self.release], run)
        self.assertEqual(len(errors), 1)
        self.assertIn("v1.1.0: gh release create v1.1.0", errors[0])
        self.assertTrue(errors[0].endswith("failed: boom"))

    def test_publish_existing_release_skipped(self):
        run, calls = self.fake_run(0)
        self.assertEqual(release.publish([self.release._replace(tag_exists=True)], run), [])
        self.assertEqual([c[0] for c in calls], [["gh", "release", "view", "v1.1.0"]])

    def test_publish_reports_failure(self):
        calls = []

        def run(command, **kwargs):
            calls.append(command)
            failed = command[:2] == ["git", "push"] and command[-1] == "v1.0.0"
            return SimpleNamespace(returncode=1 if failed else 0, stderr="denied" if failed else "")

        first = self.release._replace(version="1.0.0", tag="v1.0.0")
        errors = release.publish([first, self.release], run)
        self.assertEqual(len(errors), 1)
        self.assertIn("v1.0.0: git push origin v1.0.0 failed: denied", errors[0])
        self.assertIn(["git", "tag", "-a", "v1.1.0", "abc123", "-m", "Syntraq 1.1.0"], calls)


class MainTests(unittest.TestCase):
    def test_main_dry_run(self):
        root, first = new_repo("1.0.0", changelog(("1.0.0", "2026-01-01", "First.")))
        buffer = io.StringIO()
        with mock.patch.object(release, "ROOT", root), contextlib.redirect_stdout(buffer):
            code = release.main([])
        self.assertEqual(code, 0)
        lines = buffer.getvalue().splitlines()
        self.assertEqual(lines[0], f"v1.0.0 -> {first[:7]}")
        self.assertEqual(lines[1], "1 release(s) to create (dry run; pass --publish to create them).")

    def test_main_publish_errors_exit_1(self):
        root, _ = new_repo("1.0.0", changelog(("1.0.0", "2026-01-01", "First.")))
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(release, "ROOT", root), mock.patch.object(release, "publish", return_value=["x"]), \
                contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = release.main(["--publish"])
        self.assertEqual(code, 1)
        self.assertEqual(err.getvalue().strip(), "x")

    def test_main_nothing_to_release(self):
        root, first = new_repo("1.0.0", changelog(("1.0.0", "2026-01-01", "First.")))
        subprocess.run(["git", *GIT_ID, "tag", "-a", "v1.0.0", first, "-m", "Syntraq 1.0.0"], cwd=root, check=True)
        buffer = io.StringIO()
        with mock.patch.object(release, "ROOT", root), contextlib.redirect_stdout(buffer):
            code = release.main([])
        self.assertEqual(code, 0)
        self.assertEqual(buffer.getvalue().strip(), "Nothing to release.")


if __name__ == "__main__":
    unittest.main()
