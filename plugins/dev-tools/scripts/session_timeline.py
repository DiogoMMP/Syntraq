#!/usr/bin/env python3
"""Read a Claude Code session file (JSONL) without flooding the context. Read-only; standard library only.

Usage: python session_timeline.py find [--cwd PATH] [--projects DIR] [--limit N]
       python session_timeline.py timeline PATH [--from N] [--to N] [--tools] [--max-chars N]
       python session_timeline.py show PATH LINE [--max-chars N]
       python session_timeline.py subagents PATH

Every field is clipped, so a record is never printed whole. Lines are numbered from 1, as `grep -n` counts them.
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Tuple

DEFAULT_FIELD_CHARS = 200
DEFAULT_SHOW_CHARS = 500
MAX_CHARS = 2000
REMINDER_PREFIX = "<system-reminder>"
SKILL_BASE_PREFIX = "Base directory for this skill:"
REINVOCATION_PREFIX = "(Re-invocation of /"
MAX_VERSIONS = 20
SESSION_ID = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
# Control characters and invisible or bidirectional formatting characters, replaced with "?" so a field cannot hide or forge text.
UNSAFE_CHARS = re.compile("[\x00-\x08\x0b-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\u2066-\u2069]")


def config_dir() -> Path:
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(env) if env else Path.home() / ".claude"


def project_dir_name(cwd: str) -> str:
    return re.sub(r"[^A-Za-z0-9]", "-", cwd)


def clip(text: str, limit: int) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    text = UNSAFE_CHARS.sub("?", text)
    if len(text) > limit:
        return text[: limit - 1] + "…"
    return text


def iter_records(path: Path) -> Iterator[Tuple[int, Optional[dict]]]:
    """Yield (line number, record) for each line; the record is None when the line is not a JSON object."""
    with open(path, "r", encoding="utf-8", errors="replace") as handle:
        for n, line in enumerate(handle, 1):
            try:
                obj = json.loads(line)
            except (ValueError, RecursionError):
                yield n, None
                continue
            yield n, obj if isinstance(obj, dict) else None


def content_blocks(record: dict) -> List[dict]:
    message = record.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if isinstance(content, str):
        return [{"type": "text", "text": content}]
    if isinstance(content, list):
        return [block for block in content if isinstance(block, dict)]
    return []


def human_text(record: dict) -> Optional[str]:
    """The text of a prompt the user wrote, or None when the record is not one."""
    if record.get("type") != "user":
        return None
    origin = record.get("origin")
    if isinstance(origin, dict):
        if origin.get("kind") != "human":
            return None
    else:
        message = record.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        if not isinstance(content, str) or record.get("isMeta") or record.get("isCompactSummary") or content.startswith("<"):
            return None
    texts = [
        block.get("text", "")
        for block in content_blocks(record)
        if block.get("type") == "text" and isinstance(block.get("text"), str) and not block["text"].startswith(REMINDER_PREFIX)
    ]
    text = " ".join(texts)
    return text if text.strip() else None


def skill_from_meta(text: str) -> Optional[str]:
    if text.startswith(SKILL_BASE_PREFIX):
        first_line = text[len(SKILL_BASE_PREFIX):].split("\n", 1)[0].strip()
        parts = [part for part in re.split(r"[\\/]", first_line) if part]
        return parts[-1] if parts else None
    if text.startswith(REINVOCATION_PREFIX):
        return text[len(REINVOCATION_PREFIX):].split(" ", 1)[0]
    return None


def events(path: Path, field_chars: int, tools: bool) -> Tuple[List[dict], dict]:
    found: List[dict] = []
    versions = set()
    summary = {
        "lines": 0,
        "bytes": path.stat().st_size,
        "unparsable": 0,
        "versions": [],
        "cwd": "",
        "session_id": "",
        "first_time": "",
        "last_time": "",
        "counts": {},
    }

    for n, record in iter_records(path):
        summary["lines"] = n
        if record is None:
            summary["unparsable"] += 1
            continue
        time = clip(record["timestamp"], field_chars) if isinstance(record.get("timestamp"), str) else ""
        version = record.get("version")
        if isinstance(version, str) and (version in versions or len(versions) < MAX_VERSIONS):
            versions.add(clip(version, field_chars))
        if not summary["cwd"] and isinstance(record.get("cwd"), str):
            summary["cwd"] = record["cwd"]
        if not summary["session_id"] and isinstance(record.get("sessionId"), str) and SESSION_ID.fullmatch(record["sessionId"]):
            summary["session_id"] = record["sessionId"]
        if time:
            summary["first_time"] = summary["first_time"] or time
            summary["last_time"] = time

        def add(kind: str, detail: str) -> None:
            found.append({"line": n, "time": time, "kind": kind, "detail": clip(detail, field_chars)})

        kind = record.get("type")
        if kind == "user":
            text = human_text(record)
            if text is not None:
                add("human", text)
            if record.get("isCompactSummary"):
                add("compact", "compaction summary")
            blocks = content_blocks(record)
            if record.get("isMeta") and blocks and blocks[0].get("type") == "text" and isinstance(blocks[0].get("text"), str):
                name = skill_from_meta(blocks[0]["text"])
                if name is not None:
                    add("skill-loaded", name)
            origin = record.get("origin")
            if isinstance(origin, dict) and origin.get("kind") == "peer":
                add("agent-report", "from " + str(origin.get("from", "?")))
        elif kind == "assistant":
            for block in content_blocks(record):
                if block.get("type") != "tool_use":
                    continue
                name = block.get("name")
                data = block.get("input") if isinstance(block.get("input"), dict) else {}
                if name == "Skill":
                    detail = str(data.get("skill", "?"))
                    if data.get("args"):
                        detail += " — " + str(data["args"])
                    add("skill", detail)
                elif name in ("Agent", "Task"):
                    model = " (%s)" % data["model"] if data.get("model") else ""
                    add("agent", "%s%s: %s" % (data.get("subagent_type", "?"), model, data.get("description", "?")))
                elif tools:
                    add("tool", "%s %s" % (name, json.dumps(data, ensure_ascii=False)))

    summary["versions"] = sorted(versions)
    summary["session_id"] = summary["session_id"] or path.stem
    counts: Dict[str, int] = {}
    for event in found:
        counts[event["kind"]] = counts.get(event["kind"], 0) + 1
    summary["counts"] = counts
    return found, summary


def count_lines(path: Path) -> int:
    total = 0
    for total, _ in iter_records(path):
        pass
    return total


def find_sessions(projects: Path, limit: int) -> List[dict]:
    files = sorted((p for p in projects.glob("*.jsonl") if p.is_file()), key=lambda p: p.stat().st_mtime, reverse=True)
    sessions = []
    for path in files[:limit]:
        first_prompt = ""
        total = 0
        for total, record in iter_records(path):
            if not first_prompt and record is not None:
                text = human_text(record)
                if text is not None:
                    first_prompt = clip(text, 120)
        stat = path.stat()
        sessions.append({
            "path": clip(str(path.resolve()), MAX_CHARS),
            "session_id": clip(path.stem, MAX_CHARS),
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(timespec="seconds"),
            "lines": total,
            "bytes": stat.st_size,
            "first_prompt": first_prompt,
        })
    return sessions


def tool_result_text(block: dict) -> str:
    content = block.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(str(item.get("text", "")) for item in content if isinstance(item, dict) and item.get("type") == "text")
    return ""


def record_view(record: dict, limit: int) -> List[str]:
    lines = ["type: %s" % clip(str(record.get("type", "")), limit), "time: %s" % clip(str(record.get("timestamp", "")), limit)]
    origin = record.get("origin")
    if isinstance(origin, dict) and origin.get("kind"):
        lines.append("origin: %s" % clip(str(origin["kind"]), limit))
    if record.get("isMeta"):
        lines.append("isMeta: true")
    for block in content_blocks(record):
        kind = block.get("type")
        if kind == "text":
            lines.append("text: " + clip(str(block.get("text", "")), limit))
        elif kind == "tool_use":
            data = json.dumps(block.get("input", {}), ensure_ascii=False)
            lines.append("tool_use %s: %s" % (clip(str(block.get("name", "?")), limit), clip(data, limit)))
        elif kind == "tool_result":
            lines.append("tool_result: " + clip(tool_result_text(block), limit))
        else:
            lines.append(clip(str(kind), limit))
    return lines


def list_subagents(session: Path) -> List[dict]:
    folder = session.parent / session.stem / "subagents"
    result = []
    for path in sorted(folder.glob("agent-*.jsonl")):
        meta: dict = {}
        try:
            loaded = json.loads(path.with_suffix(".meta.json").read_text(encoding="utf-8", errors="replace"))
            if isinstance(loaded, dict):
                meta = loaded
        except (OSError, ValueError):
            pass
        result.append({
            "path": clip(str(path.resolve()), MAX_CHARS),
            "lines": count_lines(path),
            "bytes": path.stat().st_size,
            "agent_type": str(meta.get("agentType", "")),
            "description": str(meta.get("description", "")),
            "model": str(meta.get("model", "")),
        })
    return result


def max_chars(value: str) -> int:
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("%r is not a number" % value)
    if not 1 <= number <= MAX_CHARS:
        raise argparse.ArgumentTypeError("must be between 1 and %d" % MAX_CHARS)
    return number


def positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("%r is not a number" % value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def print_timeline(path: Path, args: argparse.Namespace) -> int:
    if args.to is not None and args.start > args.to:
        print("--from %d is after --to %d" % (args.start, args.to), file=sys.stderr)
        return 2
    limit = args.max_chars or DEFAULT_FIELD_CHARS
    found, summary = events(path, limit, args.tools)
    counts = ", ".join("%s=%d" % (kind, summary["counts"][kind]) for kind in sorted(summary["counts"]))
    print("session: %s" % clip(summary["session_id"], limit))
    print("path: %s" % clip(str(path.resolve()), MAX_CHARS))
    print("lines: %d" % summary["lines"])
    print("bytes: %d" % summary["bytes"])
    print("unparsable: %d" % summary["unparsable"])
    print("claude code versions: %s" % ", ".join(summary["versions"]))
    print("cwd: %s" % clip(summary["cwd"], limit))
    print("first: %s" % summary["first_time"])
    print("last: %s" % summary["last_time"])
    print("counts: %s" % counts)
    print()
    upper = args.to if args.to is not None else summary["lines"]
    for event in found:
        if args.start <= event["line"] <= upper:
            print("%d\t%s\t%s\t%s" % (event["line"], event["time"], event["kind"], event["detail"]))
    return 0


def print_show(path: Path, args: argparse.Namespace) -> int:
    limit = args.max_chars or DEFAULT_SHOW_CHARS
    total = 0
    for n, record in iter_records(path):
        total = n
        if n == args.line:
            if record is None:
                print("line %d is not a JSON object" % n, file=sys.stderr)
                return 2
            print("\n".join(record_view(record, limit)))
            return 0
    print("line %d is outside 1..%d" % (args.line, total), file=sys.stderr)
    return 2


def print_subagents(path: Path) -> int:
    found = list_subagents(path)
    if not found:
        print("no subagents")
        return 0
    for agent in found:
        print("%d lines\t%d bytes\t%s\t%s\t%s\t%s" % (
            agent["lines"], agent["bytes"], clip(agent["agent_type"], DEFAULT_FIELD_CHARS), clip(agent["model"], DEFAULT_FIELD_CHARS),
            clip(agent["description"], DEFAULT_FIELD_CHARS), agent["path"]))
    return 0


def print_find(args: argparse.Namespace) -> int:
    if args.projects:
        projects = Path(args.projects)
    else:
        projects = config_dir() / "projects" / project_dir_name(args.cwd or os.getcwd())
    if not projects.is_dir():
        print("no sessions folder: %s" % projects, file=sys.stderr)
        return 2
    print("projects: %s" % clip(str(projects), MAX_CHARS))
    sessions = find_sessions(projects, args.limit)
    if not sessions:
        print("no sessions in %s" % clip(str(projects), MAX_CHARS))
        return 0
    for s in sessions:
        print("%s\t%d lines\t%d bytes\t%s\t%s\t%s" % (s["modified"], s["lines"], s["bytes"], s["session_id"], s["path"], s["first_prompt"]))
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    parser = argparse.ArgumentParser(description="Read a Claude Code session file without flooding the context.")
    sub = parser.add_subparsers(dest="command", required=True)

    find = sub.add_parser("find", help="list the most recent sessions of a project")
    find.add_argument("--cwd", help="the project's working folder (default: the current one)")
    find.add_argument("--projects", help="the folder that holds the sessions (default: derived from --cwd)")
    find.add_argument("--limit", type=positive_int, default=10)

    timeline = sub.add_parser("timeline", help="the prompts, skills, compactions and subagents of a session, by line")
    timeline.add_argument("path")
    timeline.add_argument("--from", dest="start", type=positive_int, default=1, metavar="N")
    timeline.add_argument("--to", type=positive_int, metavar="N")
    timeline.add_argument("--tools", action="store_true", help="also list the other tool calls")
    timeline.add_argument("--max-chars", type=max_chars)

    show = sub.add_parser("show", help="one record, clipped")
    show.add_argument("path")
    show.add_argument("line", type=int)
    show.add_argument("--max-chars", type=max_chars)

    subagents = sub.add_parser("subagents", help="the subagents of a session")
    subagents.add_argument("path")

    args = parser.parse_args(argv)
    if args.command == "find":
        return print_find(args)
    path = Path(args.path)
    if not path.is_file():
        print("no such file: %s" % args.path, file=sys.stderr)
        return 2
    if args.command == "timeline":
        return print_timeline(path, args)
    if args.command == "show":
        return print_show(path, args)
    return print_subagents(path)


if __name__ == "__main__":
    sys.exit(main())
