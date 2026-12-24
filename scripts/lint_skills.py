#!/usr/bin/env python3
"""Lint the Syntraq skills and manifests. Standard library only.

Usage: python scripts/lint_skills.py [--base REF]

With --base REF, also check that each plugin changed since the merge base with REF (other than its README.md or
evals/) has a higher version, and that the Syntraq version and CHANGELOG.md follow.
"""
import argparse
import functools
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Iterator, List, NamedTuple, Optional, Tuple
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent

PROSE_EXCLUDED = re.compile(r"([-*+]\s|\d+[.)](\s|$)|#|\||>|<|!\[|\[\^|---|===|\*\*\*|:::|\$\$)")
LINK = re.compile(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
SCHEME = re.compile(r"^[a-zA-Z][a-zA-Z0-9+.-]*:")
SKILL_LINK = re.compile(r"^(\.\./)*(references?|templates|scripts|assets)/")
VERSION = re.compile(r"^\d+\.\d+\.\d+$")
CHANGELOG_HEADING = re.compile(r"^## (\d+\.\d+\.\d+) \((\d{4}-\d{2}-\d{2})\)$")
CHANGELOG_TITLE = "# Histórico de versões — Syntraq"
ARCHIVE_HEADING = "## Antes do Syntraq 1.0.0"
PLUGIN_HEADING = re.compile(r"^### (\S+) (\d+\.\d+\.\d+)$")


class Section(NamedTuple):
    version: str
    date: str
    line: int
    body: str


class Problem(NamedTuple):
    path: str
    line: int
    check: str
    message: str

    def format(self) -> str:
        if self.line == 0:
            return f"{self.path}: [{self.check}] {self.message}"
        return f"{self.path}:{self.line}: [{self.check}] {self.message}"


def rel(root: Path, path: Path) -> str:
    return path.resolve().relative_to(root.resolve()).as_posix()


def read_lines(path: Path) -> List[str]:
    """Lines of a UTF-8 file (BOM dropped), split on \\n or \\r\\n only."""
    lines = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    return lines


@functools.lru_cache(maxsize=None)
def md_files(root: Path) -> Tuple[Path, ...]:
    out = subprocess.run(
        ["git", "-c", "core.quotepath=off", "ls-files", "--cached", "--others", "--exclude-standard", "*.md"],
        cwd=root, capture_output=True, text=True, check=True, encoding="utf-8",
    ).stdout
    return tuple(sorted(root / n for n in set(out.splitlines()) if n and (root / n).is_file()))


@functools.lru_cache(maxsize=None)
def md_docs(root: Path) -> Tuple[Tuple[Path, str, List[str]], ...]:
    """Every .md file as (path, path relative to root, lines), read once."""
    return tuple((p, rel(root, p), read_lines(p)) for p in md_files(root))


def skill_docs(root: Path) -> Iterator[Tuple[Path, str, Optional[List[str]]]]:
    """Every SKILL.md as (path, relative path, frontmatter lines or None); the frontmatter starts at file line 2."""
    for path in sorted(root.glob("plugins/*/skills/*/SKILL.md")):
        front, _ = split_frontmatter(read_lines(path))
        yield path, rel(root, path), front


def split_frontmatter(lines: List[str]) -> Tuple[Optional[List[str]], int]:
    if lines and lines[0].rstrip() == "---":
        for i in range(1, len(lines)):
            if lines[i].rstrip() == "---":
                return lines[1:i], i + 1
    return None, 0


def fence_states(lines: List[str], start: int = 0) -> List[bool]:
    """For each line, True when it is a code fence or inside a fenced block."""
    states = [False] * len(lines)
    fence = None  # (character, length) of the open fence
    for i in range(start, len(lines)):
        s = lines[i].strip()
        m = re.match(r"^(`{3,}|~{3,})", s)
        if fence is None:
            if m:
                fence = (m.group(1)[0], len(m.group(1)))
                states[i] = True
        else:
            states[i] = True
            if s and set(s) == {fence[0]} and len(s) >= fence[1]:
                fence = None
    return states


def find_field(front: List[str], field: str) -> Optional[Tuple[int, str]]:
    """File line (1-based) and stripped value of the first `field:` line of the frontmatter."""
    for i, line in enumerate(front):
        if line.startswith(field + ":"):
            return i + 2, line[len(field) + 1:].strip()
    return None


def unquote_scalar(v: str) -> str:
    """Drop the quotes around a YAML scalar, undoing its escapes."""
    if len(v) > 1 and v[0] == v[-1]:
        if v[0] == '"':
            return v[1:-1].replace('\\"', '"').replace("\\\\", "\\")
        if v[0] == "'":
            return v[1:-1].replace("''", "'")
    return v


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except (OSError, ValueError) as e:
        return None, e


def check_manifests(root: Path) -> List[Problem]:
    problems = []
    mp = ".claude-plugin/marketplace.json"
    data, err = load_json(root / mp)
    if err:
        return [Problem(mp, 0, "manifests", f"invalid JSON: {err}")]
    plugins = data.get("plugins") if isinstance(data, dict) else None
    if not isinstance(plugins, list):
        return [Problem(mp, 0, "manifests", "'plugins' must be a list")]
    listed = set()
    for i, entry in enumerate(plugins):
        name = entry.get("name") if isinstance(entry, dict) else None
        source = entry.get("source") if isinstance(entry, dict) else None
        if not isinstance(name, str) or not isinstance(source, str):
            problems.append(Problem(mp, 0, "manifests", f"plugins[{i}] needs 'name' and 'source'"))
            continue
        listed.add((root / source).resolve())
        pj = root / source / ".claude-plugin" / "plugin.json"
        if not pj.is_file():
            problems.append(Problem(mp, 0, "manifests", f"plugins[{i}] '{name}': {source}/.claude-plugin/plugin.json not found"))
            continue
        pdata, err = load_json(pj)
        rpj = rel(root, pj)
        if err:
            problems.append(Problem(rpj, 0, "manifests", f"invalid JSON: {err}"))
            continue
        pname = pdata.get("name") if isinstance(pdata, dict) else None
        if pname != name:
            problems.append(Problem(rpj, 0, "manifests", f"name '{pname}' differs from the marketplace entry '{name}'"))
        version = pdata.get("version") if isinstance(pdata, dict) else None
        if not isinstance(version, str) or not VERSION.match(version):
            problems.append(Problem(rpj, 0, "manifests", f"version '{version}' is not MAJOR.MINOR.PATCH"))
    plugins_dir = root / "plugins"
    if plugins_dir.is_dir():
        for folder in sorted(plugins_dir.iterdir()):
            if folder.is_dir() and folder.resolve() not in listed:
                problems.append(Problem(f"plugins/{folder.name}", 0, "manifests", "plugin folder is not listed in .claude-plugin/marketplace.json"))
    return problems


def check_frontmatter(root: Path) -> List[Problem]:
    problems = []
    for path, rp, front in skill_docs(root):
        if front is None:
            problems.append(Problem(rp, 1, "frontmatter", "missing YAML frontmatter (--- ... ---)"))
            continue
        name = find_field(front, "name")
        if name is None:
            problems.append(Problem(rp, 1, "frontmatter", "frontmatter has no 'name'"))
        else:
            value = unquote_scalar(name[1])
            if value != path.parent.name:
                problems.append(Problem(rp, name[0], "frontmatter", f"name '{value}' differs from the folder '{path.parent.name}'"))
        if find_field(front, "description") is None:
            problems.append(Problem(rp, 1, "frontmatter", "frontmatter has no 'description'"))
    return problems


def check_descriptions(root: Path) -> List[Problem]:
    problems = []
    for _, rp, front in skill_docs(root):
        found = find_field(front, "description") if front is not None else None
        if found is None:
            continue
        line, v = found
        if v[:1] in (">", "|"):
            problems.append(Problem(rp, line, "descriptions", "block description (> or |): write it on one line"))
            continue
        if v[:1] not in ('"', "'") and ": " in v:
            problems.append(Problem(rp, line, "descriptions", "unquoted description contains ': ' (invalid YAML): wrap it in double quotes"))
        v = unquote_scalar(v)
        if len(v) > 1024:
            problems.append(Problem(rp, line, "descriptions", f"description has {len(v)} characters (max 1024)"))
    return problems


def check_links(root: Path) -> List[Problem]:
    problems = []
    for path, rp, lines in md_docs(root):
        parts = rp.split("/")
        in_skill = len(parts) > 3 and parts[0] == "plugins" and parts[2] == "skills"
        fenced = fence_states(lines)
        for i, line in enumerate(lines):
            if fenced[i]:
                continue
            text = re.sub(r"`[^`]*`", "", line)
            for m in LINK.finditer(text):
                u = m.group(1)
                if SCHEME.match(u) or u.startswith("#") or "<" in u:
                    continue
                u = unquote(re.split(r"[#?]", u)[0])
                if in_skill and not SKILL_LINK.match(u):
                    continue
                if not (path.parent / u).exists():
                    problems.append(Problem(rp, i + 1, "links", f"broken link: {u}"))
    return problems


def check_hard_wraps(root: Path) -> List[Problem]:
    problems = []
    for _, rp, lines in md_docs(root):
        parts = rp.split("/")
        if "templates" in parts[:-1] or "template" in parts[-1].lower():
            continue
        _, start = split_frontmatter(lines)
        fenced = fence_states(lines, start)
        previous_prose = False
        for i in range(start, len(lines)):
            line = lines[i]
            s = line.strip()
            prose = (
                not fenced[i]
                and s != ""
                and not line.startswith("    ")
                and not line.startswith("\t")
                and not PROSE_EXCLUDED.match(s)
            )
            if prose and previous_prose:
                problems.append(Problem(rp, i + 1, "hard-wraps", "hard-wrapped line: join it with the line above (one paragraph per line)"))
            previous_prose = prose
    return problems


def check_word_sync(root: Path) -> List[Problem]:
    script = root / "plugins/academic-writing/scripts/sync_word_skill.py"
    if not script.exists():
        return []
    result = subprocess.run([sys.executable, str(script), "--check"], cwd=root, capture_output=True)
    if result.returncode != 0:
        return [Problem("plugins/academic-writing/references", 0, "word-sync", "the -word skills' copies are out of date: run python plugins/academic-writing/scripts/sync_word_skill.py")]
    return []


def version_tuple(v) -> Optional[Tuple[int, ...]]:
    if isinstance(v, str) and VERSION.match(v):
        return tuple(int(n) for n in v.split("."))
    return None


def parse_changelog(lines: List[str]) -> Tuple[List[Section], List[Tuple[int, str]]]:
    """The version sections of a CHANGELOG, in file order, and its malformed '## ' headings as (line, message)."""
    fenced = fence_states(lines)
    heads = []  # (index, version, date) of each '## ' line outside code blocks
    errors = []
    for i, line in enumerate(lines):
        if fenced[i] or not line.startswith("## "):
            continue
        m = CHANGELOG_HEADING.match(line)
        if m:
            heads.append((i, m.group(1), m.group(2)))
        else:
            errors.append((i + 1, "bad version heading: write it as '## X.Y.Z (YYYY-MM-DD)'"))
    sections = []
    for n, (i, version, date) in enumerate(heads):
        end = len(lines)
        for j in range(i + 1, len(lines)):
            if not fenced[j] and lines[j].startswith("## "):
                end = j
                break
        sections.append(Section(version, date, i + 1, "\n".join(lines[i + 1:end]).strip("\n")))
    return sections, errors


def release_lines(lines: List[str]) -> List[str]:
    """The lines before the archive heading (outside code blocks); all of them when there is none."""
    fenced = fence_states(lines)
    for i, line in enumerate(lines):
        if not fenced[i] and line == ARCHIVE_HEADING:
            return lines[:i]
    return lines


def marketplace_version(data) -> Optional[str]:
    """The Syntraq version, metadata.version of the marketplace manifest, or None when it is not a string."""
    metadata = data.get("metadata") if isinstance(data, dict) else None
    version = metadata.get("version") if isinstance(metadata, dict) else None
    return version if isinstance(version, str) else None


def top_section_lines(lines: List[str]) -> List[Tuple[int, str]]:
    """The (file line, text) of each line of the first version section, outside code blocks."""
    fenced = fence_states(lines)
    out = []
    started = False
    for i, line in enumerate(lines):
        if fenced[i]:
            continue
        if line.startswith("## "):
            if started:
                break
            started = bool(CHANGELOG_HEADING.match(line))
        elif started:
            out.append((i + 1, line))
    return out


def check_changelog(root: Path) -> List[Problem]:
    problems = []
    mp = ".claude-plugin/marketplace.json"
    data, err = load_json(root / mp)
    if err is not None:
        return problems  # reported by the manifests check
    version = marketplace_version(data)
    valid_version = version_tuple(version) is not None
    if not valid_version:
        problems.append(Problem(mp, 0, "changelog", "metadata.version must be the Syntraq version, as X.Y.Z"))
    path = root / "CHANGELOG.md"
    rp = "CHANGELOG.md"
    if not path.is_file():
        problems.append(Problem(rp, 0, "changelog", "missing CHANGELOG.md at the repository root (format in docs/releasing.md)"))
        return problems
    lines = read_lines(path)
    if not lines or lines[0] != CHANGELOG_TITLE:
        problems.append(Problem(rp, 1, "changelog", f"first line must be '{CHANGELOG_TITLE}'"))
    released = release_lines(lines)
    sections, errors = parse_changelog(released)
    for line, message in errors:
        problems.append(Problem(rp, line, "changelog", message))
    if not sections:
        problems.append(Problem(rp, 0, "changelog", "no version section"))
        return problems
    if valid_version and sections[0].version != version:
        problems.append(Problem(rp, sections[0].line, "changelog", f"the first section is {sections[0].version} but metadata.version is {version}: add a '## {version} (YYYY-MM-DD)' section at the top"))
    for above, sec in zip(sections, sections[1:]):
        if version_tuple(sec.version) >= version_tuple(above.version):
            problems.append(Problem(rp, sec.line, "changelog", f"version {sec.version} is not lower than the one above it"))
    for sec in sections:
        if not sec.body:
            problems.append(Problem(rp, sec.line, "changelog", f"version {sec.version} has no text"))
    catalog = {}
    plugins = data.get("plugins") if isinstance(data, dict) else None
    for entry in plugins if isinstance(plugins, list) else []:
        name = entry.get("name") if isinstance(entry, dict) else None
        source = entry.get("source") if isinstance(entry, dict) else None
        if isinstance(name, str) and isinstance(source, str):
            pdata, _ = load_json(root / source / ".claude-plugin" / "plugin.json")
            catalog[name] = pdata.get("version") if isinstance(pdata, dict) else None
    for line_no, text in top_section_lines(released):
        m = PLUGIN_HEADING.match(text)
        if m and m.group(1) in catalog:
            pv = catalog[m.group(1)]
            if version_tuple(pv) is not None and m.group(2) != pv:
                problems.append(Problem(rp, line_no, "changelog", f"{m.group(1)} {m.group(2)} does not match its plugin.json ({pv})"))
        elif text.startswith("### ") and text[4:] in catalog:
            problems.append(Problem(rp, line_no, "changelog", f"write the plugin's version: '### {text[4:]} {catalog[text[4:]]}'"))
    return problems


def check_evals(root: Path) -> List[Problem]:
    problems = []
    data, err = load_json(root / ".claude-plugin/marketplace.json")
    plugins = data.get("plugins") if err is None and isinstance(data, dict) else None
    if not isinstance(plugins, list):
        return problems  # reported by the manifests check
    for entry in plugins:
        name = entry.get("name") if isinstance(entry, dict) else None
        source = entry.get("source") if isinstance(entry, dict) else None
        if not isinstance(name, str) or not isinstance(source, str):
            continue
        skills_dir = root / source / "skills"
        skills = sorted(d.name for d in skills_dir.iterdir() if (d / "SKILL.md").is_file()) if skills_dir.is_dir() else []
        evals = root / source / "evals"
        for s in skills:
            trigger = evals / f"{s}--trigger"
            if not (trigger / "prompt.md").is_file():
                problems.append(Problem(rel(root, skills_dir / s / "SKILL.md"), 0, "evals", f"no trigger eval: add evals/{s}--trigger/ (format in docs/testing.md)"))
                continue
            grader = trigger / "graders" / "skill-fired.md"
            text = grader.read_text(encoding="utf-8", errors="replace") if grader.is_file() else ""
            if "tool: Skill" not in text or f'{s}"\'' not in text:
                problems.append(Problem(rel(root, trigger), 0, "evals", f"{s}--trigger has no skill-fired grader for {s}"))
        if evals.is_dir():
            for case in sorted(evals.iterdir()):
                if not case.is_dir() or case.name in ("results", "mocks"):
                    continue
                if "--" not in case.name or case.name.split("--", 1)[0] not in skills:
                    problems.append(Problem(rel(root, case), 0, "evals", f"eval case '{case.name}' must be named <skill>--<scenario> after a skill of this plugin"))
    return problems


def check_versions(root: Path, base: str) -> List[Problem]:
    def git(*args):
        return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8")

    merge_base = git("merge-base", base, "HEAD")
    if merge_base.returncode != 0:
        return [Problem("", 0, "versions", f"cannot find the merge base with {base}")]
    mb = merge_base.stdout.strip()
    diff = git("-c", "core.quotepath=off", "diff", "--name-only", mb, "HEAD")
    if diff.returncode != 0:
        return [Problem("", 0, "versions", f"cannot list the files changed since {mb[:7]}")]
    changed = set()
    for name in diff.stdout.splitlines():
        parts = name.split("/", 2)
        # The per-plugin CHANGELOGs were removed at Syntraq 1.0.0: deleting one is not a plugin change.
        if len(parts) == 3 and parts[0] == "plugins" and parts[2] not in ("README.md", "CHANGELOG.md") and not parts[2].startswith("evals/"):
            changed.add(parts[1])
    problems = []
    bumped = []
    for p in sorted(changed):
        pj = f"plugins/{p}/.claude-plugin/plugin.json"
        if not (root / pj).is_file():
            continue  # plugin removed: nothing to bump
        old = git("show", f"{mb}:{pj}")
        data, _ = load_json(root / pj)
        v_head = data.get("version") if isinstance(data, dict) else None
        if old.returncode != 0:  # plugin is new: its first version counts as a bump
            if version_tuple(v_head) is not None:
                bumped.append((p, v_head))
            continue
        try:
            v_base = json.loads(old.stdout).get("version")
        except (ValueError, AttributeError):
            continue
        t_base, t_head = version_tuple(v_base), version_tuple(v_head)
        if t_base is None or t_head is None:
            continue  # an invalid version is reported by the manifests check
        if t_head <= t_base:
            problems.append(Problem(pj, 0, "versions", f"{p} changed but its version is still {v_base} (bump it in a chore(release) commit)"))
        else:
            bumped.append((p, v_head))
    if bumped:
        mp = ".claude-plugin/marketplace.json"
        old = git("show", f"{mb}:{mp}")
        try:
            s_base = marketplace_version(json.loads(old.stdout)) if old.returncode == 0 else None
        except ValueError:
            s_base = None
        data, _ = load_json(root / mp)
        s_head = marketplace_version(data)
        if version_tuple(s_base) is not None and (version_tuple(s_head) is None or version_tuple(s_head) <= version_tuple(s_base)):
            problems.append(Problem(mp, 0, "versions", f"plugins were bumped but the Syntraq version is still {s_base}: raise metadata.version in the chore(release) commit"))
        changelog = root / "CHANGELOG.md"
        top = [text for _, text in top_section_lines(release_lines(read_lines(changelog)))] if changelog.is_file() else []
        for p, v_head in bumped:
            if f"### {p} {v_head}" not in top:
                problems.append(Problem("CHANGELOG.md", 0, "versions", f"{p} is now {v_head}: add '### {p} {v_head}' to the top section of CHANGELOG.md"))
    return problems


CHECKS = [check_manifests, check_changelog, check_frontmatter, check_evals, check_descriptions, check_links, check_hard_wraps, check_word_sync]


def main(argv: Optional[List[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    parser = argparse.ArgumentParser(description="Lint the Syntraq skills and manifests.")
    parser.add_argument("--base", metavar="REF", help="also check that each plugin changed since the merge base with REF (other than its README.md or evals/) has a higher version, and that the Syntraq version and CHANGELOG.md follow")
    args = parser.parse_args(argv)
    md_files.cache_clear()
    md_docs.cache_clear()
    try:
        md_files(ROOT)
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"lint_skills: cannot list files with git: {e}", file=sys.stderr)
        return 2
    problems: List[Problem] = []
    for check in CHECKS:
        problems.extend(check(ROOT))
    if args.base:
        problems.extend(check_versions(ROOT, args.base))
    problems.sort(key=lambda p: (p.path, p.line))
    for p in problems:
        print(p.format())
    if problems:
        print(f"{len(problems)} problem(s) found.")
        return 1
    print("OK: no problems found.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
