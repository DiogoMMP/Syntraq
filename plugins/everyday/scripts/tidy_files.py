#!/usr/bin/env python3
"""Rename, number and move the files of one folder, and undo it. Standard library only.

  python <plugin>/scripts/tidy_files.py scan <folder> [--recursive] [--duplicates] [--limit N]
  python <plugin>/scripts/tidy_files.py plan <rules.json> [--limit N] [--state DIR]
  python <plugin>/scripts/tidy_files.py apply <plan.json> [--state DIR]
  python <plugin>/scripts/tidy_files.py undo [<log.json>] [--state DIR]
  python <plugin>/scripts/tidy_files.py history [--state DIR]

scan and plan change nothing in the folder. apply only renames inside it (and makes folders): it never
overwrites a file or takes one out of it, and writes its log before the first change, so undo can put
back every file that hasn't changed since. Plans and logs are kept in --state (default
~/.syntraq/organize-files).

The rules file of `plan` (paths relative to "root", with /):

  {"root": "C:/Users/x/Fotos",
   "rules": [{"files": ["*.jpg"], "order": "taken", "folder": "{year}/Natal", "name": "Natal ({n})", "start": 1}],
   "moves": [{"from": "scan0001.pdf", "to": "Faturas/Fatura da luz 2026-12.pdf"}],
   "duplicates": "Repetidos"}

Exit code: 0 ran; 1 the plan has problems, or apply or undo didn't finish; 2 wrong usage, a file that
can't be read or a folder that is refused.
"""
from __future__ import annotations

import argparse
import ctypes
import errno
import hashlib
import json
import os
import re
import secrets
import stat
import struct
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from fnmatch import fnmatchcase
from itertools import islice
from pathlib import Path
from typing import List, Optional, Tuple

# A file name must not drive the terminal or reorder the line it is printed on.
UNPRINTABLE = re.compile("[\x00-\x1f\x7f-\x9f\u061c\u200e\u200f\u2028-\u202e\u2066-\u2069]")
PROJECT = ("package.json", "pyproject.toml", "Cargo.toml", "go.mod", "pom.xml", "*.sln", "*.csproj", "*.lrcat",
           "node_modules", ".venv", ".obsidian")
LIBRARY_SUFFIXES = (".photoslibrary", ".app", ".lrdata")
SYSTEM_VARIABLES = ("SystemRoot", "ProgramFiles", "ProgramFiles(x86)", "ProgramData", "APPDATA", "LOCALAPPDATA")
SYSTEM_FOLDERS = ("/bin", "/boot", "/dev", "/etc", "/lib", "/opt", "/proc", "/sbin", "/sys", "/usr", "/var",
                  "/System", "/Library", "/Applications", "~/Library", "~/.config")
SYSTEM_FILES = {"desktop.ini", "thumbs.db"}
TEMPORARY = {".tmp", ".part", ".crdownload"}
PHOTOS = {".jpg", ".jpeg", ".heic", ".heif", ".tif", ".tiff", ".dng", ".cr2", ".nef", ".arw", ".png"}
VIDEOS = {".mp4", ".mov", ".m4v"}
SIDECARS = {".xmp", ".aae"}
ORIGINS = ("photo", "video", "name", "modified")          # best first
ORDERS = ("taken", "name", "modified")
RESERVED = re.compile(r"(?i)^(con|prn|aux|nul|com[1-9¹²³]|lpt[1-9¹²³])\s*(\.|$)")
BAD_CHARACTERS = re.compile(r'[<>:"/\\|?*\x00-\x1f\x7f-\x9f]')
DATE_MARKS = {"date", "year", "month"}
TMP_NAME = re.compile(r"\.tidy-[0-9a-f]{8}\.tmp")
MAX_MARKERS, MAX_ENTRIES, MAX_BOXES = 8, 512, 10000      # a crafted file must not keep scan busy
NAME_DATE = re.compile(r"(?<!\d)(\d{4})(-?)(\d{2})\2(\d{2})(?!\d)(?:(?:[ _T-]| at )(\d{2})[.:h-]?(\d{2})[.:m-]?(\d{2})(?!\d))?")


class Refused(Exception):
    """Wrong usage, a file that can't be read or a refused folder: exit code 2."""


def clean(text) -> str:
    return UNPRINTABLE.sub("?", str(text))


def natural(text: str) -> tuple:
    """Sort key with the numbers as integers, ignoring case."""
    parts = re.split(r"(\d+)", text)
    return tuple(int(x) if i % 2 else x.casefold() for i, x in enumerate(parts))


def same(path: str) -> str:
    """Comparison key: two names that a disk may take for one another."""
    return unicodedata.normalize("NFC", path).casefold()


def split_rel(rel: str) -> Tuple[str, str]:
    folder, _, name = rel.rpartition("/")
    return folder, name


def join(folder: str, name: str) -> str:
    return f"{folder}/{name}" if folder else name


def group_stem(name: str) -> str:
    """The name that a file shares with its pairs: IMG_1 for IMG_1.jpg and IMG_1.jpg.xmp."""
    stem, ext = os.path.splitext(name)
    if ext.lower() in SIDECARS:
        inner, inner_ext = os.path.splitext(stem)
        if re.fullmatch(r"\.[A-Za-z0-9]{1,5}", inner_ext):
            return inner
    return stem


def group_key(rel: str) -> str:
    folder, name = split_rel(rel)
    return same(join(folder, group_stem(name)))


# --- which folders and files may be touched -----------------------------------------------------

def is_library(name: str) -> bool:
    return name.lower().endswith(LIBRARY_SUFFIXES)


def has_marker(folder: Path, patterns) -> bool:
    try:
        names = os.listdir(folder)
    except OSError:
        return False
    return any(fnmatchcase(n.lower(), p.lower()) for n in names for p in patterns)


def is_project(folder: Path) -> bool:
    """A subfolder whose names belong to a program: never walked into, never changed."""
    return is_library(folder.name) or has_marker(folder, PROJECT + (".git", "KB_GUIDE.md"))


def plain_path(text: str) -> Optional[str]:
    """A Windows path without its long-path spelling; None for device paths and administrative shares."""
    t = text.replace("/", "\\")
    if t.upper().startswith("\\\\?\\UNC\\"):
        t = "\\\\" + t[8:]
    elif t.startswith("\\\\?\\") and re.match(r"[A-Za-z]:", t[4:]):
        t = t[4:]
    if t.startswith(("\\\\?\\", "\\\\.\\")) or re.match(r"\\\\[^\\]+\\([a-z]|admin)\$(\\|$)", t, re.I):
        return None
    return t


def windows_drive_reason(parts: tuple) -> Optional[str]:
    """Why a resolved POSIX path is refused as part of a Windows drive mounted at /mnt/<letter> (WSL)."""
    if len(parts) < 3 or parts[:2] != ("/", "mnt") or not re.fullmatch("[a-z]", parts[2]):
        return None
    rest = [x.lower() for x in parts[3:]]
    if not rest:
        return "the root of a drive"
    if rest[0] in ("windows", "program files", "program files (x86)", "programdata"):
        return "a system folder"
    if rest[0] == "users":
        if len(rest) < 3:
            return "your home folder"
        if rest[2] == "appdata":
            return "a system folder"
    return None


def same_dir(a: Path, b: Path) -> bool:
    """One folder under two spellings, as on a disk that ignores case."""
    if a == b:
        return True
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def within(path: Path, folder: Path) -> bool:
    return any(same_dir(q, folder) for q in (path, *path.parents))


def system_folders() -> List[Path]:
    if os.name == "nt":
        folders = [Path(os.environ[v]) for v in SYSTEM_VARIABLES if os.environ.get(v)]
        # All of AppData (LocalLow too), when LOCALAPPDATA is where Windows puts it.
        folders += [f.parent for f in [Path(os.environ.get("LOCALAPPDATA") or "")] if f.parent.name.lower() == "appdata"]
        return [f.resolve() for f in folders]
    return [Path(os.path.expanduser(f)).resolve() for f in SYSTEM_FOLDERS]


def mac_cloud(p: Path, library: Path) -> bool:
    """iCloud Drive and the folders of other cloud providers, which macOS keeps inside ~/Library."""
    icloud, storage = library / "Mobile Documents" / "com~apple~CloudDocs", library / "CloudStorage"
    return within(p, icloud) or any(same_dir(q.parent, storage) for q in (p, *p.parents))


def resolved(folder) -> Optional[Path]:
    """The folder as the script will use it; None for a spelling that is refused."""
    if os.name != "nt":
        return Path(folder).resolve()
    text = plain_path(str(folder))
    if text is None:
        return None
    text = plain_path(str(Path(text).resolve()))           # a mapped drive may lead to a share
    return None if text is None else Path(text)


def refuse(folder: Path) -> Optional[str]:
    """Why this folder may not be organised, or None."""
    p = resolved(folder)
    if p is None:
        return "a device path or an administrative share"
    if not p.is_dir():
        return "not a folder"
    if p.parent == p or os.path.ismount(p):
        return "the root of a drive"
    home = Path.home().resolve()
    if any(same_dir(p, q) for q in (home, *home.parents)):
        return "your home folder"
    if os.name != "nt" and windows_drive_reason(p.parts):
        return windows_drive_reason(p.parts)
    temp = Path(tempfile.gettempdir()).resolve()
    if not within(p, temp):
        library = home / "Library"
        for system in system_folders():
            # A home inside a system folder (/var/home/...) is still the user's to organise.
            if within(p, home) and within(home, system):
                continue
            if sys.platform == "darwin" and same_dir(system, library) and mac_cloud(p, library):
                continue
            # Inside one, or holding one.
            if within(p, system) or any(same_dir(p, q) for q in system.parents):
                return "a system folder"
    chain = (p, *p.parents)
    if any(os.path.lexists(q / ".git") for q in chain):
        return "inside a git repository"
    if any((q / "KB_GUIDE.md").exists() for q in chain):
        return "a knowledge base: its links depend on these names"
    if has_marker(p, PROJECT) or any(is_library(q.name) for q in chain):
        return "a project or an app library"
    return None


def is_link(path) -> bool:
    """A symbolic link or a junction. Cloud placeholders are reparse points too, but not links."""
    try:
        st = os.lstat(path)
    except OSError:
        return False
    return stat.S_ISLNK(st.st_mode) or bool(getattr(st, "st_reparse_tag", 0) & 0x20000000)


def files_in(root: Path, recursive: bool) -> Tuple[List[Path], List[Tuple[str, str]]]:
    """The files of `root`, and what was skipped as (relative path, reason)."""
    files, skipped = [], []
    pending = [Path(root)]
    while pending:
        folder = pending.pop()
        try:
            entries = sorted(os.scandir(folder), key=lambda e: natural(e.name))
        except OSError:
            skipped.append((folder.relative_to(root).as_posix(), "unreadable"))
            continue
        for entry in entries:
            path = folder / entry.name
            rel = path.relative_to(root).as_posix()
            link = is_link(path)
            directory = not link and entry.is_dir(follow_symlinks=False)
            if directory and not recursive:
                continue
            lower = entry.name.lower()
            reason = ("link" if link else
                      "project" if directory and is_project(path) else
                      "hidden" if lower.startswith((".", "~$")) else
                      "system" if lower in SYSTEM_FILES else
                      "temporary" if not directory and os.path.splitext(lower)[1] in TEMPORARY else "")
            if reason:
                skipped.append((rel, reason))
            elif directory:
                pending.append(path)
            elif entry.is_file(follow_symlinks=False):
                files.append(path)
    files.sort(key=lambda p: natural(p.relative_to(root).as_posix()))
    return files, skipped


def online_only(st: os.stat_result) -> bool:
    """A cloud file that isn't on this computer: opening it would download it (Windows, macOS)."""
    return bool(getattr(st, "st_file_attributes", 0) & (0x1000 | 0x400000)
                or getattr(st, "st_flags", 0) & 0x40000000)                    # SF_DATALESS


# --- dates --------------------------------------------------------------------------------------

def tiff_date(data: bytes, base: int) -> Optional[datetime]:
    order = "<" if data[base:base + 2] == b"II" else ">"

    def number(fmt: str, offset: int) -> int:
        return struct.unpack_from(order + fmt, data, base + offset)[0]

    def entries(offset: int) -> dict:
        found = {}
        for i in range(min(number("H", offset), MAX_ENTRIES)):
            at = offset + 2 + 12 * i
            found[number("H", at)] = (number("I", at + 4), at + 8)
        return found

    def date(entry) -> Optional[datetime]:
        if not entry:
            return None
        count, at = entry
        start = base + number("I", at)
        if count < 19 or start + count > len(data):
            return None
        try:
            return datetime.strptime(data[start:start + 19].decode("ascii"), "%Y:%m:%d %H:%M:%S")
        except ValueError:
            return None

    try:
        first = entries(number("I", 4))
        exif = entries(number("I", first[0x8769][1])) if 0x8769 in first else {}
        return date(exif.get(0x9003)) or date(exif.get(0x9004)) or date(first.get(0x0132))
    except (struct.error, ValueError, IndexError):
        return None


def exif_date(data: bytes) -> Optional[datetime]:
    """When the photo was taken, from the TIFF header at the start or after `Exif\\0\\0`."""
    headers = (b"II*\0", b"MM\0*")
    starts = [0] + [m.end() for m in islice(re.finditer(rb"Exif\0\0", data), MAX_MARKERS)]
    for start in starts:
        if data[start:start + 4] in headers:
            found = tiff_date(data, start)
            if found:
                return found
    return None


def movie_date(path: Path) -> Optional[datetime]:
    """The creation time in moov/mvhd of an MP4 or MOV file, in local time."""
    try:
        with open(path, "rb") as f:
            position, end, boxes = 0, os.fstat(f.fileno()).st_size, 0
            while position + 8 <= end and boxes < MAX_BOXES:
                boxes += 1
                f.seek(position)
                size, kind = struct.unpack(">I4s", f.read(8))
                header = 8
                if size == 1:
                    size, header = struct.unpack(">Q", f.read(8))[0], 16
                elif size == 0:
                    size = end - position
                if size < header:
                    return None
                if kind == b"moov":
                    position, end = position + header, min(end, position + size)
                    continue
                if kind == b"mvhd":
                    version = f.read(4)[0]
                    seconds = struct.unpack(">Q" if version == 1 else ">I", f.read(8 if version == 1 else 4))[0]
                    if not seconds:
                        return None
                    utc = datetime(1904, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=seconds)
                    # Older than any camera, and local time before 1970 fails on Windows.
                    return utc.astimezone().replace(tzinfo=None) if utc.year >= 1990 else None
                position += size
    except (OSError, struct.error, ValueError, OverflowError, IndexError):
        return None
    return None


def name_date(stem: str) -> Optional[datetime]:
    """A date written in the name: 20261224_153012, 2026-12-24 15.30.12, IMG-20261224-WA0001."""
    for m in NAME_DATE.finditer(stem):
        year, month, day = int(m[1]), int(m[3]), int(m[4])
        if not 1990 <= year <= datetime.now().year + 1:
            continue
        try:
            found = datetime(year, month, day)
        except ValueError:
            continue
        try:
            return found.replace(hour=int(m[5] or 0), minute=int(m[6] or 0), second=int(m[7] or 0))
        except ValueError:
            return found
    return None


def modified_date(st: os.stat_result) -> datetime:
    try:
        return datetime.fromtimestamp(st.st_mtime)
    except (OSError, OverflowError, ValueError):
        return datetime(1970, 1, 1)


def taken(path: Path) -> Tuple[datetime, str]:
    """(date, origin): from inside the file, else from its name, else when it was modified."""
    st = os.stat(path)
    ext = path.suffix.lower()
    if not online_only(st):
        found, origin = None, ""
        if ext in PHOTOS:
            try:
                with open(path, "rb") as f:
                    found, origin = exif_date(f.read(4 * 1024 * 1024)), "photo"
            except OSError:
                pass
        elif ext in VIDEOS:
            found, origin = movie_date(path), "video"
        if found and found.year >= 1990:
            return found, origin
    found = name_date(path.stem)
    return (found, "name") if found else (modified_date(st), "modified")


# --- what is in the folder ----------------------------------------------------------------------

def series(files: List[Path]) -> List[dict]:
    """Names that end in a number, by folder: the numbered series that already exist."""
    found = {}
    for path in files:
        stem = group_stem(path.name)
        m = re.match(r"^(.+ \()(\d+)(\))$", stem) or re.match(r"^(.*?\D)(\d+)()$", stem)
        if not m:
            continue
        folder = path.parent.as_posix()
        pattern = m[1] + "{n}" + m[3]
        entry = found.setdefault((folder, same(pattern)), {"folder": folder, "pattern": pattern, "groups": {}})
        entry["groups"][same(stem)] = m[2]
    result = []
    for entry in found.values():
        texts = entry.pop("groups").values()
        if len(texts) < 2:
            continue
        numbers = {int(t) for t in texts}
        missing = []
        n = min(numbers)
        while n < max(numbers) and len(missing) < 20:
            if n not in numbers:
                missing.append(n)
            n += 1
        result.append({**entry, "count": len(texts), "highest": max(numbers), "digits": max(map(len, texts)), "missing": missing})
    return sorted(result, key=lambda e: (natural(e["folder"]), natural(e["pattern"])))


def duplicates(files: List[Path]) -> List[List[Path]]:
    """Groups of files with the same content; in each, the first is the one to keep."""
    sizes = defaultdict(list)
    for path in files:
        try:
            st = os.stat(path)
        except OSError:
            continue
        if st.st_size and not online_only(st):
            sizes[st.st_size].append(path)
    groups = defaultdict(list)
    for size, paths in sizes.items():
        if len(paths) < 2:
            continue
        for path in paths:
            digest = hashlib.sha256()
            try:
                with open(path, "rb") as f:
                    for block in iter(lambda: f.read(1024 * 1024), b""):
                        digest.update(block)
            except OSError:
                continue
            groups[size, digest.hexdigest()].append(path)

    def order(path: Path):
        return len(path.parts), len(group_stem(path.name)), natural(path.as_posix())

    return sorted((sorted(g, key=order) for g in groups.values() if len(g) > 1), key=lambda g: order(g[0]))


# --- the plan -----------------------------------------------------------------------------------

def known(entry, keys, what: str) -> None:
    if not isinstance(entry, dict):
        raise Refused(f"{what} must be an object")
    for key in entry:
        if key not in keys:
            raise Refused(f"unknown key: {key}")


def pattern_regex(pattern: str) -> re.Pattern:
    """`*` and `?` stay inside one folder; `**` is any number of folders."""
    out = ""
    for token in re.split(r"(\*\*/|\*\*|\*|\?)", same(pattern)):
        out += {"**/": "(?:[^/]+/)*", "**": ".*", "*": "[^/]*", "?": "[^/]"}.get(token, re.escape(token))
    return re.compile(out + r"\Z")


def check_rules(rules: dict) -> None:
    known(rules, ("root", "rules", "moves", "duplicates"), "the rules file")
    if not isinstance(rules.get("root"), str) or not os.path.isabs(rules["root"]):
        raise Refused('"root" must be an absolute path')
    if not any(rules.get(k) for k in ("rules", "moves", "duplicates")):
        raise Refused('the rules file needs "rules", "moves" or "duplicates"')
    if not isinstance(rules.get("duplicates", ""), str):
        raise Refused('"duplicates" must be a folder name')
    if not isinstance(rules.get("rules", []), list) or not isinstance(rules.get("moves", []), list):
        raise Refused('"rules" and "moves" must be lists')
    for move in rules.get("moves", []):
        known(move, ("from", "to"), "a move")
        if not all(isinstance(move.get(k), str) and move[k] for k in ("from", "to")):
            raise Refused('a move needs "from" and "to"')
    for rule in rules.get("rules", []):
        known(rule, ("files", "order", "folder", "name", "start"), "a rule")
        files = rule.get("files")
        if not isinstance(files, list) or not files or not all(isinstance(f, str) for f in files):
            raise Refused('a rule needs "files": a list of patterns')
        if not all(isinstance(rule.get(k, ""), str) for k in ("folder", "name")):
            raise Refused('"folder" and "name" must be text')
        if not rule.get("folder") and not rule.get("name"):
            raise Refused('a rule needs "folder" or "name"')
        for key, allowed in (("name", DATE_MARKS | {"n", "name"}), ("folder", DATE_MARKS)):
            for mark in re.findall(r"\{([^{}]*)\}", rule.get(key, "")):
                if mark not in allowed:
                    raise Refused(f"unknown placeholder: {{{mark}}}")
        if re.search(r"[/\\]", rule.get("name", "")):
            raise Refused('bad-name: a name cannot contain / or \\ (use "folder")')
        if "order" in rule and rule["order"] not in ORDERS:
            raise Refused('"order" must be taken, name or modified')
        if "{n}" in rule.get("name", "") and "order" not in rule:
            raise Refused('a numbered rule needs "order"')
        start = rule.get("start", 0)
        if not isinstance(start, int) or isinstance(start, bool) or start < 0:
            raise Refused('"start" must be a whole number, 0 or more')


def render(template: str, when: Optional[datetime], name: str) -> str:
    def value(m):
        if m[1] == "name":
            return name
        return when.strftime({"date": "%Y-%m-%d", "year": "%Y", "month": "%m"}[m[1]])

    return re.sub(r"\{(date|year|month|name)\}", value, template)


def listing(folder: Path, cache: dict) -> dict:
    """Comparison key -> the names in `folder` that answer to it."""
    if folder not in cache:
        names = defaultdict(list)
        try:
            for n in os.listdir(folder):
                names[same(n)].append(n)
        except OSError:
            pass
        cache[folder] = names
    return cache[folder]


def on_disk(root: Path, rel: str, cache: dict) -> str:
    """`rel` spelled as the disk spells it, when only one name answers to it."""
    parts, folder = [], root
    for part in rel.split("/"):
        names = listing(folder, cache).get(same(part), [])
        parts.append(part if part in names or len(names) != 1 else names[0])
        folder = folder / parts[-1]
    return "/".join(parts)


def safe(root: Path, rel: str) -> bool:
    """A relative path that stays inside `root` and goes through no link."""
    if not rel or "\0" in rel or rel.startswith(("/", "\\")) or re.match(r"^[A-Za-z]:", rel) or (os.name == "nt" and "\\" in rel):
        return False
    parts = rel.split("/")
    if any(p in ("", ".", "..") for p in parts):
        return False
    path = root
    for part in parts:
        path = path / part
        if is_link(path):
            return False
    return True


def entries(root: Path, rel: str, cache: dict) -> List[str]:
    """What is on disk under this name, ignoring case and the Unicode form."""
    matches = [""]
    for part in rel.split("/"):
        matches = [join(f, n) for f in matches for n in listing(root / f, cache).get(same(part), [])]
    return matches


def suffix(rel: str) -> str:
    """What follows the name a file shares with its pairs, in this file's own spelling."""
    name = split_rel(rel)[1]
    return name[len(group_stem(name)):]


def numbered_copy(rel: str, n: int) -> str:
    folder, name = split_rel(rel)
    return rel if n == 1 else join(folder, f"{group_stem(name)} ({n}){suffix(rel)}")


def build(rules: dict, root: Path) -> dict:
    """The moves these rules ask for. Reads the folder, changes nothing."""
    check_rules(rules)
    paths, _ = files_in(root, True)
    files = {p.relative_to(root).as_posix(): p for p in paths}
    cache, targets, handled, warnings, unnumbered = {}, {}, set(), [], set()

    for move in rules.get("moves", []):
        source = move["from"].replace("\\", "/") if os.name == "nt" else move["from"]
        source = on_disk(root, source, cache) if safe(root, source) else source
        if source in targets:
            raise Refused(f"moved twice: {source}")
        targets[source] = move["to"]
        handled.add(source)

    pairs_of = defaultdict(list)
    for rel in files:
        pairs_of[group_key(rel)].append(rel)
    for moved in list(targets):
        for other in pairs_of.get(group_key(moved), []):
            if other not in targets:
                warnings.append(f"pair: {other} is not moved with {moved}")

    repeated = rules.get("duplicates", "").rstrip("/")
    if repeated:
        prefix = same(repeated) + "/"
        parked = {rel for rel in files if same(rel).startswith(prefix)}        # copies from before stay there
        found = duplicates([p for rel, p in files.items() if rel not in parked])
        copies = {p.relative_to(root).as_posix() for group in found for p in group[1:]} - handled
        while True:                                       # a copy stays when one of its pairs isn't one
            held = {}
            for rel in copies:
                others = [o for o in pairs_of[group_key(rel)] if o != rel and o not in copies]
                if others:
                    held[rel] = others[0]
            if not held:
                break
            for rel, other in sorted(held.items()):
                warnings.append(f"pair: {rel} not moved: {other} is not a copy")
                copies.discard(rel)
        taken_names = {same(t) for t in targets.values()}
        together = defaultdict(list)
        for rel in sorted(copies, key=natural):
            together[group_key(rel)].append(rel)
        owners = {same(join(repeated, rel)): key for key, group in together.items() for rel in group}
        for key, group in together.items():
            n = 1
            while True:                                # an earlier copy from the same place keeps its name
                names = {rel: join(repeated, numbered_copy(rel, n)) for rel in group}
                if not any(same(t) in taken_names or owners.get(same(t), key) != key           # another copy's own name
                           or (safe(root, t) and entries(root, t, cache)) for t in names.values()):
                    break
                n += 1
            targets.update(names)
            taken_names |= {same(t) for t in names.values()}
        handled |= copies | parked

    dates, used_dates = {}, {}

    def date_of(group) -> Tuple[datetime, str]:
        """The date of the group's file with the best origin."""
        key = group_key(group[0])
        if key not in dates:
            found = [taken(files[rel]) for rel in group]
            dates[key] = min(found, key=lambda d: ORIGINS.index(d[1]))
        return dates[key]

    numbered, counters, existing, ordered_by_modified, kept = [], {}, {}, set(), set()
    for rule in rules.get("rules", []):
        template, folder_template = rule.get("name", ""), rule.get("folder", "").rstrip("/")
        order = rule.get("order")
        marks = set(re.findall(r"\{(\w+)\}", template + "/" + folder_template))
        regexes = [pattern_regex(p) for p in rule["files"]]
        groups = defaultdict(list)
        for rel in files:
            if rel not in handled:
                groups[group_key(rel)].append(rel)
        chosen = [g for g in groups.values() if any(r.match(same(rel)) for r in regexes for rel in g)]

        def sort_key(group):
            by_name = natural(unicodedata.normalize("NFC", group_key(group[0])))
            if order == "taken":
                return date_of(group)[0], by_name
            if order == "modified":
                return min(os.stat(files[rel]).st_mtime_ns for rel in group), by_name
            return (by_name,)

        for group in sorted(chosen, key=sort_key):
            handled.update(group)
            here, first = split_rel(group[0])
            stem = group_stem(first)
            when = None
            if order == "taken" or marks & DATE_MARKS:
                when, origin = date_of(group)
                for rel in group:
                    used_dates[rel] = origin
                    if origin == "modified":
                        ordered_by_modified.add(rel)
            folder = render(folder_template, when, stem) if folder_template else here
            if "{n}" in template:
                pieces = [render(piece, when, stem) for piece in template.split("{n}")]
                key = same(folder), same("{n}".join(pieces))
                regex = re.compile(r"(\d+)".join(re.escape(same(p)) for p in pieces) + r"\Z")
                # Already part of this series: only "start" renumbers it.
                if "start" not in rule and same(here) == same(folder) and regex.match(same(stem)):
                    kept.update(group)
                    continue
                numbered.append((group, folder, pieces, key, regex, rule.get("start")))
            else:
                new = render(template, when, stem) if template else stem
                for rel in group:
                    targets[rel] = join(folder, new + suffix(rel))
                    unnumbered.add(rel)

    # A series continues after the files that stay in the destination.
    leaving = handled - kept
    for group, folder, pieces, key, regex, start in numbered:
        if key in existing:
            continue
        found = []
        destination = root / folder if folder == "" or safe(root, folder) else None
        if destination is not None and destination.is_dir():
            here = on_disk(root, folder, cache) if folder else ""
            for name in os.listdir(root / here):
                m = regex.match(same(group_stem(name)))
                if m and join(here, name) not in leaving and (root / here / name).is_file():
                    found.append(m[1])
        existing[key] = (max(map(int, found)), max(map(len, found))) if found else None

    started, numbers = set(), []
    for group, folder, pieces, key, regex, start in numbered:
        if start is not None and (key, start) not in started:
            counters[key] = start
            started.add((key, start))
        elif key not in counters:
            counters[key] = existing[key][0] + 1 if existing[key] else 1
        numbers.append(counters[key])
        counters[key] += 1
    last = defaultdict(int)
    for item, n in zip(numbered, numbers):
        last[item[3]] = max(last[item[3]], n)
    for (group, folder, pieces, key, regex, start), n in zip(numbered, numbers):
        before = existing[key]
        width = max(2, len(str(last[key])), before[1] if before else 0)
        if before and width > before[1]:
            warning = f"digits: existing files use {before[1]} digits, the new ones need {width}"
            if warning not in warnings:
                warnings.append(warning)
        new = str(n).zfill(width).join(pieces)
        for rel in group:
            targets[rel] = join(folder, new + suffix(rel))

    if ordered_by_modified:
        warnings.append(f"modified: {len(ordered_by_modified)} files dated by when they were modified, no other date found")

    moves = []
    for source, target in targets.items():
        if source == target:
            continue
        move = {"from": source, "to": target, "size": 0, "mtime_ns": 0}
        if safe(root, source) and (root / source).is_file():
            st = os.stat(root / source)
            move["size"], move["mtime_ns"] = st.st_size, st.st_mtime_ns
        if source in unnumbered:
            move["unnumbered"] = True
        moves.append(move)
    moves.sort(key=lambda m: natural(m["to"]))
    counted = Counter(used_dates.values())
    return {"version": 1, "root": str(root), "created": datetime.now().isoformat(timespec="seconds"), "moves": moves,
            "warnings": warnings, "dates": {o: counted[o] for o in ORIGINS if counted[o]}}


def bad_name(name: str) -> bool:
    return bool(BAD_CHARACTERS.search(name) or name.endswith((" ", ".")) or RESERVED.match(name) or len(name) > 255)


def problems(plan: dict) -> List[str]:
    """What stops this plan, one `<type>: <detail>` per line."""
    root = Path(plan["root"])
    found, cache = [], {}
    moves = plan["moves"]
    sources = {m["from"] for m in moves}
    by_target = defaultdict(list)
    for m in moves:
        by_target[same(m["to"])].append(m)
    projects = {}

    def in_project(folder: Path) -> bool:
        if folder not in projects:                    # asked once: listing a big folder per file is slow
            projects[folder] = folder.is_dir() and is_project(folder)
        return projects[folder]

    for group in by_target.values():
        if len(group) > 1:
            hint = "; add {n} to the name" if any(m.get("unnumbered") for m in group) else ""
            found.append(f"collision: {group[0]['to']} (from {', '.join(m['from'] for m in group)}){hint}")
    for source, count in Counter(same(m["from"]) for m in moves).items():
        if count > 1 and len({m["from"] for m in moves if same(m["from"]) == source}) == 1:
            found.append(f"collision: {source} is moved twice")

    for m in moves:
        source, target = m["from"], m["to"]
        # A backslash in a new name is a bad name; in a source it would hide the folders it goes through.
        outside = [rel for rel, checked in ((source, source), (target, target.replace("\\", "_"))) if not safe(root, checked)]
        if outside:
            found.extend(f"outside: {rel}" for rel in outside)
            continue
        for rel in (source, target):
            folder = root
            for part in rel.split("/")[:-1]:
                folder = folder / part
                if is_library(part) or in_project(folder):
                    found.append(f"project: {rel}")
                    break

        # Only names that don't exist yet are being made up.
        folder, parts = root, target.split("/")
        for i, part in enumerate(parts):
            made = i == len(parts) - 1 or part not in listing(folder, cache).get(same(part), [])
            if made and bad_name(part):
                found.append(f"bad-name: {target}")
                break
            folder = folder / part

        if os.path.splitext(source)[1] != os.path.splitext(target)[1]:
            found.append(f"extension: {source} -> {target}")
        if os.name == "nt" and len(str(root / target)) >= 260:
            found.append(f"too-long: {target}")

        folders = [""]
        for i, part in enumerate(parts):
            matches = [join(f, n) for f in folders for n in listing(root / f, cache).get(same(part), [])]
            if i == len(parts) - 1:
                if any(x not in sources or (root / x).is_dir() for x in matches):
                    found.append(f"exists: {target}")
            elif any(not (root / x).is_dir() for x in matches):
                found.append(f"exists: {target} (a folder of it is a file)")
                break
            if i < len(parts) - 1 and same("/".join(parts[:i + 1])) in by_target:
                found.append(f"collision: {'/'.join(parts[:i + 1])} is both a file and a folder")
            folders = matches

        try:
            st = os.lstat(root / source)
        except OSError:
            found.append(f"gone: {source}")
            continue
        if not stat.S_ISREG(st.st_mode):
            found.append(f"gone: {source} is not a file")
        elif (st.st_size, st.st_mtime_ns) != (m["size"], m["mtime_ns"]):
            found.append(f"changed: {source}")
    return list(dict.fromkeys(found))


# --- apply and undo -----------------------------------------------------------------------------

def alias(current: Path, target: Path) -> bool:
    """`target` is `current` itself, spelled differently (case or Unicode form)."""
    return (os.path.lexists(current) and os.path.lexists(target) and os.path.samefile(current, target)
            and os.path.samefile(current.parent, target.parent) and target.name not in os.listdir(target.parent))


def free(current: Path, target: Path) -> bool:
    """Nothing is at `target`, or it is `current` itself under another case."""
    return not os.path.lexists(target) or alias(current, target)


def exclusive_rename(src, dst, platform: Optional[str] = None, libc=None) -> None:
    """Rename on Linux or macOS with the call that fails when `dst` exists; no fallback that could overwrite."""
    platform = platform or sys.platform
    libc = libc or ctypes.CDLL(None, use_errno=True)
    unsupported = "this system or file system cannot rename without risking an overwrite"
    a, b = os.fsencode(src), os.fsencode(dst)
    if platform == "darwin":
        call, args = getattr(libc, "renamex_np", None), (a, b, 0x4)                    # RENAME_EXCL
    elif platform.startswith("linux"):
        call, args = getattr(libc, "renameat2", None), (-100, a, -100, b, 0x1)         # AT_FDCWD, RENAME_NOREPLACE
    else:
        call, args = None, ()
    if call is None:
        raise OSError(f"{unsupported}: {dst}")
    ctypes.set_errno(0)
    if call(*args) == 0:
        return
    code = ctypes.get_errno()
    if code == errno.EEXIST:
        raise FileExistsError(code, "destination exists", str(dst))
    if code in (errno.EINVAL, errno.ENOSYS, errno.ENOTSUP, errno.EOPNOTSUPP):
        raise OSError(f"{unsupported}: {dst}")
    raise OSError(code, os.strerror(code), str(src))


def rename(src: Path, dst: Path) -> None:
    """Rename that never replaces a file."""
    # os.rename refuses an existing target on Windows; an alias can only replace itself.
    if sys.platform == "win32" or alias(src, dst):
        os.rename(src, dst)
    else:
        exclusive_rename(src, dst)


def steps_path(log_path: Path) -> Path:
    return log_path.with_name(log_path.name + ".steps")


def note(log_path: Path, line: str) -> None:
    with open(steps_path(log_path), "a", encoding="utf-8") as f:
        f.write(line + "\n")
        to_disk(f)


def outcome(log_path: Path) -> dict:
    """How the last undo of a log ended: {"tried": date}, {"undone": date} or {}."""
    try:
        text = steps_path(log_path).read_text(encoding="utf-8")
    except OSError:
        return {}
    marks = re.findall(r"^(tried|undone) (\S+)\n", text, re.M)
    return dict(marks[-1:])


def rename_all(root: Path, log: dict, log_path: Path, pending: List[int], goal: str) -> List[int]:
    """Take each pair of `pending` to its `goal` ("to" or "from"); returns those whose place is taken.
    Each rename is noted beside the log, so an interrupted run can be undone."""
    pairs = log["moves"]

    def current(i):
        return root / (pairs[i].get("real") or pairs[i][pairs[i]["at"]])       # as the disk spells it

    def target(i):
        return root / pairs[i][goal]

    def move(i, state):
        rename(current(i), root / pairs[i][state])
        pairs[i]["at"] = state
        pairs[i].pop("real", None)
        note(log_path, f"{i} {state}")

    pending, stuck = list(pending), []
    while True:                                     # first set aside those blocked by a file that stays
        held = {same(pairs[i][pairs[i]["at"]]) for i in pending}
        blocked = [i for i in pending if not free(current(i), target(i)) and same(pairs[i][goal]) not in held]
        if not blocked:
            break
        stuck += blocked
        pending = [i for i in pending if i not in blocked]
    while pending:
        moved = False
        for i in list(pending):
            if free(current(i), target(i)):
                move(i, goal)
                pending.remove(i)
                moved = True
        if moved:
            continue
        wanted = {same(pairs[i][goal]) for i in pending}
        parked = next((i for i in pending if pairs[i]["at"] != "tmp" and same(pairs[i][pairs[i]["at"]]) in wanted
                       and not os.path.lexists(root / pairs[i]["tmp"])), None)
        if parked is None:
            break
        move(parked, "tmp")                         # a swap or a cycle: step aside to open it
    return stuck + pending


def to_disk(f) -> None:
    f.flush()
    os.fsync(f.fileno())


def write_log(log_path: Path, log: dict) -> None:
    data = {**log, "moves": [{k: v for k, v in m.items() if k not in ("at", "noted", "unmoved", "real")} for m in log["moves"]]}
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
        to_disk(f)


def undo_command(log_path: Path) -> str:
    return f'undo: python "{clean(Path(__file__).resolve().as_posix())}" undo "{clean(log_path.as_posix())}"'


def apply(plan: dict, log_path: Path) -> int:
    root = Path(plan["root"])
    reason = refuse(root)
    if reason:
        raise Refused(reason)
    found = problems(plan)
    if found:
        for line in found:
            print(f"problem: {clean(line)}")
        return 1
    pairs, created = [], {}
    for m in plan["moves"]:
        folder = split_rel(m["from"])[0]
        pairs.append({"from": m["from"], "to": m["to"], "tmp": join(folder, f".tidy-{secrets.token_hex(4)}.tmp"),
                      "size": m["size"], "mtime_ns": m["mtime_ns"]})
        parts = m["to"].split("/")[:-1]
        for i in range(len(parts)):
            rel = "/".join(parts[:i + 1])
            if not (root / rel).is_dir():
                created[rel] = None
    log = {"version": 1, "root": str(root), "applied": datetime.now().isoformat(), "moves": pairs,
           "created": sorted(created, key=lambda f: f.count("/")), "undone": None}
    log_path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    write_log(log_path, log)
    for pair in pairs:
        pair["at"] = "from"
    note(log_path, "start")                          # from here on, a pair without a note has not moved
    made = 0
    try:
        for folder in list(log["created"]):
            if not (root / folder).is_dir():            # "Natal" and "natal" are one folder on some disks
                (root / folder).mkdir()
                made += 1
        left = rename_all(root, log, log_path, list(range(len(pairs))), "to")
        if left:
            raise OSError(f"destination exists: {pairs[left[0]]['to']}")
    except OSError as e:
        done = sum(1 for p in pairs if p["at"] == "to")
        print(f"error: stopped after {done} of {len(pairs)}: {clean(e)}", file=sys.stderr)
        print(undo_command(log_path), file=sys.stderr)
        return 1
    print(f"done: {len(pairs)} files, {made} folders created")
    print(f"log: {clean(log_path.as_posix())}")
    print(undo_command(log_path))
    return 0


def read_json(path: Path) -> dict:
    try:
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        raise Refused(f"cannot read {path}: {e}")
    if not isinstance(data, dict):
        raise Refused(f"cannot read {path}: not a JSON object")
    return data


def read_plan(path: Path, keys: dict) -> dict:
    """A plan or a log, with the fields the script relies on checked."""
    data = read_json(path)
    moves = data.get("moves")
    if data.get("version") != 1 or not isinstance(data.get("root"), str) or not os.path.isabs(data["root"]) \
            or not isinstance(moves, list) \
            or not all(isinstance(m, dict) and all(isinstance(m.get(k), t) for k, t in keys.items()) for m in moves):
        raise Refused(f"cannot read {path}: not a file written by this script")
    return data


def read_log(log_path: Path) -> dict:
    log = read_plan(log_path, {"from": str, "to": str, "tmp": str, "size": int, "mtime_ns": int})
    if not isinstance(log.get("created"), list) or not all(isinstance(f, str) for f in log["created"]):
        raise Refused(f"cannot read {log_path}: not a file written by this script")
    log.update(outcome(log_path))
    for pair in log["moves"]:
        pair["at"] = "from"
    if steps_path(log_path).is_file():
        started = False
        with open(steps_path(log_path), encoding="utf-8") as f:
            for line in f:
                started = started or line == "start\n"
                m = re.fullmatch(r"(\d+) (from|tmp|to)\n", line)
                if m and int(m[1]) < len(log["moves"]):
                    log["moves"][int(m[1])].update(at=m[2], noted=True)
        for pair in log["moves"]:
            pair["unmoved"] = started and not pair.get("noted")
    return log


def lookup(root: Path, rel: str, names: dict) -> Optional[Tuple[tuple, os.stat_result, bool, str]]:
    """(identity, stat, spelled exactly so, the path as the disk spells it) of the file called `rel`, or None.
    A name in another case is another name; one in another Unicode form is the same. A folder may
    differ in case too, on a disk that takes both spellings for one folder."""
    folder, real, exact = root, [], True
    parts = rel.split("/")
    for i, part in enumerate(parts):
        if folder not in names:
            try:
                names[folder] = set(os.listdir(folder))
            except OSError:
                names[folder] = set()
        if part not in names[folder]:
            exact = False
            form = unicodedata.normalize("NFC", part)
            matches = [n for n in names[folder] if unicodedata.normalize("NFC", n) == form]
            if not matches and i < len(parts) - 1:
                matches = [n for n in names[folder] if same(n) == same(part) and same_dir(folder / part, folder / n)]
            if len(matches) != 1:
                return None
            part = matches[0]
        real.append(part)
        folder = folder / part
    if not safe(root, "/".join(real)):                       # the disk's spelling may be a link
        return None
    try:
        st = os.lstat(folder)
    except OSError:
        return None
    if not stat.S_ISREG(st.st_mode):
        return None
    # The entry, not only the inode: two hard links are two files here.
    return (st.st_dev, st.st_ino, "/".join(real)), st, exact, "/".join(real)


def locate(root: Path, pairs: List[dict]) -> Tuple[List[str], List[str], List[str]]:
    """Set where the file of each pair is now, knowing it by its size and date.
    Returns what couldn't be found as (changed, missing, ambiguous), and leaves those pairs out of "at"."""
    names, seen, could, spelled = {}, [], [], {}
    for pair in pairs:
        here, mine = {}, {}
        for state in ("tmp", "to", "from"):
            found = lookup(root, pair[state], names)
            if not found:
                continue
            key, st, exact, spelled[key] = found
            here[state] = key
            if (st.st_size, st.st_mtime_ns) == (pair["size"], pair["mtime_ns"]) and (key not in mine or exact):
                mine[key] = state
        seen.append(here)
        could.append(mine)

    settled, claimed = {}, set()
    noted = {i: key for i, pair in enumerate(pairs) if pair.get("noted")
             for key, state in could[i].items() if state == pair["at"]}
    times = Counter(noted.values())
    for i, key in noted.items():
        if times[key] == 1:
            settled[i] = key
            claimed.add(key)
    for i, pair in enumerate(pairs):
        if pair.get("unmoved") and i not in settled:
            for key, state in could[i].items():
                if state == "from" and key not in claimed:
                    settled[i] = key
                    claimed.add(key)
                    break
    while True:                          # a file that only one pair can be settles that pair
        only = defaultdict(list)
        for i, mine in enumerate(could):
            left = [key for key in mine if key not in claimed]
            if i not in settled and len(left) == 1:
                only[left[0]].append(i)
        new = {who[0]: key for key, who in only.items() if len(who) == 1}
        if not new:
            break
        settled.update(new)
        claimed.update(new.values())

    changed, missing, unsure = [], [], []
    for i, pair in enumerate(pairs):
        if i in settled:
            pair["at"] = could[i][settled[i]]
            pair["real"] = spelled[settled[i]]
        elif any(key not in claimed for key in could[i]):
            unsure.append(pair["from"])
        else:
            other = next((s for s in (pair["at"], "tmp", "to", "from") if s in seen[i] and seen[i][s] not in claimed), None)
            if other:
                changed.append(pair[other])
            else:
                missing.append(pair["from"])
        pair["found"] = i in settled
    return changed, missing, unsure


def same_root(a, b: Path) -> bool:
    return same_dir(Path(str(a)), b)


def later_log(log_path: Path, log: dict, states: List[Path]) -> Optional[Path]:
    """A log written after this one, not undone, that moved the same files."""
    def names(moves) -> set:
        return {same(str(m.get(k))) for m in moves if isinstance(m, dict) for k in ("from", "to")}

    mine = names(log["moves"])
    for state in states:
        for path, other in logs(state):
            if (not path.samefile(log_path) and not other.get("undone") and not other.get("tried")
                    and str(other.get("applied", "")) > str(log.get("applied", ""))
                    and same_root(other.get("root"), Path(log["root"]))
                    and isinstance(other.get("moves"), list) and mine & names(other["moves"])):
                return path
    return None


def undo(log_path: Path, state: Optional[Path] = None) -> int:
    log = read_log(log_path)
    root = Path(log["root"])
    reason = refuse(root)
    if reason:
        raise Refused(reason)
    if log.get("undone"):
        raise Refused("nothing to undo")
    pairs = log["moves"]
    for rel in [p[k] for p in pairs for k in ("from", "to", "tmp")] + log["created"]:
        if not safe(root, rel):
            raise Refused(f"outside: {rel}")
    for pair in pairs:
        folder, name = split_rel(pair["tmp"])
        if not TMP_NAME.fullmatch(name) or folder != split_rel(pair["from"])[0]:
            raise Refused(f"not a temporary name: {pair['tmp']}")
    later = later_log(log_path, log, [log_path.resolve().parent] + ([state] if state else []))
    if later:
        raise Refused(f"undo the later log first: {later.as_posix()}")
    changed, missing, unsure = locate(root, pairs)
    pending, blocked = [], []
    for i, pair in enumerate(pairs):
        if not pair.pop("found") or pair["at"] == "from":
            continue
        try:
            (root / pair["from"]).parent.mkdir(parents=True, exist_ok=True)
            pending.append(i)
        except OSError:
            blocked.append(i)
    try:
        occupied = rename_all(root, log, log_path, pending, "from")
    except OSError as e:
        print(f"error: undo stopped: {clean(e)}", file=sys.stderr)
        return 1
    for folder in sorted(log["created"], key=lambda f: f.count("/"), reverse=True):
        try:
            (root / folder).rmdir()                 # only succeeds on an empty folder
        except OSError:
            pass
    print(f"restored: {len(pending) - len(occupied)} files")
    for i in blocked + occupied:
        print(f"occupied: {clean(pairs[i]['from'])} (the file stays at {clean(pairs[i][pairs[i]['at']])})")
    for rel in changed:
        print(f"changed: {clean(rel)}")
    for rel in missing:
        print(f"missing: {clean(rel)}")
    for rel in unsure:
        print(f"ambiguous: {clean(rel)} (cannot tell which file is which: left as it is)")
    left = blocked or occupied or changed or missing or unsure
    # "tried" ran to its end and could not finish: it no longer holds back the other logs.
    # On a line of its own even when a power cut left the last one unfinished.
    note(log_path, f"\n{'tried' if left else 'undone'} {datetime.now().isoformat()}")
    return 1 if left else 0


# --- the commands -------------------------------------------------------------------------------

def logs(state: Path) -> List[Tuple[Path, dict]]:
    """The logs in `state`, the most recent first."""
    found = []
    for path in state.glob("*.log.json"):
        try:
            found.append((path, {**read_json(path), **outcome(path)}))
        except Refused:
            continue
    return sorted(found, key=lambda x: str(x[1].get("applied", "")), reverse=True)


def new_file(state: Path, root: Path, suffix: str) -> Path:
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Only word characters, so that the path can be pasted in any shell.
    name = re.sub(r"[^\w .\-]", "_", unicodedata.normalize("NFC", root.name))[:60]
    base = datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + (name or "folder")
    path, n = state / (base + suffix), 1
    while path.exists():
        n += 1
        path = state / f"{base}-{n}{suffix}"
    return path


def print_lines(lines: List[str], limit: int, rest: str) -> None:
    for line in lines[:limit or None]:
        print(line)
    if limit and len(lines) > limit:
        print(f"... {len(lines) - limit} more {rest}")


def folder_or_refuse(path: str) -> Path:
    reason = refuse(Path(path))
    if reason:
        raise Refused(reason)
    return resolved(path)


def scan(args) -> int:
    root = folder_or_refuse(args.folder)
    files, skipped = files_in(root, args.recursive)
    lines, groups, offline = [], set(), 0
    for path in files:
        rel = path.relative_to(root).as_posix()
        groups.add(group_key(rel))
        try:
            st = os.stat(path)
            when, origin = taken(path)
        except OSError:
            continue
        offline += online_only(st)
        lines.append(f"{clean(rel)}\t{st.st_size}\t{when:%Y-%m-%d %H:%M}\t{origin}")
    print(f"folder: {clean(root)}")
    print_lines(lines, args.limit, "files not listed (--limit 0 lists all)")
    for s in series(files):
        folder = Path(s["folder"]).relative_to(root).as_posix()
        pattern = s["pattern"] if folder == "." else f"{folder}/{s['pattern']}"
        missing = ",".join(map(str, s["missing"])) or "-"
        print(f"series: {clean(pattern)} count={s['count']} highest={s['highest']} digits={s['digits']} missing={missing}")
    if args.duplicates:
        for group in duplicates(files):
            print("same: " + " = ".join(clean(p.relative_to(root).as_posix()) for p in group))
    if skipped:
        reasons = ", ".join(f"{reason} {n}" for reason, n in sorted(Counter(r for _, r in skipped).items()))
        print(f"skipped: {len(skipped)} ({reasons})")
    if offline:
        print(f"online only: {offline} not read")
    print(f"{len(files)} files, {len(groups)} groups")
    return 0


def plan_command(args) -> int:
    rules = read_json(Path(args.rules))
    check_rules(rules)
    root = folder_or_refuse(rules["root"])
    plan = build(rules, root)
    found = problems(plan)
    lines = [f"{clean(m['from'])}  →  {clean(m['to'])}" for m in plan["moves"]]
    warnings = [f"warning: {clean(w)}" for w in plan["warnings"]]
    path = None
    if not found:
        path = new_file(args.state, root, ".plan.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(plan, f, indent=1)
        with open(path.with_name(path.name[:-len(".plan.json")] + ".txt"), "w", encoding="utf-8",
                  errors="backslashreplace") as f:
            f.write("\n".join(lines + warnings) + "\n")
    print_lines(lines, args.limit, "changes not shown" + (" (see the .txt beside the plan)" if path else ""))
    for line in warnings:
        print(line)
    for line in found:
        print(f"problem: {clean(line)}")
    if plan["dates"]:
        print("dates: " + ", ".join(f"{origin} {n}" for origin, n in plan["dates"].items()))
    print(f"{len(lines)} changes")
    if found:
        return 1
    print(f"plan: {clean(path)}")
    return 0


def apply_command(args) -> int:
    plan = read_plan(Path(args.plan), {"from": str, "to": str, "size": int, "mtime_ns": int})
    root = folder_or_refuse(plan["root"])
    if not plan["moves"]:
        print("done: 0 files, 0 folders created")
        return 0
    return apply(plan, new_file(args.state, root, ".log.json").resolve())


def undo_last(args) -> int:
    if args.log:
        return undo(Path(args.log), args.state)
    for path, log in logs(args.state):
        if not log.get("undone") and not log.get("tried"):
            return undo(path, args.state)
    raise Refused("nothing to undo")


def history(args) -> int:
    for path, log in logs(args.state)[:10]:
        print(f"{clean(log.get('applied'))}\t{clean(log.get('root'))}\t{len(log.get('moves', []))} files\t"
              f"{clean(log.get('undone') or ('partly' if log.get('tried') else '-'))}\t{clean(path)}")
    return 0


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        raise Refused(message)


def limit_value(text: str) -> int:
    value = int(text)
    if value < 0:
        raise ValueError(text)
    return value


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = Parser(prog="tidy_files.py", description="Rename, number and move the files of one folder, and undo it.")
    commands = parser.add_subparsers(dest="command", required=True, parser_class=Parser)

    def command(name, run, state=True):
        sub = commands.add_parser(name)
        sub.set_defaults(run=run)
        if state:
            sub.add_argument("--state", type=Path, default=Path.home() / ".syntraq" / "organize-files")
        return sub

    sub = command("scan", scan, state=False)
    sub.add_argument("folder")
    sub.add_argument("--recursive", action="store_true")
    sub.add_argument("--duplicates", action="store_true")
    sub.add_argument("--limit", type=limit_value, default=200)
    sub = command("plan", plan_command)
    sub.add_argument("rules")
    sub.add_argument("--limit", type=limit_value, default=60)
    command("apply", apply_command).add_argument("plan")
    command("undo", undo_last).add_argument("log", nargs="?")
    command("history", history)
    try:
        args = parser.parse_args(sys.argv[1:] if argv is None else argv)
        return args.run(args)
    except (Refused, OSError) as e:
        print(f"error: {clean(e)}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
