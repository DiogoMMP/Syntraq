#!/usr/bin/env python3
"""Create the git tags and GitHub Releases of the plugin versions in the CHANGELOGs. Standard library only.

Usage: python scripts/release_plugins.py [--publish]

Each version section of plugins/<plugin>/CHANGELOG.md becomes the annotated tag <plugin>-vX.Y.Z, on the first commit
of the first-parent history of HEAD where that version is in the plugin's plugin.json, and a GitHub Release with the
section's text. Without --publish it only shows what it would do.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, List, NamedTuple, Optional, Tuple

sys.path.insert(0, str(Path(__file__).parent))
from lint_skills import VERSION, load_json, parse_changelog, read_lines  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


class Release(NamedTuple):
    plugin: str
    version: str
    commit: str
    notes: str
    tag: str
    tag_exists: bool


def git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8")


def entry_commits(root: Path, plugin_json: str) -> Dict[str, str]:
    """For each version in the plugin.json history, the first commit of the first-parent history of HEAD that has it."""
    commits = subprocess.run(
        ["git", "rev-list", "--first-parent", "--reverse", "HEAD"],
        cwd=root, capture_output=True, text=True, check=True, encoding="utf-8",
    ).stdout.split()
    first: Dict[str, str] = {}
    for commit in commits:
        shown = git(root, "show", f"{commit}:{plugin_json}")
        if shown.returncode != 0:
            continue
        try:
            version = json.loads(shown.stdout).get("version")
        except (ValueError, AttributeError):
            continue
        if isinstance(version, str) and VERSION.match(version):
            first.setdefault(version, commit)
    return first


def plan(root: Path) -> Tuple[List[Release], List[str]]:
    """The releases of every CHANGELOG section (oldest first, per plugin) and the sections that cannot be released."""
    releases: List[Release] = []
    errors: List[str] = []
    data, err = load_json(root / ".claude-plugin/marketplace.json")
    plugins = data.get("plugins") if err is None and isinstance(data, dict) else None
    if not isinstance(plugins, list):
        return releases, [".claude-plugin/marketplace.json: 'plugins' must be a list"]
    tags = set(subprocess.run(
        ["git", "tag", "-l", "*-v*"], cwd=root, capture_output=True, text=True, check=True, encoding="utf-8",
    ).stdout.split())
    for entry in plugins:
        name = entry.get("name") if isinstance(entry, dict) else None
        source = entry.get("source") if isinstance(entry, dict) else None
        if not isinstance(name, str) or not isinstance(source, str):
            continue
        changelog = root / source / "CHANGELOG.md"
        if not changelog.is_file():
            continue
        sections, _ = parse_changelog(read_lines(changelog))
        plugin_json = f"{os.path.normpath(source).replace(os.sep, '/')}/.claude-plugin/plugin.json"
        commits = entry_commits(root, plugin_json)
        for section in reversed(sections):
            commit = commits.get(section.version)
            if commit is None:
                errors.append(f"{name} {section.version}: no commit on the first-parent history of HEAD has this version in plugin.json")
                continue
            tag = f"{name}-v{section.version}"
            releases.append(Release(name, section.version, commit, section.body, tag, tag in tags))
    return releases, errors


def publish(releases: List[Release], run: Callable = subprocess.run) -> List[str]:
    """Create the missing tags and GitHub Releases, in order. Returns the errors, one per failed step."""
    errors: List[str] = []

    def step(*command: str, stdin: Optional[str] = None) -> bool:
        result = run(list(command), cwd=ROOT, capture_output=True, text=True, encoding="utf-8", input=stdin)
        if result.returncode != 0:
            errors.append(f"{release.tag}: {' '.join(command)} failed: {(result.stderr or '').strip()}")
            return False
        return True

    for release in releases:
        if not release.tag_exists:
            title = f"{release.plugin} {release.version}"
            if not step("git", "tag", "-a", release.tag, release.commit, "-m", title):
                continue
            if not step("git", "push", "origin", release.tag):
                continue
        exists = run(["gh", "release", "view", release.tag], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        if exists.returncode == 0:
            continue
        step("gh", "release", "create", release.tag, "--title", f"{release.plugin} {release.version}",
             "--notes-file", "-", "--latest=false", "--verify-tag", stdin=release.notes)
    return errors


def main(argv: Optional[List[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    parser = argparse.ArgumentParser(description="Create the tags and GitHub Releases of the plugin versions in the CHANGELOGs.")
    parser.add_argument("--publish", action="store_true", help="create the tags and releases (without it, only show them)")
    args = parser.parse_args(argv)
    try:
        releases, errors = plan(ROOT)
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"release_plugins: git failed: {e}", file=sys.stderr)
        return 2
    pending = [r for r in releases if not r.tag_exists]
    for r in pending:
        print(f"{r.tag} -> {r.commit[:7]}")
    if args.publish:
        errors.extend(publish(releases))
    elif pending:
        print(f"{len(pending)} release(s) to create (dry run; pass --publish to create them).")
    else:
        print("Nothing to release.")
    for e in errors:
        print(e, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
