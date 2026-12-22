#!/usr/bin/env python3
"""Check the links of a knowledge base. Read-only, standard library only.

  python <plugin>/scripts/check_links.py [<kb>]     <kb> defaults to the current folder

Reads every .md under wiki/ and outputs/, and only the frontmatter `articles:`
and, in a code-mode KB inside a git repository, `files:` of the notes (a note's
body is never rewritten, so its links are not findings).
wiki/_geral/ belongs to another vault: links may point there, it isn't checked.
Code blocks, inline code and formulas are ignored.

Prints one finding per line, `path:line: [kind] detail`, then a summary:

  broken      the target of a wikilink or relative link doesn't exist
  heading     the note exists, the #heading or #^block in it doesn't
  ambiguous   a bare [[Name]] that several files answer to
  table-pipe  [[Note|text]] in a table row: the | must be written \\|
  spaces      [text](a path.md): a path with spaces needs %20 or <...>
  orphan      an article linked from neither wiki/index.md nor another article
  plain       a note's `articles:` entry that isn't a quoted "[[Article]]"
  gone        a note's `files:` entry that isn't in the repository any more

Exit code: 0 when the check ran (with or without findings), 2 when it couldn't.
"""
from __future__ import annotations

import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote

from dashboard import VERBATIM, WIKI_SPECIAL, frontmatter, key, obsidian_vault, read, visible_lines, walk

SPECIAL = WIKI_SPECIAL | {"estrutura.md"}   # never orphans
NOT_A_MAP = {"readme.md", "sources.md"}    # a link from these doesn't rescue an orphan
WIKILINK = re.compile(r"\[\[([^\[\]\n]+)\]\]")
MD_LINK = re.compile(r"(?<!\])\]\((<[^<>\n]+>|(?:[^()\n]|\([^()\n]*\))+)\)")
TITLE = re.compile(r"""\s+(?:"[^"]*"|'[^']*')\s*$""")
SCHEME = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.I)
# A note or a file name must not drive the terminal or reorder the line it is printed on.
UNPRINTABLE = re.compile("[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069]")
SOURCE_FILE = re.compile(r"\.(?:pdf|docx?|pptx?|xlsx?|png|jpe?g|svg)$", re.I)


def load(p: Path) -> str:
    return read(p).lstrip("\ufeff")       # a BOM would hide the first heading or the frontmatter


def anchor(text: str) -> str:
    """Comparison key of a heading: Obsidian ignores its punctuation and case."""
    return " ".join(re.sub(r"[\W_]+", " ", key(text)).split())


class Vault:
    """Every file a link may point to, found by name the way Obsidian does."""

    def __init__(self, kb: Path):
        self.kb = kb
        prefix = obsidian_vault(kb).get("prefix", "").strip("/")
        self.root = kb.parents[len(prefix.split("/")) - 1] if prefix else kb
        self.by_name = defaultdict(list)
        self.anchors = {}
        self.listing = {}
        self.aliases = None
        for p in walk(self.root):
            self.by_name[key(p.name)].append(p)

    def wikilink(self, name: str, source: Path) -> list[Path]:
        name = name.strip()
        if name.startswith(("./", "../")):
            found = self.path(name, source)
            return [found] if found else []
        wanted = key(name)
        last = wanted.rsplit("/", 1)[-1]
        hits = self.by_name.get(last) or []
        if not last.endswith(".md"):
            # A dot in a name ("v1.2 notes") isn't an extension: try the note first.
            notes = self.by_name.get(last + ".md") or []
            hits, wanted = (notes, wanted + ".md") if notes else (hits, wanted)
        if "/" in wanted:
            hits = [p for p in hits if ("/" + key(p.as_posix())).endswith("/" + wanted)]
        return hits

    def alias(self, link: str) -> str:
        """The article that lists a broken link's name in `aliases:`, if any."""
        if self.aliases is None:
            self.aliases = {}
            for p in walk(self.kb / "wiki"):
                names = frontmatter(load(p)).get("aliases") if p.suffix.lower() == ".md" else None
                for a in [names] if isinstance(names, str) else names or []:
                    self.aliases.setdefault(key(str(a)), p.stem)
        return self.aliases.get(key(re.split(r"\\?\||#", link.strip("[]"))[0]), "")

    def path(self, target: str, source: Path) -> Path | None:
        """A relative link: from the file itself, the KB or the vault root."""
        for base in (source.parent, self.kb, self.root):
            for t in (target, target + ".md"):
                p = Path(os.path.normpath(base / t.lstrip("/")))
                p = p if p.exists() else self.same_name(p)
                if p:
                    return p
        return None

    def same_name(self, p: Path) -> Path | None:
        """`p` with each folder and file matched by `key`: the disk may hold its accents
        decomposed (NFD, common in files from a Mac or a cloud drive) and the link composed."""
        if p.parent == p or not p.name:
            return None
        parent = p.parent if p.parent.is_dir() else self.same_name(p.parent)
        if not parent:
            return None
        if parent not in self.listing:
            try:
                self.listing[parent] = {key(n): n for n in os.listdir(parent)}
            except OSError:
                self.listing[parent] = {}
        name = self.listing[parent].get(key(p.name))
        return parent / name if name else None

    def has_anchor(self, p: Path, fragment: str) -> bool:
        if p.suffix.lower() != ".md":
            return True          # document.pdf#page=3
        if p not in self.anchors:
            lines = visible_lines(load(p))
            heads = {anchor(m[1]) for m in (re.match(r"^\s{0,3}#{1,6}\s+(.+)$", x) for x in lines) if m}
            blocks = {m[1].casefold() for m in (re.search(r"(?:^|\s)\^([\w-]+)\s*$", x) for x in lines) if m}
            self.anchors[p] = heads, blocks
        heads, blocks = self.anchors[p]
        last = fragment.split("#")[-1].strip()
        return last[1:].casefold() in blocks if last.startswith("^") else anchor(last) in heads


def uncommented(value: str) -> str:
    """`value` without a trailing YAML comment; a # inside quotes or a name is not one.
    A quote opens a string only where a value starts, so the one in `it's.py` doesn't."""
    return re.sub(r"""((?<![^\[,\s])(?:"[^"]*"|'[^']*'))|(?:^|\s+)#.*$""", lambda m: m[1] or "", value)


def note_entries(text: str, field: str):
    """(line, raw value) of each entry of `field` in a note's frontmatter; `files` entries lose their comments."""
    clean = uncommented if field == "files" else str
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return
    inside = False
    for n, line in enumerate(lines[1:], 2):
        if line.strip() == "---":
            return
        m = re.match(rf"^{re.escape(field)}:\s*(.*)$", line)
        if m:
            inside = True
            value = clean(m[1].strip())
            if value.startswith("[") and value.endswith("]") and not value.startswith("[["):
                for v in re.findall(r"""\"[^\"]*\"|'[^']*'|\[\[[^\]]*\]\]|[^,]+""", value[1:-1]):
                    if v.strip():
                        yield n, v.strip()
            elif value:
                yield n, value
        elif inside and re.match(r"^\s*-\s+\S", line):
            yield n, clean(line.strip()[1:].strip())
        elif re.match(r"^\S", line):
            inside = False


def repo_root(kb: Path) -> Path | None:
    """The git repository (or worktree, where .git is a file) that holds the KB."""
    return next((p for p in (kb, *kb.parents) if (p / ".git").exists()), None)


def outside(value: str) -> bool:
    """Whether a `files:` entry is not a path inside the repository."""
    path = value.replace("\\", "/")
    if path.startswith(("/", "~")) or re.match(r"^[A-Za-z]:", path):
        return True
    path = os.path.normpath(path).replace("\\", "/")
    return path == ".." or path.startswith("../")


def check(kb: Path) -> tuple[list, dict]:
    """(findings, info): findings are (path, line, kind, detail)."""
    vault = Vault(kb)
    # A code KB has no raw/ at all; a research one with nothing in it has an unmounted folder.
    raw_expected = os.path.lexists(kb / "raw") or (kb / "wiki" / "sources.md").exists()
    raw_ok = not raw_expected or any(True for _ in walk(kb / "raw"))
    findings, linked = [], set()
    info = {"links": 0, "files": 0, "raw_skipped": 0}
    wiki = kb / "wiki"

    def show(p: Path) -> str:
        return p.relative_to(kb).as_posix()

    def is_general(p: Path) -> bool:
        return p.is_relative_to(wiki / "_geral")

    def follow(source: Path, line: int, text: str, hits: list, fragment: str, by_name: bool):
        if not hits:
            owner = vault.alias(text) if by_name else None
            hint = f" ({owner} has it as an alias: write [[{owner}|...]])" if owner else ""
            findings.append((show(source), line, "broken", text + hint))
            return
        if len(hits) > 1 and by_name:
            places = ", ".join(sorted(os.path.relpath(p, kb).replace("\\", "/") for p in hits)[:4])
            findings.append((show(source), line, "ambiguous", f"{text} -> {places}"))
        if source.is_relative_to(wiki) and source.name.lower() not in NOT_A_MAP:
            linked.update(p for p in hits if p != source)
        if fragment and not any(vault.has_anchor(p, fragment) for p in hits):
            findings.append((show(source), line, "heading", text))

    docs = [p for d in ("wiki", "outputs") for p in walk(kb / d)
            if p.suffix.lower() == ".md" and not is_general(p)]
    for p in docs:
        info["files"] += 1
        # Display formulas span lines: blank them first, keeping the line numbers.
        text = VERBATIM.sub(lambda m: m[0] if m[1] else re.sub(r"[^\n]", " ", m[0]), "\n".join(visible_lines(load(p))))
        for n, line in enumerate(text.split("\n"), 1):
            # Only a link that starts inside code is code: [[Note#Heading with `code`]] is a link.
            code = [m.span() for m in VERBATIM.finditer(line)]
            table = line.lstrip(" >").startswith("|")
            for m in WIKILINK.finditer(line):
                if any(a <= m.start() < b for a, b in code):
                    continue
                info["links"] += 1
                body = m[1]
                if table and re.search(r"(?<!\\)\|", body):
                    findings.append((show(p), n, "table-pipe", m[0]))
                target = re.split(r"\\?\|", body)[0]
                name, _, fragment = target.partition("#")
                hits = vault.wikilink(name, p) if name.strip() else [p]
                if not hits and not raw_ok and ("raw" in Path(name).parts or SOURCE_FILE.search(name.strip())):
                    info["raw_skipped"] += 1
                    continue
                follow(p, n, m[0], hits, fragment, "/" not in name)
            for m in MD_LINK.finditer(line):
                if any(a <= m.start() < b for a, b in code):
                    continue
                target = TITLE.sub("", m[1].strip())
                bracketed = target.startswith("<")
                target = target.strip("<>")
                if SCHEME.match(target):
                    continue
                info["links"] += 1
                path, _, fragment = target.partition("#")
                path, fragment = unquote(path), unquote(fragment)
                found = vault.path(path, p) if path else p
                if not found and "#" in target and vault.path(unquote(target), p):
                    found, fragment = vault.path(unquote(target), p), ""      # a # in the file name
                if not found and not raw_ok and "raw" in Path(path).parts:
                    info["raw_skipped"] += 1
                    continue
                if found and not bracketed and " " in target:
                    findings.append((show(p), n, "spaces", f"({target})"))
                follow(p, n, f"({target})", [found] if found else [], fragment, False)

    guide = kb / "KB_GUIDE.md"
    root = repo_root(kb) if guide.is_file() and frontmatter(load(guide)).get("mode") == "code" else None
    for p in walk(kb / "notes"):
        if p.suffix.lower() != ".md" or p.name.lower() == "readme.md":
            continue
        note = load(p)
        for n, value in note_entries(note, "articles"):
            info["links"] += 1
            quoted = value[:1] in "\"'" and value[-1:] == value[:1]
            inner = value.strip("\"'")
            link = WIKILINK.fullmatch(inner)
            if not (quoted and link):
                findings.append((show(p), n, "plain", value))
            name = re.split(r"\\?\||#", link[1] if link else inner)[0]
            if not vault.wikilink(name, p) and not vault.path(name, p):
                findings.append((show(p), n, "broken", value))
        for n, value in note_entries(note, "files") if root else ():
            value = value.strip("\"'")
            if not value:
                continue
            if outside(value):          # never looked up on disk
                findings.append((show(p), n, "gone", f"{value} (not a path inside the repository)"))
            elif not (root / value).exists() and not vault.same_name(root / value):
                findings.append((show(p), n, "gone", value))

    for p in docs:
        if p.is_relative_to(wiki) and p.name.lower() not in SPECIAL and p not in linked:
            findings.append((show(p), 1, "orphan", p.stem))
    return sorted(findings), info


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: check_links.py [<kb>]", file=sys.stderr)
        return 2
    kb = Path(os.path.abspath(args[0] if args else "."))
    if not (kb / "wiki").is_dir():
        print(f"error: no wiki/ in {kb}", file=sys.stderr)
        return 2
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    findings, info = check(kb)
    for path, line, kind, detail in findings:
        print(UNPRINTABLE.sub("?", f"{path}:{line}: [{kind}] {detail}"))
    if info["raw_skipped"]:
        print(f"warning: raw/ is missing or empty (an unmounted folder?); {info['raw_skipped']} links into it were not checked")
    kinds = ", ".join(f"{k} {n}" for k, n in sorted(Counter(f[2] for f in findings).items())) or "no problems"
    print(f"{info['links']} links in {info['files']} files: {kinds}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
