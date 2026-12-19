#!/usr/bin/env python3
"""Create the git tag and GitHub Release of each Syntraq version in CHANGELOG.md. Standard library only.

Usage: python scripts/release.py [--publish]

Each version section of CHANGELOG.md before '## Antes do Syntraq 1.0.0' becomes the annotated tag vX.Y.Z, on the first
commit of the first-parent history of HEAD where that version is metadata.version in .claude-plugin/marketplace.json,
and a GitHub Release with the section's text. Without --publish it only shows what it would do.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Callable, Dict, List, NamedTuple, Optional, Tuple

sys.path.insert(0, str(Path(__file__).parent))
from lint_skills import VERSION, marketplace_version, parse_changelog, read_lines, release_lines, version_tuple  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


class Release(NamedTuple):
    version: str
    commit: str
    notes: str
    tag: str
    tag_exists: bool


def git(root: Path, *args: str, check: bool = False) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8", check=check)


def entry_commits(root: Path) -> Dict[str, str]:
    """For each version in the marketplace.json history, the first commit of the first-parent history of HEAD that has it."""
    commits = git(root, "rev-list", "--first-parent", "--reverse", "HEAD", "--", ".claude-plugin/marketplace.json", check=True).stdout.split()
    first: Dict[str, str] = {}
    for commit in commits:
        shown = git(root, "show", f"{commit}:.claude-plugin/marketplace.json")
        if shown.returncode != 0:
            continue
        try:
            version = marketplace_version(json.loads(shown.stdout))
        except ValueError:
            continue
        if isinstance(version, str) and VERSION.match(version):
            first.setdefault(version, commit)
    return first


def plan(root: Path) -> Tuple[List[Release], List[str]]:
    """The releases of every CHANGELOG section (oldest first) and the sections that cannot be released."""
    releases: List[Release] = []
    errors: List[str] = []
    changelog = root / "CHANGELOG.md"
    if not changelog.is_file():
        return releases, ["CHANGELOG.md: not found"]
    sections, _ = parse_changelog(release_lines(read_lines(changelog)))
    tags = set(git(root, "tag", "-l", "v*", check=True).stdout.split())
    commits = entry_commits(root)
    for section in reversed(sections):
        commit = commits.get(section.version)
        if commit is None:
            errors.append(f"Syntraq {section.version}: no commit on the first-parent history of HEAD has this version in metadata.version")
            continue
        tag = f"v{section.version}"
        releases.append(Release(section.version, commit, section.body, tag, tag in tags))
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

    newest = max(releases, key=lambda r: version_tuple(r.version)) if releases else None
    for release in releases:
        title = f"Syntraq {release.version}"
        if not release.tag_exists:
            if not step("git", "tag", "-a", release.tag, release.commit, "-m", title):
                continue
            if not step("git", "push", "origin", release.tag):
                continue
        exists = run(["gh", "release", "view", release.tag], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        if exists.returncode == 0:
            continue
        step("gh", "release", "create", release.tag, "--title", title,
             "--notes-file", "-", "--latest" if release is newest else "--latest=false", "--verify-tag", stdin=release.notes)
    return errors


def main(argv: Optional[List[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    parser = argparse.ArgumentParser(description="Create the tag and GitHub Release of each Syntraq version in CHANGELOG.md.")
    parser.add_argument("--publish", action="store_true", help="create the tags and releases (without it, only show them)")
    args = parser.parse_args(argv)
    try:
        releases, errors = plan(ROOT)
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"release: git failed: {e}", file=sys.stderr)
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
