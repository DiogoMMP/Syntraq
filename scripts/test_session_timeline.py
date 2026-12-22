"""Tests for session_timeline.py. Run: python scripts/test_session_timeline.py"""
import contextlib
import io
import json
import os
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta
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


class PromptsTests(TempTest):
    DAY1 = "2026-01-01T12:00:00Z"
    DAY3 = "2026-01-03T12:00:00Z"

    def session(self, name, *records):
        return write_session(self.dir, name, list(records))

    def said(self, text, time=DAY1):
        return dict(human(text), timestamp=time)

    def prompts(self, *extra):
        """(exit code, prompt lines split in fields, the other lines after `projects:`, the whole output)."""
        code, out, _ = run(["prompts", "--projects", str(self.dir), *extra])
        lines = out.splitlines()[1:]
        return code, [x.split("\t") for x in lines if "\t" in x], [x for x in lines if "\t" not in x], out

    def test_prompts_lists_every_session(self):
        self.session("aaaaaaaa-1.jsonl", self.said("usa pnpm"))
        self.session("bbbbbbbb-2.jsonl", self.said("faz commit"), dict(assistant(), timestamp=self.DAY1))
        code, rows, rest, out = self.prompts()
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("projects: "))
        self.assertEqual([len(r) for r in rows], [4, 4])
        self.assertEqual(sorted(r[1] for r in rows), ["aaaaaaaa", "bbbbbbbb"])
        self.assertEqual(out.splitlines()[-1], "2 prompts in 2 sessions")

    def test_prompts_counts_a_copied_prompt_once(self):
        self.session("a.jsonl", self.said("usa pnpm"))
        self.session("b.jsonl", self.said("usa pnpm"))
        code, rows, rest, _ = self.prompts()
        self.assertEqual((code, len(rows), rest), (0, 1, ["1 prompts in 1 sessions"]))

    def test_prompts_skips_pasted_text_and_commands(self):
        self.session("a.jsonl",
                     self.said('vê isto <pasted_content id="x">usa npm sempre</pasted_content> obrigado'),
                     self.said('<pasted_content id="y">só colado</pasted_content>'),
                     self.said("<command-name>/commit</command-name>"))
        code, rows, _, _ = self.prompts()
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertIn("vê isto", rows[0][3])
        self.assertIn("obrigado", rows[0][3])
        self.assertNotIn("usa npm", rows[0][3])

    def test_prompts_redacts_secrets(self):
        # Built by concatenation so no scanner takes them for real secrets.
        key_body = "MIIB" + "q" * 20
        forms = {
            "sk": ("sk-" + "a" * 20, None),
            "ghp": ("ghp_" + "b" * 36, None),
            "github_pat": ("github_" + "pat_" + "c" * 22, None),
            "aws": ("AKIA" + "D" * 16, None),
            "password": ("password" + "=abc123def", "abc123def"),
            "api_key": ("API_KEY" + ": abc123def", "abc123def"),
            "private key": ("-----BEGIN " + "PRIVATE KEY-----\n" + key_body + "\n-----END " + "PRIVATE KEY-----", key_body),
            "email": ("ana" + "@example.com", None),
        }
        for name, (text, secret) in forms.items():
            with self.subTest(form=name):
                self.session("a.jsonl", self.said("guarda " + text + " aqui"))
                code, rows, _, out = self.prompts()
                self.assertEqual((code, len(rows)), (0, 1))
                self.assertNotIn(secret or text, out)
                self.assertIn("[email]" if name == "email" else "[redacted]", rows[0][3])

    def test_prompts_redacts_before_clipping(self):
        self.session("a.jsonl", self.said("a" * 20 + " " + "sk-" + "Z" * 30))
        code, rows, _, _ = self.prompts("--max-chars", "30")
        self.assertEqual((code, len(rows)), (0, 1))
        self.assertNotIn("sk-", rows[0][3])
        self.assertNotIn("ZZ", rows[0][3])

    def test_match_finds_quotes_across_days(self):
        self.session("a.jsonl", self.said("Não uses npm, usa pnpm!"), self.said("faz commit"))
        self.session("b.jsonl", self.said("já disse: usa sempre o pnpm", self.DAY3))
        code, rows, rest, _ = self.prompts("--match", "não uses npm usa pnpm", "--match", "usa sempre o pnpm")
        self.assertEqual((code, len(rows), rest), (0, 2, ["2 prompts on 2 separate days"]))

    def test_match_reads_the_whole_prompt(self):
        self.session("a.jsonl", self.said("palavra " * 200 + "usa sempre o pnpm"))
        code, rows, rest, _ = self.prompts("--match", "usa sempre o pnpm")
        self.assertEqual((code, len(rows), rest), (0, 1, ["1 prompts on 1 separate days"]))

    def test_match_reports_a_missing_quote(self):
        self.session("a.jsonl", self.said("usa pnpm"))
        code, rows, rest, _ = self.prompts("--match", "isto nunca foi dito")
        self.assertEqual((code, rows, rest), (0, [], ["not found: isto nunca foi dito", "0 prompts on 0 separate days"]))

    def test_match_one_sitting_is_one_day(self):
        def local(*parts):
            return datetime(*parts).astimezone()

        self.session("a.jsonl",
                     self.said("usa sempre o pnpm", local(2026, 1, 1, 23, 55).isoformat()),
                     self.said("usa sempre o pnpm", local(2026, 1, 2, 0, 5).isoformat()))
        code, _, rest, _ = self.prompts("--match", "usa sempre o pnpm")
        self.assertEqual((code, rest), (0, ["2 prompts on 1 separate days"]))
        self.assertEqual(st.separate_days([]), 0)
        self.assertEqual(st.separate_days([local(2026, 1, 1, 20), local(2026, 1, 2, 5)]), 2)
        self.assertEqual(st.separate_days([local(2026, 1, day, 12) for day in (1, 2, 3)]), 3)

    def test_match_refuses_a_short_quote(self):
        code, _, err = run(["prompts", "--projects", str(self.dir), "--match", "usa pnpm"])
        self.assertEqual(code, 2)
        self.assertIn("at least 3 words", err)

    def test_prompts_missing_folder(self):
        code, _, err = run(["prompts", "--projects", str(self.dir / "nope")])
        self.assertEqual(code, 2)
        self.assertIn("no sessions folder", err)

    def test_prompts_without_timestamp(self):
        self.session("a.jsonl", human("usa sempre o pnpm"))
        code, rows, rest, _ = self.prompts("--match", "usa sempre o pnpm")
        self.assertEqual((code, [r[0] for r in rows], rest), (0, ["?"], ["1 prompts on 0 separate days"]))


class ReviewTests(PromptsTests.__bases__[0]):
    """Redaction, quoting, pasted text and limits of `prompts` and `find`."""

    DAY = "2026-01-01T12:00:00Z"
    session = PromptsTests.session
    said = PromptsTests.said
    prompts = PromptsTests.prompts

    def test_find_redacts_the_first_prompt_before_clipping(self):
        self.session("a.jsonl", self.said("a" * 105 + " " + "sk-" + "Z" * 30))
        code, out, _ = run(["find", "--projects", str(self.dir)])
        self.assertEqual(code, 0)
        self.assertNotIn("sk-", out)
        self.assertNotIn("ZZ", out)

    def test_redact_known_forms(self):
        # Every value is built by concatenation so no scanner takes it for a real secret.
        v = "Zq7" + "x" * 12
        key = "pass" + "word"
        forms = {
            "json": ('{"' + key + '": "' + v + '"}', v),
            "single quotes": ("'to" + "ken': '" + v + "'", v),
            "escaped json": ('{\\"' + key + '\\": \\"' + v + '\\"}', v),
            "escaped json with a space": ('{\\"' + key + '\\": \\"abc ' + v + '\\"}', v),
            "token bearer": ("to" + "ken: Bearer " + v, v),
            "quoted with a space": (key + '="abc ' + v + '"', v),
            "comparison": (key + ' == "' + v + '"', v),
            "aws secret": ("AWS_SECRET_ACCESS_KEY" + "=" + v, v),
            "secret key": ("SECRET_KEY" + "=" + v, v),
            "private key var": ("PRIVATE_KEY" + "=" + v, v),
            "suffixed": ("DB_PASSWORD_PROD" + "=" + v, v),
            "pwd": ("p" + "wd=" + v, v),
            "senha": ("sen" + "ha: " + v, v),
            "auth bearer": ("Authorization: " + "Bearer " + v, v),
            "auth basic": ("Authorization: " + "Basic " + "dXNlcjpwYXNz", "dXNlcjpwYXNz"),
            "bare bearer": ("Bearer " + v, v),
            "password flag": ("--" + key + " " + v, v),
            "token flag": ("--to" + "ken " + v, v),
            "url": ("postgres://user:" + v + "@host:5432/db", v),
            "url with at": ("postgres://user:ab@" + v + "@host/db", v),
            "gitlab": ("gl" + "pat-" + v + "abcde", v),
            "npm": ("np" + "m_" + v + "abcde", v),
            "hugging face": ("h" + "f_" + v + "abcde", v),
            "slack": ("xo" + "xb-" + "1" * 12, "1" * 12),
            "google": ("AI" + "za" + "g" * 35, "g" * 35),
            "jwt": ("ey" + "J" + "h" * 12 + "." + "i" * 12 + "." + "j" * 12, "i" * 12),
            "token equals": ("to" + "ken=" + v, v),
            "key without end": ("-----BEGIN " + "PRIVATE KEY-----\nMIIB" + v, v),
            "accented email": ("joão" + "@exemplo.pt", "joã"),
            "decomposed email": ("joa\u0303o" + "@exemplo.pt", "joa"),
        }
        for name, (text, secret) in forms.items():
            with self.subTest(form=name):
                self.assertNotIn(secret, st.redact("guarda " + text + " aqui"))

    def test_redact_leaves_prose_alone(self):
        for text in ("muda o token de acesso e a password do formulário",
                     "uma basic configuration com bearer authentication",
                     "usa http://localhost:8080/a e não@"):
            with self.subTest(text=text):
                self.assertEqual(st.redact(text), text)

    def test_redact_keeps_the_rule_after_a_name(self):
        for text in ("password: nunca a escrevas no código", "token: usa sempre o do .env", "secret: never commit it",
                     "usa --password só em testes", "se token == null devolve 401", "token:\n- usa sempre", "token:\n* never paste it",
                     "password: não.", "a senha: é a do cofre", "the token: don't log it", "**password:** nunca a escrevas", "token: -"):
            with self.subTest(text=text):
                self.assertEqual(st.redact(text), text)

    def test_redact_more_forms(self):
        v = "Zq7" + "x" * 12
        key = "pass" + "word"
        forms = {
            "word outside the list": key + ": correto cavalo",
            "quoted common word": key + ': "nunca ' + v + '"',
            "marker then value": "to" + "ken:\n- " + v,
            "unclosed double": key + ': "abc ' + v,
            "unclosed single": key + ": 'abc " + v,
            "unclosed backtick": key + ": `abc " + v,
            "unclosed escaped": '{\\"' + key + '\\": \\"abc ' + v,
            "typographic": "to" + "ken: “abc " + v + "”",
            "typographic single": "to" + "ken: ‘abc " + v + "’",
            "guillemets": "to" + "ken: «abc " + v + "»",
            "typographic unclosed": "to" + "ken: “abc " + v,
            "single quoted with a space": key + "='abc " + v + "'",
            "backtick with a space": key + "=`abc " + v + "`",
            "bold name": "**" + key + ":** " + v,
            "underscored name": "__" + key + "__: " + v,
            "code name": "`sen" + "ha:` " + v,
            "bold value": key + ": **" + v + "**",
            "passwd": "pass" + "wd=" + v,
            "passphrase": "pass" + "phrase: " + v,
            "palavra-passe": "palavra-" + "passe: " + v,
            "account key": "account_" + "key=" + v,
            "access token flag": "--access-to" + "ken " + v,
            "client secret flag": "--client-sec" + "ret " + v,
            "db password flag": "--db-" + key + " " + v,
            "auth token": "Authorization: " + "Token " + v,
            "auth apikey": "Authorization: " + "ApiKey " + v,
            "auth digest": "Authorization: " + 'Digest username="u", response="' + v + '"',
            "named scheme": "to" + "ken: Token " + v,
        }
        for name, text in forms.items():
            with self.subTest(form=name):
                out = st.redact("guarda " + text)
                self.assertNotIn(v if v in text else "correto", out)

    def test_an_unclosed_quote_does_not_pair_with_a_later_line(self):
        # "Zq7" values are built by concatenation so no scanner takes them for real secrets.
        v, w, r = "Zq7" + "x" * 12, "Wk9" + "y" * 12, "[redacted]"
        name, token = "pass" + "word", "API_TO" + "KEN"
        cases = {
            "two assignments": ("DB_PASS" + 'WORD="abc\n' + token + '="' + v + '"\nusa pnpm', "DB_PASS" + "WORD=" + r + "\n" + token + "=" + r + "\nusa pnpm"),
            "apostrophe inside": (name + ": 'it's " + v + "'", name + ": " + r),
            "text after the quote": (name + '="a"' + v, name + "=" + r),
            "rule with quotes next line": (name + ': "abc ' + v + '\nusa sempre "pnpm" aqui', name + ": " + r + '\nusa sempre "pnpm" aqui'),
            "rule with apostrophe next line": (name + ": 'abc " + v + "\ndon't use npm", name + ": " + r + "\ndon't use npm"),
            "code next line": (name + ": `abc " + v + "\nusa `pnpm` aqui", name + ": " + r + "\nusa `pnpm` aqui"),
            "escaped": (name + ': \\"abc\n' + token + '=\\"' + v + '\\"', name + ": " + r + "\n" + token + "=" + r),
            "typographic": (name + ": “abc\n" + token + ": “" + v + "”\nusa pnpm", name + ": " + r + "\n" + token + ": " + r + "\nusa pnpm"),
            "multi-line value": (name + '="abc ' + v + "\n" + w + '"\nusa pnpm', name + "=" + r + "\nusa pnpm"),
            "compact json": ('{"' + name + '":"' + v + '","to' + 'ken":"' + w + '","a":1}', '{"' + name + '":' + r + ',"to' + 'ken":' + r + ',"a":1}'),
            "json value with a leading space": ('{"' + name + '":" abc ' + v + '"}', '{"' + name + '":' + r + "}"),
        }
        for case, (text, expected) in cases.items():
            with self.subTest(case=case):
                self.assertEqual(st.redact(text), expected)

    def test_a_quoted_name_does_not_swallow_the_rest(self):
        for text in ('o campo "pass' + 'word:" é obrigatório, usa sempre', "nunca uses `pass" + "word=`, usa `SecretStr` sempre"):
            with self.subTest(text=text):
                self.assertEqual(st.redact(text), text)
        v = "Zq7" + "x" * 12
        for text in ('o campo "pass' + 'word:" é ' + "obrigatório, to" + "ken=" + v, 'echo "pass' + 'word:" ' + v):
            with self.subTest(text=text):
                self.assertNotIn(v, st.redact(text))

    def test_redact_after_list_markers_and_in_argument_lists(self):
        v = "Zq7" + "x" * 12
        name = "pass" + "word"
        forms = {marker: name + ":\n" + marker + " " + v for marker in ("1.", "2)", "+", "•", ">", "–")}
        forms.update({
            "mcp args": '"args": ["--api-' + 'key", "' + v + '"]',
            "private key flag": "--private-" + "key " + v,
            "account key flag": "--account-" + "key " + v,
            "senha flag": "--sen" + "ha " + v,
            "flag with scheme": "--to" + "ken Bearer " + v,
        })
        for case, text in forms.items():
            with self.subTest(form=case):
                self.assertNotIn(v, st.redact(text))

    def test_a_quoted_value_inside_outer_quotes(self):
        v, r = "Zq7" + "x" * 12, "[redacted]"
        name = "pass" + "word"
        cases = {
            "double inside single": ("curl -d '" + name + '="a\n' + v + "\"' host", "curl -d '" + name + "=" + r + "' host"),
            "single inside double": ('curl -d "' + name + "='a\n" + v + "'\" host", 'curl -d "' + name + "=" + r + '" host'),
            "one line": ("curl -d '" + name + '="' + v + "\"' host e usa pnpm", "curl -d '" + name + "=" + r + "' host e usa pnpm"),
        }
        for case, (text, expected) in cases.items():
            with self.subTest(case=case):
                self.assertEqual(st.redact(text), expected)

    def test_a_short_number_is_a_value_not_a_list_marker(self):
        r, name = "[redacted]", "pass" + "word"
        cases = {
            "(sen" + "ha: 123)": "(sen" + "ha: " + r,
            name + ": 123.": name + ": " + r,
            name + ": 42)": name + ": " + r,
            "--" + name + " 123.": "--" + name + " " + r,
            name + ": 123. usa pnpm": name + ": " + r + " usa pnpm",
            name + ": 42) e mais": name + ": " + r + " e mais",
            name + ":\n1. Zq7xxxxxxxxxxxx": name + ":\n1. " + r,
            name + ":\r\n  12) Zq7xxxxxxxxxxxx": name + ":\r\n  12) " + r,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(st.redact(text), expected)
        for text in ("to" + "ken:\n1. usa sempre o do .env", name + ":\n- usa o cofre"):
            with self.subTest(text=text):
                self.assertEqual(st.redact(text), text)

    def test_a_secret_said_in_prose(self):
        v, r = "Zq7" + "x" * 12, "[redacted]"
        name, token, pt = "pass" + "word", "to" + "ken", "sen" + "ha"
        cases = {
            "a " + name + " é " + v: "a " + name + " é " + r,
            "the " + token + ' is "' + v + '" ok': "the " + token + " is " + r + " ok",
            "a " + pt + " é: " + v: "a " + pt + " é: " + r,
            "a " + pt + " e' " + v: "a " + pt + " e' " + r,
            "a " + pt + " era '" + v + "'": "a " + pt + " era " + r,
            "the " + name + " was `ab cd 12`": "the " + name + " was " + r,
            "o DB_" + name.upper() + " É abc123": "o DB_" + name.upper() + " É " + r,
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(st.redact(text), expected)
        kept = ["a " + name + " é obrigatória", "o " + token + " é o do .env", "the " + token + " is required",
                "a " + name + " é igual nos 3 ambientes", "a " + name + " é ab12c", "the " + token + " is 'ab 1'",
                "a " + name + " é obrigatória desde 2024", "the " + token + ' is "required" since v2.0.1',
                "the " + token + ' is "not closed\nand v1.2.3 here', "the " + token + " isolated2024 runs"]
        for text in kept:
            with self.subTest(text=text):
                self.assertEqual(st.redact(text), text)

    def test_shell_quotes_glued_to_a_quoted_value(self):
        v, r = "Zq7" + "x" * 12, "[redacted]"
        name = "pass" + "word"
        cases = {
            "apostrophe the shell way": (name + "='it'\"'\"'s" + v + "'", name + "=" + r),
            "single then double": (name + "='a'\"" + v + '"', name + "=" + r),
            "double then single": (name + '="a"\'' + v + "'", name + "=" + r),
            "inside json": ('{"cmd":"x ' + name + "='" + v + "'\"}", '{"cmd":"x ' + name + "=" + r + '"}'),
            "outer quote at the end": ("sh -c '" + name + '="' + v + "\"'", "sh -c '" + name + "=" + r + "'"),
            "outer quote then paren": ("run('" + name + '="' + v + "\"') usa pnpm", "run('" + name + "=" + r + "') usa pnpm"),
        }
        for case, (text, expected) in cases.items():
            with self.subTest(case=case):
                self.assertEqual(st.redact(text), expected)

    def test_prose_with_a_decomposed_accent(self):
        v = "Zq7" + "x" * 12
        said = "a sen" + "ha e\u0301 "
        self.assertEqual(st.redact(said + v), said + "[redacted]")

    def test_redact_stops_at_the_closing_quote(self):
        for opening, closing in (("'", "'"), ("`", "`"), ('"', '"'), ("“", "”"), ("«", "»")):
            with self.subTest(quote=opening):
                text = "pass" + "word=" + opening + "abc def" + closing + " e segue"
                self.assertEqual(st.redact(text), "pass" + "word=[redacted] e segue")

    def test_pasted_tags_without_an_id_and_with_a_longer_id(self):
        self.assertEqual(st.strip_pasted("um <pasted_content>colado</pasted_content> dois").split(), ["um", "dois"])
        text = 'um <pasted_content id="x">a </pasted_content id="xy"> b </pasted_content id="x"> dois'
        self.assertEqual(st.strip_pasted(text).split(), ["um", "dois"])

    def test_strip_pasted_is_fast_on_unclosed_closing_tags(self):
        for text in ('<pasted_content id="x">' + "</pasted_content" * 6000, "<pasted_content>" + "</pasted_content" * 6000):
            start = time.perf_counter()
            st.strip_pasted(text)
            self.assertLess(time.perf_counter() - start, 1.5)

    def test_normalise_drops_underscores(self):
        self.assertEqual(st.normalise("usa snake_case_aqui"), "usa snake case aqui")

    def test_redact_is_fast_on_unbroken_text(self):
        for name, text in {"a": "a" * 100000, "a-": "a-" * 50000, "base64": "QUJj+/9z" * 12500}.items():
            with self.subTest(text=name):
                start = time.perf_counter()
                st.redact(text)
                self.assertLess(time.perf_counter() - start, 2.0)

    def test_match_accepts_a_quote_written_with_spaces_for_punctuation(self):
        self.session("a.jsonl", self.said("don't edit `src/app.py` by hand"))
        code, rows, rest, _ = self.prompts("--match", "don t edit  src app py  by hand")
        self.assertEqual((code, len(rows), rest), (0, 1, ["1 prompts on 1 separate days"]))

    def test_a_sitting_ends_after_eight_hours(self):
        start = datetime(2026, 1, 1, 20).astimezone()
        self.assertEqual(st.separate_days([start, start + timedelta(hours=7, minutes=59)]), 1)
        self.assertEqual(st.separate_days([start, start + timedelta(hours=8)]), 2)

    def test_match_three_words_one_found_one_missing(self):
        self.session("a.jsonl", self.said("usa sempre pnpm"))
        code, rows, rest, _ = self.prompts("--match", "usa sempre pnpm", "--match", "isto nunca foi dito")
        self.assertEqual((code, len(rows), rest), (0, 1, ["not found: isto nunca foi dito", "1 prompts on 1 separate days"]))

    def test_quotes_are_redacted_when_echoed(self):
        secret = "Zq7" + "x" * 12
        code, rows, rest, _ = self.prompts("--match", "a minha pass" + "word=" + secret)
        self.assertEqual((code, rest[0]), (0, "not found: a minha pass" + "word=[redacted]"))
        code, _, err = run(["prompts", "--projects", str(self.dir), "--match", "pass" + "word=" + secret])
        self.assertEqual(code, 2)
        self.assertNotIn(secret, err)

    def test_prompts_skips_local_commands_and_unclosed_paste(self):
        self.session("a.jsonl", self.said("<local-command-stdout>ok</local-command-stdout>"),
                     self.said('olha <pasted_content id="x">usa npm sempre'))
        code, rows, _, _ = self.prompts()
        self.assertEqual((code, [r[3] for r in rows]), (0, ["olha"]))

    def test_pasted_block_ends_at_its_own_closing_tag(self):
        self.session("a.jsonl",
                     self.said('um <pasted_content id="x">a </pasted_content> b </pasted_content id="y"> c </pasted_content id="x"> dois'),
                     self.said('tres <pasted_content id="z">colado</pasted_content> quatro'))
        code, rows, _, _ = self.prompts()
        self.assertEqual((code, [r[3] for r in rows]), (0, ["um dois", "tres quatro"]))

    def test_limit_and_clipped_length(self):
        old = self.session("old.jsonl", self.said("pedido antigo"))
        new = self.session("new.jsonl", self.said("n" * 100))
        os.utime(old, (1000000000, 1000000000))
        os.utime(new, (2000000000, 2000000000))
        code, rows, rest, _ = self.prompts("--limit", "1", "--max-chars", "20")
        self.assertEqual((code, [r[1] for r in rows], len(rows[0][3]), rest), (0, ["new"], 20, ["1 prompts in 1 sessions"]))

    def test_lone_surrogate_is_replaced(self):
        self.session("a.jsonl", self.said("antes \udcff depois"))
        code, rows, _, _ = self.prompts()
        self.assertEqual((code, rows[0][3]), (0, "antes ? depois"))



if __name__ == "__main__":
    unittest.main()
