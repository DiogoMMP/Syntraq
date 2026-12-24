"""Tests for tidy_files.py. Run: python scripts/test_tidy_files.py

Everything happens in temporary folders, --state included.
"""
import contextlib
import ctypes
import errno
import io
import json
import os
import struct
import sys
import tempfile
import types
import unicodedata
import unittest
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "plugins" / "everyday" / "scripts" / "tidy_files.py"
sys.path.insert(0, str(SCRIPT.parent))
import tidy_files as tf  # noqa: E402

STAMP = "2026:12:24 21:10:05"
TAKEN = datetime(2026, 12, 24, 21, 10, 5)


def tiff(order="<", stamp=STAMP, exif_offset=26):
    """A TIFF header, IFD0 pointing to the EXIF IFD, and DateTimeOriginal in it."""
    head = (b"II" if order == "<" else b"MM") + struct.pack(order + "HI", 42, 8)
    ifd0 = struct.pack(order + "HHHIII", 1, 0x8769, 4, 1, exif_offset, 0)
    exif = struct.pack(order + "HHHIII", 1, 0x9003, 2, 20, 44, 0)
    return head + ifd0 + exif + stamp.encode() + b"\0"


def jpeg(stamp=STAMP):
    body = b"Exif\0\0" + tiff(stamp=stamp)
    return b"\xff\xd8\xff\xe1" + struct.pack(">H", len(body) + 2) + body + b"\xff\xd9"


def box(kind, payload):
    return struct.pack(">I4s", 8 + len(payload), kind) + payload


def movie(seconds, version=0):
    times = struct.pack(">QQ" if version else ">II", seconds, seconds)
    return box(b"ftyp", b"isom") + box(b"mdat", b"x" * 40) + box(b"moov", box(b"mvhd", bytes([version, 0, 0, 0]) + times))


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name).resolve()
        self.root = self.tmp / "Fotos"
        self.root.mkdir()
        self.state = self.tmp / "state"

    def write(self, rel, data=None, mtime=None):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(rel.encode() if data is None else data)
        if mtime:
            os.utime(p, (mtime, mtime))
        return p

    def tree(self):
        """Every file with its content and date, and every folder."""
        found = {}
        for p in sorted(self.root.rglob("*")):
            rel = p.relative_to(self.root).as_posix()
            found[rel] = None if p.is_dir() else (p.read_bytes(), p.stat().st_mtime_ns)
        return found

    def contents(self):
        return {rel: v[0] for rel, v in self.tree().items() if v}

    def cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = tf.main([str(a) for a in args])
        return code, out.getvalue(), err.getvalue()

    def plan(self, **rules):
        """(exit code, output, plan file or None) of `plan` for these rules."""
        path = self.tmp / "rules.json"
        path.write_text(json.dumps({"root": str(self.root), **rules}), encoding="utf-8")
        code, out, err = self.cli("plan", path, "--state", self.state, "--limit", 0)
        lines = [line[len("plan: "):] for line in out.splitlines() if line.startswith("plan: ")]
        return code, out + err, Path(lines[0]) if lines else None

    def apply(self, **rules):
        code, out, plan = self.plan(**rules)
        self.assertEqual(code, 0, out)
        code, out, err = self.cli("apply", plan, "--state", self.state)
        self.assertEqual(code, 0, out + err)
        return out

    def undo(self):
        return self.cli("undo", "--state", self.state)

    def craft(self, *pairs):
        """A plan written by hand: (from, to) pairs, with the real size and date of each source."""
        moves = []
        for a, b in pairs:
            st = (self.root / a).stat() if (self.root / a).is_file() else None
            moves.append({"from": a, "to": b, "size": st.st_size if st else 0, "mtime_ns": st.st_mtime_ns if st else 0})
        return {"version": 1, "root": str(self.root), "created": "2026-12-24T10:00:00", "moves": moves, "warnings": []}

    def apply_crafted(self, *pairs):
        path = self.tmp / "crafted.plan.json"
        path.write_text(json.dumps(self.craft(*pairs)), encoding="utf-8")
        return self.cli("apply", path, "--state", self.state)


class Scan(Case):
    def test_scan_changes_nothing(self):
        self.write("a.jpg", jpeg())
        self.write("sub/b.txt")
        before = self.tree()
        code, out, err = self.cli("scan", self.root, "--recursive", "--duplicates")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.tree(), before)
        self.assertIn(f"a.jpg\t{len(jpeg())}\t2026-12-24 21:10\tphoto", out)
        self.assertIn("2 files, 2 groups", out)

    def test_scan_reports_series(self):
        for n in (1, 2, 4):
            self.write(f"Natal ({n:02}).jpg")
        code, out, err = self.cli("scan", self.root)
        self.assertEqual(code, 0, err)
        self.assertIn("series: Natal ({n}) count=3 highest=4 digits=2 missing=3", out)


class Numbering(Case):
    def test_pads_to_the_last_number(self):
        for count, width in ((12, 2), (120, 3)):
            with self.subTest(count=count):
                self.root = self.tmp / f"n{count}"
                for i in range(count):
                    self.write(f"img{i}.JPG")
                self.apply(rules=[{"files": ["*.jpg"], "order": "name", "name": "Natal ({n})"}])
                got = self.contents()
                self.assertEqual(sorted(got), [f"Natal ({n:0{width}}).JPG" for n in range(1, count + 1)])
                self.assertEqual(got[f"Natal ({3:0{width}}).JPG"], b"img2.JPG")

    def series(self, existing, new):
        for n in range(1, existing + 1):
            self.write(f"Natal ({n:02}).jpg", f"old{n}".encode())
        for i in range(1, new + 1):
            self.write(f"new{i}.jpg")

    def test_continues_the_series(self):
        self.series(12, 3)
        self.apply(rules=[{"files": ["*.jpg"], "order": "name", "name": "Natal ({n})"}])
        got = self.contents()
        self.assertEqual(got["Natal (01).jpg"], b"old1")
        self.assertEqual([got[f"Natal ({n}).jpg"] for n in (13, 14, 15)], [b"new1.jpg", b"new2.jpg", b"new3.jpg"])
        self.assertEqual(len(got), 15)

    def test_warns_when_digits_grow(self):
        self.series(95, 10)
        code, out, plan = self.plan(rules=[{"files": ["*.jpg"], "order": "name", "name": "Natal ({n})"}])
        self.assertEqual(code, 0, out)
        self.assertIn("warning: digits: existing files use 2 digits, the new ones need 3", out)
        self.assertIn("new1.jpg  →  Natal (096).jpg", out)
        self.assertEqual(len(json.loads(plan.read_text(encoding="utf-8"))["moves"]), 10)

    def test_start_renumbers(self):
        self.series(95, 10)
        self.apply(rules=[{"files": ["*.jpg"], "order": "name", "name": "Natal ({n})", "start": 1}])
        got = self.contents()
        self.assertEqual(sorted(got), [f"Natal ({n:03}).jpg" for n in range(1, 106)])
        self.assertEqual(got["Natal (001).jpg"], b"old1")

    def test_pairs_share_a_number(self):
        for name in ("IMG_1.jpg", "IMG_1.mov", "IMG_1.jpg.xmp", "IMG_2.jpg"):
            self.write(name)
        self.apply(rules=[{"files": ["*.jpg"], "order": "name", "folder": "Natal", "name": "Natal ({n})"}])
        self.assertEqual(self.contents(), {
            "Natal/Natal (01).jpg": b"IMG_1.jpg",
            "Natal/Natal (01).mov": b"IMG_1.mov",
            "Natal/Natal (01).jpg.xmp": b"IMG_1.jpg.xmp",
            "Natal/Natal (02).jpg": b"IMG_2.jpg",
        })


class Dates(Case):
    def test_exif_dates(self):
        heic = box(b"ftyp", b"heic\0\0\0\0") + box(b"mdat", b"\0\0\0\x06Exif\0\0" + tiff(">"))
        for label, data, expected in (
            ("jpeg", jpeg(), TAKEN), ("tiff II", tiff("<"), TAKEN), ("tiff MM", tiff(">"), TAKEN), ("heic", heic, TAKEN),
            ("no exif", b"\xff\xd8\xff\xd9", None), ("empty", b"", None), ("truncated", jpeg()[:30], None),
            ("absurd offset", tiff(exif_offset=0xFFFFFFF0), None), ("zero date", tiff(stamp="0000:00:00 00:00:00"), None),
        ):
            with self.subTest(label):
                self.assertEqual(tf.exif_date(data), expected)

    def test_movie_date(self):
        utc = datetime(2026, 12, 24, 20, 0, 0, tzinfo=timezone.utc)
        seconds = int((utc - datetime(1904, 1, 1, tzinfo=timezone.utc)).total_seconds())
        local = utc.astimezone().replace(tzinfo=None)
        for version in (0, 1):
            with self.subTest(version=version):
                self.assertEqual(tf.movie_date(self.write("v.mp4", movie(seconds, version))), local)
        self.assertIsNone(tf.movie_date(self.write("zero.mp4", movie(0))))
        self.assertIsNone(tf.movie_date(self.write("junk.mp4", b"junk")))

    def test_name_dates(self):
        for stem, expected in (
            ("20261224_153012", datetime(2026, 12, 24, 15, 30, 12)),
            ("2026-12-24 15.30.12", datetime(2026, 12, 24, 15, 30, 12)),
            ("IMG-20261224-WA0001", datetime(2026, 12, 24)),
            ("2026-12-24", datetime(2026, 12, 24)),
            ("99999999_999999", None), ("20261399", None), ("19891231", None), ("scan0001", None),
        ):
            with self.subTest(stem=stem):
                self.assertEqual(tf.name_date(stem), expected)

    def test_natural_order(self):
        self.assertEqual(sorted(["img10", "IMG2", "img1"], key=tf.natural), ["img1", "IMG2", "img10"])

    def test_order_is_required(self):
        self.write("a.jpg")
        code, out, _ = self.plan(rules=[{"files": ["*"], "name": "Natal ({n})"}])
        self.assertEqual(code, 2)
        self.assertIn('error: a numbered rule needs "order"', out)

    def test_taken_order_counts_each_origin(self):
        self.write("z.jpg", jpeg("2026:12:01 10:00:00"))
        self.write("IMG-20261202-WA0001.jpg")
        self.write("a.jpg", mtime=datetime(2026, 12, 3, 12, 0).timestamp())
        code, out, _ = self.plan(rules=[{"files": ["*"], "order": "taken", "name": "{date} ({n})"}])
        self.assertEqual(code, 0, out)
        for line in ("z.jpg  →  2026-12-01 (01).jpg", "IMG-20261202-WA0001.jpg  →  2026-12-02 (01).jpg",
                     "a.jpg  →  2026-12-03 (01).jpg", "dates: photo 1, name 1, modified 1", "warning: modified: 1 "):
            self.assertIn(line, out)

    def test_modified_order(self):
        self.write("a.jpg", jpeg("2026:12:01 10:00:00"), mtime=2_000_000)
        self.write("b.jpg", jpeg("2026:12:02 10:00:00"), mtime=1_000_000)
        _, out, _ = self.plan(rules=[{"files": ["*"], "order": "modified", "name": "N ({n})"}])
        self.assertIn("b.jpg  →  N (01).jpg", out)
        self.assertIn("a.jpg  →  N (02).jpg", out)

    def test_online_only_is_not_opened(self):
        self.write("20261224_153012.jpg", jpeg("2020:01:01 00:00:00"))
        self.write("copy.jpg", jpeg("2020:01:01 00:00:00"))
        refuse = mock.Mock(side_effect=AssertionError("the file was opened"))
        with mock.patch.object(tf, "online_only", return_value=True), mock.patch("builtins.open", refuse), \
                mock.patch.object(Path, "open", refuse):
            code, out, err = self.cli("scan", self.root, "--duplicates")
        self.assertEqual(code, 0, err)
        self.assertIn("online only: 2 not read", out)
        self.assertNotIn("same:", out)
        self.assertIn("2026-12-24 15:30\tname", out)


class Safety(Case):
    def refused(self, *pairs, problem):
        before = self.tree()
        code, out, err = self.apply_crafted(*pairs)
        self.assertEqual(code, 1, out + err)
        self.assertIn(f"problem: {problem}: ", out + err)
        self.assertEqual(self.tree(), before)

    def test_collision_refuses_everything(self):
        for name in ("a.jpg", "b.jpg", "c.pdf"):
            self.write(name)
        before = self.tree()
        code, out, plan = self.plan(rules=[{"files": ["*.jpg"], "name": "Natal"}], moves=[{"from": "c.pdf", "to": "d.pdf"}])
        self.assertEqual(code, 1, out)
        self.assertIn("problem: collision: ", out)
        self.assertIn("add {n} to the name", out)
        self.assertIsNone(plan)
        self.assertEqual(list(self.state.glob("*")), [])
        self.assertEqual(self.tree(), before)
        self.refused(("a.jpg", "x.jpg"), ("b.jpg", "x.jpg"), ("c.pdf", "d.pdf"), problem="collision")

    def test_existing_target_is_refused(self):
        self.write("a.jpg")
        self.write("b.jpg")
        self.write("c.jpg")
        self.refused(("c.jpg", "d.jpg"), ("a.jpg", "b.jpg"), problem="exists")
        self.refused(("a.jpg", "B.jpg"), problem="exists")

    def test_case_and_unicode_collisions(self):
        self.write("a.jpg")
        self.write("b.jpg")
        for one, two in (("Foto.jpg", "foto.jpg"), (unicodedata.normalize("NFC", "é.jpg"), unicodedata.normalize("NFD", "é.jpg"))):
            with self.subTest(one=ascii(one), two=ascii(two)):
                self.refused(("a.jpg", one), ("b.jpg", two), problem="collision")

    def test_swap_and_cycle(self):
        for name in ("a", "b", "c", "d", "e"):
            self.write(name)
        code, out, err = self.apply_crafted(("a", "b"), ("b", "a"), ("c", "d"), ("d", "e"), ("e", "c"))
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.contents(), {"a": b"b", "b": b"a", "c": b"e", "d": b"c", "e": b"d"})

    def test_case_only_rename(self):
        self.write("natal.jpg")
        code, out, err = self.apply_crafted(("natal.jpg", "Natal.jpg"))
        self.assertEqual(code, 0, out + err)
        self.assertEqual(os.listdir(self.root), ["Natal.jpg"])
        self.assertEqual(self.undo()[0], 0)
        self.assertEqual(os.listdir(self.root), ["natal.jpg"])

    def test_changed_or_missing_file_stops_apply(self):
        for problem, spoil in (("changed", lambda p: p.write_bytes(b"something else")), ("gone", lambda p: p.rename(p.parent / "moved"))):
            with self.subTest(problem):
                self.write("a.jpg")
                b = self.write("b.jpg")
                code, out, plan = self.plan(rules=[{"files": ["*.jpg"], "order": "name", "name": "N ({n})"}])
                self.assertEqual(code, 0, out)
                spoil(b)
                before = self.tree()
                code, out, err = self.cli("apply", plan, "--state", self.state)
                self.assertEqual(code, 1, out + err)
                self.assertIn(f"problem: {problem}: ", out + err)
                self.assertEqual(self.tree(), before)

    def test_bad_names(self):
        self.write("a.txt")
        for name in ("a<.txt", "a>.txt", "ab:.txt", 'a".txt', "a\\b.txt", "a|.txt", "a?.txt", "a*.txt", "a\x01.txt",
                     "end /x.txt", "dot./x.txt", "name.txt ", "CON.txt", "nul.txt", "Com1.txt", "x" * 252 + ".txt"):
            with self.subTest(name=ascii(name)):
                found = tf.problems(self.craft(("a.txt", name)))
                self.assertTrue(any(p.startswith("bad-name: ") for p in found), found)
        self.assertEqual(tf.problems(self.craft(("a.txt", "console.txt"))), [])

    def test_extension_never_changes(self):
        self.write("a.jpg")
        code, out, _ = self.plan(moves=[{"from": "a.jpg", "to": "a.png"}])
        self.assertEqual(code, 1, out)
        self.assertIn("problem: extension: ", out)

    def test_paths_outside_are_refused(self):
        self.write("a.txt")
        (self.tmp / "out.txt").write_bytes(b"out")
        for pair in ((str(self.tmp / "out.txt"), "b.txt"), ("a.txt", str(self.tmp / "b.txt")), ("../out.txt", "b.txt"),
                     ("a.txt", "../b.txt"), ("a.txt", "x/../../b.txt"), ("a.txt", "C:b.txt")):
            with self.subTest(pair=pair):
                self.refused(pair, problem="outside")
        target = self.tmp / "elsewhere"
        target.mkdir()
        try:
            if os.name == "nt":
                import _winapi
                _winapi.CreateJunction(str(target), str(self.root / "link"))
            else:
                os.symlink(target, self.root / "link", target_is_directory=True)
        except OSError as e:
            self.skipTest(f"cannot create a link here: {e}")
        code, out, err = self.apply_crafted(("a.txt", "link/a.txt"))
        self.assertEqual(code, 1, out + err)
        self.assertIn("problem: outside: ", out + err)
        self.assertEqual(os.listdir(target), [])
        (target / "in.txt").write_bytes(b"in")
        code, out, err = self.cli("scan", self.root, "--recursive")
        self.assertNotIn("in.txt", out)
        self.assertIn("skipped: 1 (link 1)", out)

    def test_refused_folders(self):
        home = self.tmp / "home" / "me"
        home.mkdir(parents=True)

        def folder(name, *files):
            for f in files:
                self.write(f"{name}/{f}")
            (self.root / name).mkdir(exist_ok=True)
            return self.root / name

        folder("repo/.git", "HEAD")
        cases = (
            (self.root / "nowhere", "not a folder"),
            (Path(self.root.anchor), "the root of a drive"),
            (home, "your home folder"),
            (home.parent, "your home folder"),
            (folder("repo/photos", "a.jpg"), "inside a git repository"),
            (folder("kb", "KB_GUIDE.md"), "a knowledge base: its links depend on these names"),
            (folder("web", "package.json"), "a project or an app library"),
            (folder("Old.photoslibrary", "a.jpg"), "a project or an app library"),
        )
        system = os.environ.get("SystemRoot") if os.name == "nt" else "/usr"
        with mock.patch.object(Path, "home", return_value=home):
            for path, reason in (*cases, (Path(system), "a system folder")):
                with self.subTest(path=str(path)):
                    self.assertEqual(tf.refuse(path), reason)
                    code, _, err = self.cli("scan", path)
                    self.assertEqual((code, err), (2, f"error: {reason}\n"))
            self.assertIsNone(tf.refuse(self.root))

    def test_project_subfolders_are_skipped(self):
        for name in ("a.txt", "web/package.json", "web/x.txt", "r/.git/HEAD", "r/y.txt", "vault/.obsidian/c", "Tool.app/z",
                     ".hidden", "~$doc.docx", "desktop.ini", "half.part", "ok/b.txt"):
            self.write(name)
        code, out, err = self.cli("scan", self.root, "--recursive")
        self.assertEqual(code, 0, err)
        self.assertIn("2 files, 2 groups", out)
        self.assertIn("skipped: 8 (hidden 2, project 4, system 1, temporary 1)", out)
        self.refused(("a.txt", "web/a.txt"), problem="project")
        self.refused(("web/x.txt", "x.txt"), problem="project")

    def test_unknown_keys_and_placeholders(self):
        self.write("a.jpg")
        for rules, message in (
            ({"rules": [], "force": True}, "unknown key: force"),
            ({"rules": [{"files": ["*"], "name": "x", "delete": True}]}, "unknown key: delete"),
            ({"moves": [{"from": "a.jpg", "to": "b.jpg", "overwrite": True}]}, "unknown key: overwrite"),
            ({"rules": [{"files": ["*"], "name": "{camera}"}]}, "unknown placeholder: {camera}"),
            ({"rules": [{"files": ["*"], "folder": "{name}"}]}, "unknown placeholder: {name}"),
            ({"rules": [{"files": ["*"]}]}, 'a rule needs "folder" or "name"'),
            ({}, 'needs "rules", "moves" or "duplicates"'),
        ):
            with self.subTest(message):
                code, out, _ = self.plan(**rules)
                self.assertEqual(code, 2, out)
                self.assertIn(message, out)

    def test_no_delete_calls(self):
        source = SCRIPT.read_text(encoding="utf-8")
        for word in ("unlink", "os.remove", "rmtree", "os.replace", "shutil"):
            self.assertNotIn(word, source)


class Undo(Case):
    def test_undo_restores_the_tree(self):
        self.write("a.jpg")
        self.write("old/b.jpg")
        (self.root / "empty").mkdir()
        before = self.tree()
        out = self.apply(rules=[{"files": ["**"], "order": "name", "folder": "2026/Natal", "name": "N ({n})"}])
        self.assertIn("done: 2 files, 2 folders created", out)
        self.assertIn('undo "', out)
        code, out, err = self.undo()
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.tree(), before)
        self.assertEqual(self.undo()[0::2], (2, "error: nothing to undo\n"))
        code, out, _ = self.cli("history", "--state", self.state)
        self.assertEqual(code, 0)
        self.assertIn(f"\t{self.root}\t2 files\t", out)

    def test_undo_after_a_failure_halfway(self):
        real = tf.rename
        chain = (("a", "x/a"), ("b", "x/b"), ("c", "x/c"), ("d", "x/d"))
        cycle = (("a", "b"), ("b", "c"), ("c", "d"), ("d", "a"))
        for pairs in (chain, cycle):
            with self.subTest(pairs=pairs):
                for name in "abcd":
                    self.write(name)
                before = self.tree()
                calls = []

                def fail_third(src, dst):
                    calls.append(src)
                    if len(calls) == 3:
                        raise OSError("in use")
                    real(src, dst)

                with mock.patch.object(tf, "rename", fail_third):
                    code, out, err = self.apply_crafted(*pairs)
                self.assertEqual(code, 1, out + err)
                self.assertRegex(err, r"error: stopped after \d of 4: in use")
                self.assertIn('undo "', out + err)
                code, out, err = self.undo()
                self.assertEqual(code, 0, out + err)
                self.assertEqual(self.tree(), before)

    def test_undo_keeps_folders_with_files(self):
        self.write("a.jpg")
        self.apply(moves=[{"from": "a.jpg", "to": "New/Deep/a.jpg"}])
        self.write("New/later.txt")
        self.assertEqual(self.undo()[0], 0)
        self.assertEqual(sorted(self.tree()), ["New", "New/later.txt", "a.jpg"])

    def test_undo_reports_an_occupied_place(self):
        for name in ("a", "b", "c"):
            self.write(name)
        self.apply(moves=[{"from": n, "to": f"x/{n}"} for n in "abc"])
        self.write("a", b"newcomer")
        (self.root / "x" / "c").rename(self.tmp / "taken-away")
        code, out, _ = self.undo()
        self.assertEqual(code, 1, out)
        self.assertIn("occupied: a ", out)
        self.assertIn("missing: c", out)
        self.assertEqual(self.contents(), {"a": b"newcomer", "b": b"b", "x/a": b"a"})


class Duplicates(Case):
    def test_duplicates_are_grouped(self):
        self.write("deep/er/a.jpg", b"same")
        self.write("img10.jpg", b"same")
        self.write("img2.jpg", b"same")
        self.write("other.jpg", b"else")
        self.write("e1", b"")
        self.write("e2", b"")
        code, out, err = self.cli("scan", self.root, "--recursive", "--duplicates")
        self.assertEqual(code, 0, err)
        self.assertEqual([x for x in out.splitlines() if x.startswith("same:")], ["same: img2.jpg = img10.jpg = deep/er/a.jpg"])

    def test_duplicates_move_with_their_path(self):
        self.write("a.jpg", b"same")
        self.write("sub/b.jpg", b"same")
        self.apply(duplicates="Repetidos")
        self.assertEqual(self.contents(), {"a.jpg": b"same", "Repetidos/sub/b.jpg": b"same"})
        code, out, plan = self.plan(duplicates="Repetidos")
        self.assertEqual(code, 0, out)
        self.assertEqual(json.loads(plan.read_text(encoding="utf-8"))["moves"], [])

    def test_copy_with_a_unique_pair_stays(self):
        self.write("IMG_1.jpg", b"same")
        self.write("sub/IMG_1.jpg", b"same")
        self.write("sub/IMG_1.mov", b"only here")
        code, out, plan = self.plan(duplicates="Repetidos")
        self.assertEqual(code, 0, out)
        self.assertIn("warning: pair: sub/IMG_1.jpg", out)
        self.assertEqual(json.loads(plan.read_text(encoding="utf-8"))["moves"], [])


class Review(Case):
    def logs(self):
        """The logs written so far, the oldest first."""
        return sorted(self.state.glob("*.log.json"), key=lambda p: json.loads(p.read_text(encoding="utf-8"))["applied"])

    def not_undone(self):
        for _, log in tf.logs(self.state):
            self.assertIsNone(log.get("undone"))

    def twins(self):
        for name in "ab":
            self.write(name, name.upper().encode(), mtime=1_000_000)

    def test_undo_leaves_a_replaced_or_edited_file(self):
        for n in "xyz":
            self.write(f"{n}.jpg", f"photo {n}".encode())
        self.apply(rules=[{"files": ["*"], "order": "name", "name": "Natal ({n})"}])
        (self.root / "Natal (03).jpg").rename(self.tmp / "gone.jpg")
        self.write("Natal (03).jpg", b"another photo")
        self.write("Natal (02).jpg", b"photo y, edited")
        code, out, _ = self.undo()
        self.assertEqual(code, 1, out)
        self.assertIn("changed: Natal (02).jpg", out)
        self.assertIn("changed: Natal (03).jpg", out)
        self.assertEqual(self.contents(), {"x.jpg": b"photo x", "Natal (02).jpg": b"photo y, edited",
                                           "Natal (03).jpg": b"another photo"})
        self.not_undone()

    def test_undo_without_its_notes_finds_each_file(self):
        for keep in (0, 1, 2):
            with self.subTest(notes_kept=keep):
                self.write("a", b"AAAA")
                self.write("b", b"B")
                before = self.tree()
                code, out, err = self.apply_crafted(("a", "b"), ("b", "a"))
                self.assertEqual(code, 0, out + err)
                steps = tf.steps_path(self.logs()[-1])
                steps.write_text("".join(steps.read_text().splitlines(True)[:keep]))
                code, out, err = self.undo()
                self.assertEqual(code, 0, out + err)
                self.assertEqual(self.tree(), before)

    def test_undo_does_not_guess_between_twins(self):
        self.twins()
        self.assertEqual(self.apply_crafted(("a", "b"), ("b", "a"))[0], 0)
        tf.steps_path(self.logs()[0]).rename(self.tmp / "lost")
        after = self.tree()
        code, out, _ = self.undo()
        self.assertEqual(code, 1, out)
        self.assertIn("ambiguous: a", out)
        self.assertIn("ambiguous: b", out)
        self.assertEqual(self.tree(), after)
        self.not_undone()

    def test_undo_of_twins_with_notes(self):
        self.twins()
        before = self.tree()
        self.assertEqual(self.apply_crafted(("a", "b"), ("b", "a"))[0], 0)
        self.assertEqual(self.undo()[0], 0)
        self.assertEqual(self.tree(), before)

    def test_log_and_notes_reach_the_disk(self):
        events = []
        real = tf.rename
        self.write("a")
        with mock.patch.object(tf.os, "fsync", lambda fd: events.append("sync")), \
                mock.patch.object(tf, "rename", lambda a, b: (events.append("rename"), real(a, b))):
            self.assertEqual(self.apply_crafted(("a", "b"))[0], 0)
        self.assertEqual(events, ["sync", "sync", "rename", "sync"])

    def test_a_later_log_is_undone_first(self):
        self.write("x", b"X")
        self.write("other", b"O")
        self.apply(moves=[{"from": "x", "to": "y"}])
        self.apply(moves=[{"from": "y", "to": "z"}])
        self.apply(moves=[{"from": "other", "to": "else"}])
        first, second, _ = self.logs()
        code, _, err = self.cli("undo", first, "--state", self.state)
        self.assertEqual(code, 2, err)
        self.assertIn(f"undo the later log first: {second.as_posix()}", err)
        self.assertEqual(self.contents(), {"z": b"X", "else": b"O"})
        for log in (second, first):
            self.assertEqual(self.cli("undo", log, "--state", self.state)[0], 0)
        self.assertEqual(self.contents(), {"x": b"X", "else": b"O"})

    def test_undo_picks_the_newest_log(self):
        self.write("a", b"A")
        self.write("b", b"B")
        self.apply(moves=[{"from": "a", "to": "a2"}])
        self.apply(moves=[{"from": "b", "to": "b2"}])
        self.assertEqual(self.undo()[0], 0)
        self.assertEqual(self.contents(), {"a2": b"A", "b": b"B"})

    def test_two_runs_in_one_second_keep_both_logs(self):
        class Frozen(datetime):
            @classmethod
            def now(cls, tz=None):
                return datetime(2026, 12, 24, 10, 0, 0)

        self.write("a")
        with mock.patch.object(tf, "datetime", Frozen):
            self.apply(moves=[{"from": "a", "to": "b"}])
            self.apply(moves=[{"from": "b", "to": "c"}])
        self.assertEqual(len(list(self.state.glob("*.log.json"))), 2)
        self.assertEqual(len(list(self.state.glob("*.plan.json"))), 2)

    def test_undo_command_is_safe_to_paste(self):
        self.root = self.tmp / "Férias $(x) `y`"
        self.write("a")
        out = self.apply(moves=[{"from": "a", "to": "b"}])
        log = self.logs()[0]
        self.assertRegex(log.name, r"^[\w .\-]+$")
        self.assertIn("Férias", log.name)
        self.assertIn(f'undo: python "{SCRIPT.as_posix()}" undo "{log.as_posix()}"', out)

    def test_a_blocked_folder_does_not_stop_the_undo(self):
        self.write("old/a.txt", b"A")
        self.write("c.txt", b"C")
        self.apply(moves=[{"from": "old/a.txt", "to": "x/a.txt"}, {"from": "c.txt", "to": "x/c.txt"}])
        (self.root / "old").rmdir()
        self.write("old", b"now a file")
        code, out, err = self.undo()
        self.assertEqual(code, 1, out + err)
        self.assertIn("occupied: old/a.txt", out)
        self.assertEqual(self.contents(), {"old": b"now a file", "c.txt": b"C", "x/a.txt": b"A"})

    def edit_log(self, change):
        log = self.logs()[0]
        data = json.loads(log.read_text(encoding="utf-8"))
        change(data)
        log.write_text(json.dumps(data), encoding="utf-8")

    def test_a_hand_edited_log_is_refused(self):
        self.write("a")
        self.apply(moves=[{"from": "a", "to": "b"}])
        original = self.logs()[0].read_text(encoding="utf-8")
        for label, change in (
            ("outside", lambda d: d["moves"][0].update({"from": "../a"})),
            ("folder outside", lambda d: d["created"].append("../Fotos")),
            ("tmp", lambda d: d["moves"][0].update(tmp="precious.txt")),
            ("tmp elsewhere", lambda d: d["moves"][0].update(tmp="x/.tidy-0123abcd.tmp")),
        ):
            with self.subTest(label):
                self.logs()[0].write_text(original, encoding="utf-8")
                self.edit_log(change)
                code, _, err = self.undo()
                self.assertEqual(code, 2, err)
                self.assertEqual(self.contents(), {"b": b"a"})

    @unittest.skipUnless(os.name == "nt", "a backslash is a separator only on Windows")
    def test_backslash_is_never_safe_on_windows(self):
        self.assertFalse(tf.safe(self.root, "a\\b"))

    def test_an_occupied_tmp_name_is_not_written_over(self):
        self.write("a", b"AAAA")
        self.write("b", b"B")
        self.assertEqual(self.apply_crafted(("a", "b"), ("b", "a"))[0], 0)
        data = json.loads(self.logs()[0].read_text(encoding="utf-8"))
        for move in data["moves"]:
            self.write(move["tmp"], b"precious")
        code, out, err = self.undo()
        self.assertEqual(code, 1, out + err)
        self.assertIn("occupied: ", out)
        self.assertEqual([(self.root / m["tmp"]).read_bytes() for m in data["moves"]], [b"precious"] * 2)

    def test_pair_in_two_unicode_forms(self):
        self.write(unicodedata.normalize("NFC", "Férias.jpg"), b"jpg")
        self.write(unicodedata.normalize("NFD", "Férias.mov"), b"mov")
        self.apply(rules=[{"files": ["*"], "order": "name", "name": "Natal ({n})"}])
        self.assertEqual(self.contents(), {"Natal (01).jpg": b"jpg", "Natal (01).mov": b"mov"})

    def test_moving_half_a_pair_warns(self):
        self.write("IMG_1.jpg")
        self.write("IMG_1.mov")
        code, out, _ = self.plan(moves=[{"from": "IMG_1.jpg", "to": "x/IMG_1.jpg"}])
        self.assertEqual(code, 0, out)
        self.assertIn("warning: pair: IMG_1.mov", out)

    def test_a_second_copy_gets_a_suffix(self):
        self.write("a.jpg", b"same")
        for expected in ("Repetidos/sub/b.jpg", "Repetidos/sub/b (2).jpg", "Repetidos/sub/b (3).jpg"):
            self.write("sub/b.jpg", b"same")
            self.apply(duplicates="Repetidos")
            self.assertIn(expected, self.contents())
        self.assertEqual(len(self.contents()), 4)

    def test_the_original_name_is_kept(self):
        self.write("IMG_1 (1).jpg", b"same")
        self.write("IMG_1.jpg", b"same")
        self.write("IMG_2.jpg", b"that")
        self.write("IMG_2 (1).jpg", b"else")
        _, out, _ = self.cli("scan", self.root, "--duplicates")
        self.assertEqual([x for x in out.splitlines() if x.startswith("same:")], ["same: IMG_1.jpg = IMG_1 (1).jpg"])

    def test_crafted_metadata_is_bounded(self):
        marker = b"Exif\0\0"
        self.assertEqual(tf.exif_date(b"xx" + marker * 7 + marker + tiff()), TAKEN)
        self.assertIsNone(tf.exif_date(b"xx" + marker * 8 + marker + tiff()))

        def long_ifd(position):
            count = position + 1
            exif_at = 8 + 2 + 12 * count + 4
            entries = struct.pack("<HHII", 1, 3, 1, 0) * position + struct.pack("<HHII", 0x8769, 4, 1, exif_at)
            exif = struct.pack("<HHHIII", 1, 0x9003, 2, 20, exif_at + 18, 0)
            return b"II" + struct.pack("<HIH", 42, 8, count) + entries + b"\0\0\0\0" + exif + STAMP.encode() + b"\0"

        self.assertEqual(tf.exif_date(long_ifd(511)), TAKEN)
        self.assertIsNone(tf.exif_date(long_ifd(512)))
        full = movie(3_900_000_000)
        for boxes, found in ((9000, True), (10000, False)):
            path = self.write("v.mp4", box(b"free", b"") * boxes + full)
            self.assertEqual(tf.movie_date(path) is not None, found, boxes)

    def test_a_lone_surrogate_in_a_name(self):
        try:
            self.write("a\udc80.jpg", b"x")
        except (OSError, UnicodeError) as e:
            self.skipTest(f"this disk refuses the name: {e}")
        code, out, plan = self.plan(rules=[{"files": ["*"], "order": "name", "name": "N ({n})"}])
        self.assertEqual(code, 0, ascii(out))
        self.assertIn("N (01).jpg", plan.with_name(plan.name.replace(".plan.json", ".txt")).read_text(encoding="utf-8"))

    def test_clean_removes_what_drives_the_terminal(self):
        for ch in "\x1b\n\u202e\u2066\u200e\u200f\u061c\u2028\u2029":
            with self.subTest(ch=ascii(ch)):
                self.assertEqual(tf.clean(f"a{ch}b"), "a?b")

    @unittest.skipIf(os.name == "nt", "POSIX permissions")
    def test_the_state_folder_is_private(self):
        self.write("a")
        self.plan(moves=[{"from": "a", "to": "b"}])
        self.assertEqual(self.state.stat().st_mode & 0o777, 0o700)

    def test_whatsapp_date(self):
        self.assertEqual(tf.name_date("WhatsApp Image 2026-12-24 at 21.10.05"), TAKEN)

    def test_folders_made_before_are_not_removed(self):
        (self.root / "mine").mkdir()
        self.write("a")
        self.apply(moves=[{"from": "a", "to": "mine/a"}])
        self.assertEqual(self.undo()[0], 0)
        self.assertEqual(sorted(self.tree()), ["a", "mine"])

    def test_a_folder_is_not_a_free_name(self):
        self.write("a")
        (self.root / "b").mkdir()
        code, out, _ = self.apply_crafted(("a", "b"))
        self.assertEqual(code, 1, out)
        self.assertIn("problem: exists: b", out)

    def test_star_stays_in_one_folder(self):
        self.write("a.jpg")
        self.write("sub/b.jpg")
        self.apply(rules=[{"files": ["*.jpg"], "folder": "x"}])
        self.assertEqual(sorted(self.contents()), ["sub/b.jpg", "x/a.jpg"])

    def test_a_partial_undo_stays_pending(self):
        self.write("a")
        self.apply(moves=[{"from": "a", "to": "x/a"}])
        self.write("a", b"newcomer")
        self.assertEqual(self.undo()[0], 1)
        self.not_undone()


class Refusals(Case):
    def test_knowledge_bases_and_libraries_from_inside(self):
        self.write("kb/KB_GUIDE.md")
        self.write("kb/raw/photos/a.jpg")
        self.write("P.photoslibrary/originals/a.jpg")
        self.assertEqual(tf.refuse(self.root / "kb" / "raw" / "photos"), "a knowledge base: its links depend on these names")
        self.assertEqual(tf.refuse(self.root / "P.photoslibrary" / "originals"), "a project or an app library")
        _, out, _ = self.cli("scan", self.root, "--recursive")
        self.assertIn("0 files", out)
        self.assertIn("project 2", out)

    def test_apply_and_undo_refuse_on_their_own(self):
        self.write("a")
        self.apply(moves=[{"from": "a", "to": "b"}])
        (self.root / ".git").mkdir()
        code, _, err = self.undo()
        self.assertEqual((code, err), (2, "error: inside a git repository\n"))
        with self.assertRaisesRegex(tf.Refused, "inside a git repository"):
            tf.apply(self.craft(("b", "c")), self.state / "direct.log.json")
        self.assertEqual(sorted(p.name for p in self.root.iterdir()), [".git", "b"])

    def test_long_path_and_share_spellings(self):
        for text, expected in (
            (r"\\?\C:\Windows", r"C:\Windows"), (r"\\?\UNC\nas\photos\2026", r"\\nas\photos\2026"),
            (r"\\nas\photos\2026", r"\\nas\photos\2026"), ("C:/Users/x/Fotos", r"C:\Users\x\Fotos"),
            (r"\\.\C:\x", None), (r"\\?\Volume{1}\x", None), (r"\\localhost\C$\Windows", None),
            (r"\\127.0.0.1\d$", None), (r"\\pc\ADMIN$\x", None), (r"\\?\UNC\localhost\c$\x", None),
        ):
            with self.subTest(text=text):
                self.assertEqual(tf.plain_path(text), expected)

    @unittest.skipUnless(os.name == "nt", "Windows spellings")
    def test_windows_system_folders_by_any_spelling(self):
        system = os.environ["SystemRoot"]
        for path, reason in (
            ("\\\\?\\" + system, "a system folder"),
            ("\\\\?\\" + os.environ["ProgramFiles"], "a system folder"),
            (system.lower(), "a system folder"),
            (f"\\\\localhost\\{system[0]}$\\Windows", "a device path or an administrative share"),
            (str(Path(os.environ["APPDATA"]).parent), "a system folder"),
        ):
            with self.subTest(path=path):
                self.assertEqual(tf.refuse(Path(path)), reason)

    def elsewhere(self):
        """The temporary folder moved aside, so that the folders of a test aren't exempt."""
        return mock.patch.object(tf.tempfile, "gettempdir", return_value=str(self.tmp / "temp"))

    @unittest.skipUnless(os.name == "nt", "Windows variables")
    def test_each_system_variable(self):
        folders = {v: self.tmp / "sys" / str(i) for i, v in enumerate(tf.SYSTEM_VARIABLES)}
        for folder in folders.values():
            (folder / "sub").mkdir(parents=True)
        for name in ("SystemRoot", "ProgramFiles", "ProgramFiles(x86)", "ProgramData", "APPDATA", "LOCALAPPDATA"):
            with self.subTest(name), self.elsewhere(), \
                    mock.patch.dict(os.environ, {v: str(folders[v]) if v == name else "" for v in folders}):
                self.assertEqual(tf.refuse(folders[name] / "sub"), "a system folder")

    def test_a_folder_holding_a_system_folder(self):
        (self.root / "AppData" / "Roaming").mkdir(parents=True)
        (self.root / "Photos").mkdir()
        with self.elsewhere(), mock.patch.object(tf, "system_folders", return_value=[self.root / "AppData" / "Roaming"]):
            self.assertEqual(tf.refuse(self.root / "AppData"), "a system folder")
            self.assertIsNone(tf.refuse(self.root / "Photos"))

    def test_a_mount_point_is_a_drive(self):
        with mock.patch.object(tf.os.path, "ismount", return_value=True):
            self.assertEqual(tf.refuse(self.root), "the root of a drive")

    def test_windows_drives_in_wsl(self):
        for path, reason in (
            ("/mnt/c", "the root of a drive"), ("/mnt/c/Windows", "a system folder"), ("/mnt/d/PROGRAM FILES/x", "a system folder"),
            ("/mnt/c/Program Files (x86)", "a system folder"), ("/mnt/c/ProgramData", "a system folder"),
            ("/mnt/c/Users", "your home folder"), ("/mnt/c/Users/me", "your home folder"),
            ("/mnt/c/Users/me/AppData/Local", "a system folder"), ("/mnt/c/Users/me/Pictures", None),
            ("/mnt/d/Fotos", None), ("/mnt/data/Windows", None), ("/home/me/Windows", None),
        ):
            with self.subTest(path=path):
                self.assertEqual(tf.windows_drive_reason(PurePosixPath(path).parts), reason)

    @unittest.skipUnless(os.name != "nt" and os.path.isdir("/mnt/c/Windows"), "only in WSL")
    def test_real_wsl_drive(self):
        self.assertEqual(tf.refuse(Path("/mnt/c")), "the root of a drive")
        self.assertEqual(tf.refuse(Path("/mnt/c/Windows")), "a system folder")

    def test_macos_cloud_folders(self):
        home = self.root / "me"
        library = home / "Library"
        allowed = ("Mobile Documents/com~apple~CloudDocs", "Mobile Documents/com~apple~CloudDocs/Fotos",
                   "CloudStorage/OneDrive-Personal", "CloudStorage/GoogleDrive-x/My Drive")
        refused = ("", "CloudStorage", "Mobile Documents", "Mobile Documents/com~apple~Pages", "Mail")
        for rel in allowed + refused:
            (library / rel).mkdir(parents=True, exist_ok=True)
        with self.elsewhere(), mock.patch.object(Path, "home", return_value=home), \
                mock.patch.object(tf, "system_folders", return_value=[library]):
            for platform, rel, reason in [("darwin", r, None) for r in allowed] + [("darwin", r, "a system folder") for r in refused] \
                    + [("linux", allowed[2], "a system folder")]:
                with self.subTest(platform=platform, rel=rel), mock.patch.object(tf.sys, "platform", platform):
                    self.assertEqual(tf.refuse(library / rel), reason)


class Rename(Case):
    def libc(self, result=0, error=0):
        calls = []

        def call(*args):
            calls.append(args)
            ctypes.set_errno(error)
            return result

        return types.SimpleNamespace(renameat2=call, renamex_np=call), calls

    def test_each_system_asks_not_to_replace(self):
        for platform, expected in (("linux", (-100, b"a", -100, b"b", 1)), ("darwin", (b"a", b"b", 4))):
            with self.subTest(platform):
                libc, calls = self.libc()
                tf.exclusive_rename("a", "b", platform, libc)
                self.assertEqual(calls, [expected])

    def test_what_cannot_be_done_safely_stops(self):
        for label, platform, libc, error in (
            ("unsupported by the disk", "linux", self.libc(-1, errno.EINVAL)[0], OSError),
            ("unsupported by the system", "darwin", self.libc(-1, errno.ENOTSUP)[0], OSError),
            ("no such call", "linux", types.SimpleNamespace(), OSError),
            ("another system", "sunos5", self.libc()[0], OSError),
        ):
            with self.subTest(label), self.assertRaisesRegex(error, "cannot rename without risking an overwrite"):
                tf.exclusive_rename("a", "b", platform, libc)
        with self.assertRaises(FileExistsError):
            tf.exclusive_rename("a", "b", "linux", self.libc(-1, errno.EEXIST)[0])

    def test_which_rename_is_used(self):
        a, b = self.write("a"), self.root / "b"
        for platform, alias, exclusive in (("win32", False, False), ("linux", False, True), ("darwin", False, True), ("darwin", True, False)):
            with self.subTest(platform=platform, alias=alias), mock.patch.object(tf.sys, "platform", platform), \
                    mock.patch.object(tf, "alias", return_value=alias), mock.patch.object(tf.os, "rename") as plain, \
                    mock.patch.object(tf, "exclusive_rename") as safe:
                tf.rename(a, b)
                self.assertEqual((safe.called, plain.called), (exclusive, not exclusive))

    @unittest.skipIf(os.name == "nt", "os.rename already refuses to replace on Windows")
    def test_the_real_call_never_replaces(self):
        a, b = self.write("a", b"A"), self.write("b", b"B")
        with self.assertRaises(FileExistsError):
            tf.rename(a, b)
        self.assertEqual(self.contents(), {"a": b"A", "b": b"B"})


class Leftovers(Case):
    logs = Review.logs

    def two_logs(self):
        self.write("x", b"X")
        self.write("k", b"K")
        self.apply(moves=[{"from": "x", "to": "y"}])
        self.apply(moves=[{"from": "y", "to": "z"}, {"from": "k", "to": "k2"}])
        return self.logs()

    def read(self, log):
        return dict(tf.logs(self.state))[log]

    def history(self):
        return [line.split("\t")[3] for line in self.cli("history", "--state", self.state)[1].splitlines()]

    def test_a_log_that_cannot_be_finished_stops_blocking(self):
        first, second = self.two_logs()
        (self.root / "k2").rename(self.tmp / "deleted")
        code, out, _ = self.undo()
        self.assertEqual(code, 1, out)
        self.assertIn("missing: k", out)
        self.assertIsNone(self.read(second)["undone"])
        self.assertTrue(self.read(second)["tried"])
        self.assertEqual(self.history()[0], "partly")
        code, out, err = self.undo()                 # the earlier one is no longer blocked, and is next
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.contents(), {"x": b"X"})

    def test_a_partly_undone_log_is_tried_again_by_name(self):
        first, second = self.two_logs()
        (self.root / "k2").rename(self.tmp / "deleted")
        self.assertEqual(self.undo()[0], 1)
        (self.tmp / "deleted").rename(self.root / "k2")
        code, out, err = self.cli("undo", second, "--state", self.state)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.contents(), {"y": b"X", "k": b"K"})
        self.assertNotIn("tried", self.read(second))
        self.assertNotIn("partly", self.history())

    def test_an_undo_stopped_by_an_error_is_not_marked(self):
        first, second = self.two_logs()
        with mock.patch.object(tf, "rename", side_effect=OSError("in use")):
            self.assertEqual(self.undo()[0], 1)
        self.assertNotIn("tried", self.read(second))
        self.assertEqual(self.cli("undo", first, "--state", self.state)[0], 2)

    def test_nothing_is_ambiguous_after_an_apply_that_changed_nothing(self):
        self.write("a", b"A", mtime=1_000_000)
        self.write("b", b"B", mtime=1_000_000)
        before = self.tree()
        with mock.patch.object(tf, "rename", side_effect=OSError("in use")):
            self.assertEqual(self.apply_crafted(("a", "b"), ("b", "a"))[0], 1)
        code, out, err = self.undo()
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.tree(), before)

    def test_hard_links_can_be_undone(self):
        self.write("a", b"same file")
        try:
            os.link(self.root / "a", self.root / "b")
        except OSError as e:
            self.skipTest(f"no hard links here: {e}")
        before = self.tree()
        self.apply(moves=[{"from": "a", "to": "x/a"}, {"from": "b", "to": "x/b"}])
        code, out, err = self.undo()
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.tree(), before)

    def test_a_same_size_edit_is_a_change(self):
        self.write("a", b"1234", mtime=1_000_000)
        self.apply(moves=[{"from": "a", "to": "b"}])
        self.write("b", b"5678", mtime=2_000_000)
        code, out, _ = self.undo()
        self.assertEqual(code, 1, out)
        self.assertIn("changed: b", out)
        self.assertEqual(self.contents(), {"b": b"5678"})

    def test_a_later_log_of_another_folder_does_not_block(self):
        self.write("x")
        self.apply(moves=[{"from": "x", "to": "y"}])
        self.root = self.tmp / "Outras"
        self.write("x")
        self.apply(moves=[{"from": "x", "to": "y"}])
        code, out, err = self.cli("undo", self.logs()[0], "--state", self.state)
        self.assertEqual(code, 0, out + err)

    def test_later_logs_are_looked_for_in_the_state_folder(self):
        first, second = self.two_logs()
        aside = self.tmp / "aside"
        aside.mkdir()
        for path in (first, tf.steps_path(first)):
            (aside / path.name).write_bytes(path.read_bytes())
        code, _, err = self.cli("undo", aside / first.name, "--state", self.state)
        self.assertEqual(code, 2, err)
        self.assertIn(f"undo the later log first: {second.as_posix()}", err)

    def test_a_file_renamed_to_another_unicode_form_is_found(self):
        composed, decomposed = (unicodedata.normalize(f, "Férias") for f in ("NFC", "NFD"))
        self.write("a", b"A")
        self.apply(moves=[{"from": "a", "to": composed}])
        (self.root / composed).rename(self.root / decomposed)
        code, out, err = self.undo()
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.contents(), {"a": b"A"})


class Round2Rules(Case):
    def test_a_suffix_avoids_the_other_copies(self):
        for name in ("a.jpg", "Repetidos/sub/a.jpg", "sub/a.jpg", "sub/a (2).jpg"):
            self.write(name, b"same")
        self.apply(duplicates="Repetidos")
        self.assertEqual(sorted(self.contents()),
                         ["Repetidos/sub/a (2).jpg", "Repetidos/sub/a (3).jpg", "Repetidos/sub/a.jpg", "a.jpg"])

    def test_copies_that_are_a_pair_share_the_suffix(self):
        for name, data in (("b.jpg", b"jpg"), ("b.mov", b"mov"), ("sub/b.jpg", b"jpg"), ("sub/b.mov", b"mov")):
            self.write(name, data)
        self.write("Repetidos/sub/b.jpg", b"old")
        self.apply(duplicates="Repetidos")
        self.assertEqual(self.contents()["Repetidos/sub/b (2).jpg"], b"jpg")
        self.assertEqual(self.contents()["Repetidos/sub/b (2).mov"], b"mov")

    def test_a_suffix_avoids_the_target_of_a_move(self):
        self.write("a.jpg", b"same")
        self.write("sub/b.jpg", b"same")
        self.write("c.jpg", b"other")
        self.apply(moves=[{"from": "c.jpg", "to": "Repetidos/sub/b.jpg"}], duplicates="Repetidos")
        self.assertEqual(self.contents(), {"a.jpg": b"same", "Repetidos/sub/b.jpg": b"other", "Repetidos/sub/b (2).jpg": b"same"})

    def test_two_spellings_of_one_folder_are_the_same(self):
        (self.root / "a").mkdir()
        (self.root / "b").mkdir()
        self.assertTrue(tf.same_dir(self.root / "a", self.root / "b" / ".." / "a"))
        self.assertFalse(tf.same_dir(self.root / "a", self.root / "b"))

    @unittest.skipUnless(os.name == "nt", "a mapped drive is a Windows thing")
    def test_a_drive_that_leads_to_an_admin_share_is_refused(self):
        with mock.patch.object(Path, "resolve", return_value=Path(r"\\localhost\C$\x")):
            self.assertIsNone(tf.resolved(self.root))

    def test_dataless_files_are_online_only(self):
        self.assertTrue(tf.online_only(types.SimpleNamespace(st_flags=0x40000000)))
        self.assertFalse(tf.online_only(types.SimpleNamespace(st_flags=0x20)))

    def elsewhere(self):
        return mock.patch.object(tf.tempfile, "gettempdir", return_value=str(self.tmp / "temp"))

    def test_a_home_inside_a_system_folder(self):
        var = self.root / "var"
        home = var / "home" / "me"
        for folder in (home / "Pictures", home / "Library" / "x", home / ".config", var / "log"):
            folder.mkdir(parents=True)
        system = [var, home / "Library", home / ".config"]
        with self.elsewhere(), mock.patch.object(Path, "home", return_value=home), \
                mock.patch.object(tf, "system_folders", return_value=system):
            self.assertIsNone(tf.refuse(home / "Pictures"))
            for folder in (home / "Library", home / "Library" / "x", home / ".config", var / "log"):
                self.assertEqual(tf.refuse(folder), "a system folder", folder)

    @unittest.skipUnless(os.name == "nt", "Windows folders")
    def test_the_whole_appdata_folder_is_refused(self):
        appdata = self.root / "AppData"
        for name in ("Local", "LocalLow/x", "Outra"):
            (appdata / name).mkdir(parents=True)
        clear = {v: "" for v in tf.SYSTEM_VARIABLES}
        with self.elsewhere(), mock.patch.dict(os.environ, {**clear, "LOCALAPPDATA": str(appdata / "Local")}):
            for folder in (appdata, appdata / "LocalLow" / "x", appdata / "Outra"):
                self.assertEqual(tf.refuse(folder), "a system folder", folder)


class Closing(Case):
    logs = Review.logs
    twins = Review.twins

    def test_the_log_is_never_rewritten_by_undo(self):
        self.write("a")
        self.write("b")
        self.apply(moves=[{"from": "a", "to": "x/a"}, {"from": "b", "to": "x/b"}])
        log = self.logs()[0]
        written = log.read_bytes()
        (self.root / "x" / "b").rename(self.tmp / "away")
        for expected, mark in ((1, "tried "), (0, "undone ")):
            self.assertEqual(self.cli("undo", log, "--state", self.state)[0], expected)
            self.assertEqual(log.read_bytes(), written)
            self.assertTrue(tf.steps_path(log).read_text(encoding="utf-8").splitlines()[-1].startswith(mark))
            if expected:
                (self.root / "x").mkdir(exist_ok=True)       # the undo removed the emptied folder
                (self.tmp / "away").rename(self.root / "x" / "b")
        self.assertEqual(self.cli("undo", "--state", self.state)[2], "error: nothing to undo\n")

    def test_the_outcome_survives_a_line_cut_short_before_it(self):
        self.write("a")
        self.write("b")
        self.apply(moves=[{"from": "a", "to": "x/a"}, {"from": "b", "to": "x/b"}])
        log = self.logs()[0]
        with open(tf.steps_path(log), "a", encoding="utf-8") as f:
            f.write("1 t")                                   # a power cut in the middle of a note
        for name in ("a", "b"):                              # nothing to move back, so no other note first
            (self.root / "x" / name).unlink()
        self.assertEqual(self.undo()[0], 1)
        self.assertIn("tried", tf.outcome(log))

    def test_undo_does_not_follow_a_link_in_another_unicode_form(self):
        composed, decomposed = (unicodedata.normalize(f, "café") for f in ("NFC", "NFD"))
        self.write("a", b"A")
        self.apply(moves=[{"from": "a", "to": f"{composed}/a"}])
        outside = self.tmp / "outside"
        (self.root / composed).rename(outside)
        try:
            if os.name == "nt":
                import _winapi
                _winapi.CreateJunction(str(outside), str(self.root / decomposed))
            else:
                os.symlink(outside, self.root / decomposed, target_is_directory=True)
        except OSError as e:
            self.skipTest(f"cannot create a link here: {e}")
        code, out, err = self.undo()
        self.assertNotEqual(code, 0, out + err)
        self.assertEqual((outside / "a").read_bytes(), b"A")
        self.assertFalse((self.root / "a").exists())

    def test_twins_without_the_start_line_are_ambiguous(self):
        self.twins()
        self.assertEqual(self.apply_crafted(("a", "b"), ("b", "a"))[0], 0)
        tf.steps_path(self.logs()[0]).write_text("", encoding="utf-8")
        after = self.tree()
        code, out, _ = self.undo()
        self.assertEqual(code, 1, out)
        self.assertIn("ambiguous: a", out)
        self.assertEqual(self.tree(), after)

    def test_a_suffix_leaves_the_name_of_a_copy_still_to_come(self):
        # Without extensions "a" is handled before "a (2)", whose own name it must not take.
        for name in ("a", "Repetidos/sub/a", "sub/a", "sub/a (2)"):
            self.write(name, b"same")
        self.apply(duplicates="Repetidos")
        moves = json.loads(self.logs()[0].read_text(encoding="utf-8"))["moves"]
        self.assertEqual({m["from"]: m["to"] for m in moves},
                         {"sub/a": "Repetidos/sub/a (3)", "sub/a (2)": "Repetidos/sub/a (2)"})

    def test_a_name_cannot_be_a_file_and_a_folder(self):
        self.write("a.txt")
        self.write("b.txt")
        found = tf.problems(self.craft(("a.txt", "new"), ("b.txt", "new/a.txt")))
        self.assertIn("collision: new is both a file and a folder", found)


if __name__ == "__main__":
    unittest.main()
