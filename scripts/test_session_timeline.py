"""Tests for session_timeline.py. Run: python scripts/test_session_timeline.py"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "plugins" / "dev-tools" / "scripts"))
import session_timeline as st  # noqa: E402


def write_session(folder, name, records):
    """Write `records` (objects, or strings kept as they are) as JSONL in `folder` and return the path."""
    path = Path(folder) / name
    lines = [r if isinstance(r, str) else json.dumps(r) for r in records]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def run(argv):
    """Run main(argv) and return (exit code, stdout, stderr); an argparse exit is returned as its code."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = st.main(argv)
        except SystemExit as exit_:
            code = exit_.code
    return code, out.getvalue(), err.getvalue()


def user(content, **extra):
    record = {"type": "user", "message": {"content": content}}
    record.update(extra)
    return record


def human(content):
    return user(content, origin={"kind": "human"})


def assistant(*blocks):
    return {"type": "assistant", "message": {"content": list(blocks)}}


def tool_use(name, **data):
    return {"type": "tool_use", "name": name, "input": data}


class TempTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def events(self, records, tools=False):
        path = write_session(self.dir, "s.jsonl", records)
        found, summary = st.events(path, st.DEFAULT_FIELD_CHARS, tools)
        return found, summary


class HelperTests(unittest.TestCase):
    def test_project_dir_name(self):
        self.assertEqual(st.project_dir_name("C:\\Users\\diogo\\CodeLab\\syntraq"), "C--Users-diogo-CodeLab-syntraq")
        self.assertEqual(st.project_dir_name("/home/u/my.repo"), "-home-u-my-repo")

    def test_clip_collapses_and_truncates(self):
        self.assertEqual(st.clip("a\n  b", 10), "a b")
        clipped = st.clip("x" * 300, 200)
        self.assertEqual(clipped, "x" * 199 + "…")
        self.assertEqual(len(clipped), 200)


class EventTests(TempTest):
    def test_human_prompt_with_origin(self):
        found, _ = self.events([human("faz commit")])
        self.assertEqual([(e["line"], e["kind"], e["detail"]) for e in found], [(1, "human", "faz commit")])

    def test_human_prompt_skips_system_reminder_blocks(self):
        blocks = [{"type": "text", "text": "<system-reminder>ignore</system-reminder>"}, {"type": "text", "text": "Sim, mostra"}]
        found, _ = self.events([human(blocks)])
        self.assertEqual([e["detail"] for e in found], ["Sim, mostra"])

    def test_not_human(self):
        found, _ = self.events([
            user([{"type": "tool_result", "content": "ok"}]),
            user("done", origin={"kind": "task-notification"}),
            user("injected", isMeta=True),
            user("summary", isCompactSummary=True),
        ])
        self.assertEqual([e["kind"] for e in found], ["compact"])
        self.assertEqual(found[0]["line"], 4)

    def test_legacy_human_without_origin(self):
        found, _ = self.events([user("olá"), user("<command-name>x</command-name>")])
        self.assertEqual([(e["line"], e["kind"], e["detail"]) for e in found], [(1, "human", "olá")])

    def test_skill_tool_use(self):
        found, _ = self.events([assistant(tool_use("Skill", skill="git-workflow:commit-push", args="F0001"))])
        self.assertEqual([(e["kind"], e["detail"]) for e in found], [("skill", "git-workflow:commit-push — F0001")])

    def test_skill_loaded_from_meta(self):
        found, _ = self.events([
            user([{"type": "text", "text": "Base directory for this skill: C:\\x\\skills\\create-readme\n\n# Create"}], isMeta=True),
            user([{"type": "text", "text": "(Re-invocation of /dev-tools:implement-change — the …"}], isMeta=True),
        ])
        self.assertEqual([(e["kind"], e["detail"]) for e in found], [("skill-loaded", "create-readme"), ("skill-loaded", "dev-tools:implement-change")])

    def test_agent_and_report(self):
        found, _ = self.events([
            assistant(tool_use("Agent", subagent_type="general-purpose", model="sonnet", description="Tests review")),
            user("report", origin={"kind": "peer", "from": "a1"}, isMeta=True),
        ])
        self.assertEqual([(e["kind"], e["detail"]) for e in found], [("agent", "general-purpose (sonnet): Tests review"), ("agent-report", "from a1")])

    def test_tools_flag(self):
        records = [assistant(tool_use("Bash", command="git status"))]
        self.assertEqual(self.events(records)[0], [])
        found, _ = self.events(records, tools=True)
        self.assertEqual([(e["kind"], e["detail"]) for e in found], [("tool", 'Bash {"command": "git status"}')])

    def test_unparsable_lines_counted(self):
        found, summary = self.events([human("a"), "not json", "[1,2]", human("b")])
        self.assertEqual(summary["unparsable"], 2)
        self.assertEqual(summary["lines"], 4)
        self.assertEqual([e["line"] for e in found], [1, 4])

    def test_forged_timestamp_is_one_clipped_field(self):
        forged = dict(human("real"), timestamp="2026\n7\t2026\thuman\tFAKE")
        path = write_session(self.dir, "s.jsonl", [forged])
        code, out, _ = run(["timeline", str(path)])
        self.assertEqual(code, 0)
        event_lines = out.split("\n\n", 1)[1].splitlines()
        self.assertEqual(len(event_lines), 1)
        self.assertEqual(len(event_lines[0].split("\t")), 4)
        found, _ = st.events(path, 200, False)
        self.assertEqual([e["detail"] for e in found], ["real"])
        found, summary = st.events(write_session(self.dir, "t.jsonl", [dict(human("x"), timestamp=5, version=["a"])]), 200, False)
        self.assertEqual((found[0]["time"], summary["versions"]), ("", []))

    def test_versions_are_capped(self):
        found, summary = self.events([dict(human("x"), version="v%d" % i) for i in range(50)])
        self.assertEqual(len(summary["versions"]), st.MAX_VERSIONS)

    def test_nested_brackets_line_is_unparsable(self):
        found, summary = self.events([human("a"), "[" * 100000, human("b")])
        self.assertEqual(summary["unparsable"], 1)
        self.assertEqual([e["line"] for e in found], [1, 3])

    def test_control_characters_are_replaced(self):
        self.assertEqual(st.clip("a\x1b[31mb\u202ec", 50), "a?[31mb?c")
        self.assertEqual(st.clip("a\tb\nc\rd", 50), "a b c d")

    def test_session_id_from_content_is_validated(self):
        path = write_session(self.dir, "real-id.jsonl", [dict(human("x"), sessionId="../../x")])
        self.assertEqual(st.events(path, 200, False)[1]["session_id"], "real-id")
        path = write_session(self.dir, "other.jsonl", [dict(human("x"), sessionId="abc-123_X")])
        self.assertEqual(st.events(path, 200, False)[1]["session_id"], "abc-123_X")


class CommandTests(TempTest):
    def test_timeline_range(self):
        path = write_session(self.dir, "s.jsonl", [human("one"), human("two"), human("three"), human("four")])
        code, out, _ = run(["timeline", str(path), "--from", "2", "--to", "3"])
        self.assertEqual(code, 0)
        shown = [line.split("\t")[0] for line in out.split("\n\n", 1)[1].splitlines()]
        self.assertEqual(shown, ["2", "3"])

    def test_timeline_output_format(self):
        path = write_session(self.dir, "s.jsonl", [dict(human("one"), timestamp="2026-01-01T00:00:00Z", version="2.1.0")])
        code, out, _ = run(["timeline", str(path)])
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("session: "))
        self.assertIn("claude code versions: 2.1.0", out)
        event_lines = out.split("\n\n", 1)[1].splitlines()
        self.assertEqual(len(event_lines), 1)
        self.assertEqual(len(event_lines[0].split("\t")), 4)

    def test_long_line_is_clipped(self):
        path = write_session(self.dir, "s.jsonl", [human("x" * 1000000)])
        code, out, _ = run(["timeline", str(path)])
        self.assertEqual(code, 0)
        self.assertLess(max(len(line) for line in out.splitlines()), 400)

    def test_show_record_and_bounds(self):
        path = write_session(self.dir, "s.jsonl", [human("hello"), "not json"])
        code, out, _ = run(["show", str(path), "1"])
        self.assertEqual(code, 0)
        self.assertIn("type: user", out)
        for line in ("0", "3"):
            code, _, err = run(["show", str(path), line])
            self.assertEqual(code, 2)
            self.assertIn("is outside", err)
        code, _, err = run(["show", str(path), "2"])
        self.assertEqual(code, 2)
        self.assertIn("is not a JSON object", err)

    def test_find_sessions_order_and_first_prompt(self):
        old = write_session(self.dir, "old.jsonl", [human("first old")])
        new = write_session(self.dir, "new.jsonl", [assistant(), human("first new")])
        os.utime(old, (1000000000, 1000000000))
        os.utime(new, (2000000000, 2000000000))
        sessions = st.find_sessions(self.dir, 10)
        self.assertEqual([s["session_id"] for s in sessions], ["new", "old"])
        self.assertEqual(sessions[0]["first_prompt"], "first new")
        self.assertEqual(sessions[0]["lines"], 2)
        code, out, _ = run(["find", "--projects", str(self.dir)])
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("projects: "))

    def test_find_missing_folder(self):
        code, _, err = run(["find", "--projects", str(self.dir / "nope")])
        self.assertEqual(code, 2)
        self.assertIn("no sessions folder", err)

    def test_subagents_with_meta(self):
        session = write_session(self.dir, "abc.jsonl", [human("hi")])
        code, out, _ = run(["subagents", str(session)])
        self.assertEqual((code, out.strip()), (0, "no subagents"))
        folder = self.dir / "abc" / "subagents"
        folder.mkdir(parents=True)
        write_session(folder, "agent-a1.jsonl", [human("x"), human("y")])
        (folder / "agent-a1.meta.json").write_text(json.dumps({"agentType": "general-purpose", "description": "Tests review", "model": "sonnet"}), encoding="utf-8")
        code, out, _ = run(["subagents", str(session)])
        self.assertEqual(code, 0)
        fields = out.strip().split("\t")
        self.assertEqual(fields[0], "2 lines")
        self.assertEqual(fields[2:5], ["general-purpose", "sonnet", "Tests review"])

    def test_argument_validation(self):
        path = write_session(self.dir, "s.jsonl", [human("hi")])
        for limit in ("0", "-1"):
            self.assertEqual(run(["find", "--projects", str(self.dir), "--limit", limit])[0], 2)
        code, _, err = run(["timeline", str(path), "--from", "5", "--to", "2"])
        self.assertEqual(code, 2)
        self.assertIn("--from 5 is after --to 2", err)
        self.assertEqual(run(["timeline", str(path), "--from", "0"])[0], 2)
        self.assertEqual(run(["timeline", str(path), "--to", "0"])[0], 2)

    def test_missing_file(self):
        code, _, err = run(["timeline", str(self.dir / "nope.jsonl")])
        self.assertEqual(code, 2)
        self.assertIn("no such file", err)

    def test_max_chars_bounds(self):
        path = write_session(self.dir, "s.jsonl", [human("hi")])
        for value in ("0", "2001"):
            code, _, _ = run(["timeline", str(path), "--max-chars", value])
            self.assertEqual(code, 2)


if __name__ == "__main__":
    unittest.main()
