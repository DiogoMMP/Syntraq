#!/usr/bin/env python3
"""Tests for plugins/academic-writing/scripts/word_template.py. Run: python scripts/test_word_template.py"""
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "plugins/academic-writing/scripts/word_template.py"
DOCUMENT = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"
REL = "http://schemas.microsoft.com/office"


def types(main):
    return f'<Types><Override PartName="/word/document.xml" ContentType="{main}"/><Override PartName="/word/vbaData.xml" ContentType="application/vnd.ms-word.vbaData+xml"/><Override PartName="/word/styles.xml" ContentType="s"/></Types>'


def template(folder, name, main):
    path = folder / name
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("[Content_Types].xml", types(main))
        z.writestr("_rels/.rels", f'<Relationships><Relationship Id="r1" Type="x/officeDocument" Target="word/document.xml"/><Relationship Id="r2" Type="{REL}/2007/relationships/ui/extensibility" Target="customUI/customUI14.xml"/></Relationships>')
        z.writestr("word/document.xml", "<w:document>Vers\u00e3o</w:document>")
        z.writestr("word/styles.xml", "<w:styles/>")
        z.writestr("word/_rels/document.xml.rels", f'<Relationships><Relationship Id="r1" Type="x/styles" Target="styles.xml"/><Relationship Id="r2" Type="{REL}/2006/relationships/vbaProject" Target="vbaProject.bin"/></Relationships>')
        z.writestr("word/vbaProject.bin", b"macro")
        z.writestr("word/vbaData.xml", "<x/>")
        z.writestr("word/_rels/vbaProject.bin.rels", "<Relationships/>")
        z.writestr("customUI/customUI14.xml", "<customUI/>")
    return path


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True, encoding="utf-8")


class WordTemplateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def test_every_template_type_becomes_a_plain_document(self):
        for name, main in {
            "a.dotx": "application/vnd.openxmlformats-officedocument.wordprocessingml.template.main+xml",
            "b.dotm": "application/vnd.ms-word.template.macroEnabledTemplate.main+xml",
            "c.docm": "application/vnd.ms-word.document.macroEnabled.main+xml",
            "d.docx": DOCUMENT,
        }.items():
            with self.subTest(name):
                src = template(self.dir, name, main)
                before = src.read_bytes()
                out = self.dir / (name + ".docx")
                self.assertEqual(run(src, out).returncode, 0)
                with zipfile.ZipFile(out) as z:
                    self.assertEqual(sorted(z.namelist()), ["[Content_Types].xml", "_rels/.rels", "word/_rels/document.xml.rels", "word/document.xml", "word/styles.xml"])
                    content = z.read("[Content_Types].xml").decode()
                    self.assertIn(f'PartName="/word/document.xml" ContentType="{DOCUMENT}"', content)
                    self.assertIn("/word/styles.xml", content)
                    self.assertNotIn("vba", content)
                    self.assertNotIn("extensibility", z.read("_rels/.rels").decode())
                    self.assertIn("officeDocument", z.read("_rels/.rels").decode())
                    rels = z.read("word/_rels/document.xml.rels").decode()
                    self.assertIn("styles.xml", rels)
                    self.assertNotIn("vbaProject", rels)
                    self.assertIn("Vers\u00e3o", z.read("word/document.xml").decode("utf-8"))
                self.assertEqual(src.read_bytes(), before)

    def test_never_overwrites(self):
        src = template(self.dir, "a.docm", DOCUMENT)
        out = self.dir / "out.docx"
        out.write_text("mine")
        self.assertEqual(run(src, out).returncode, 1)
        self.assertEqual(out.read_text(), "mine")

    def test_not_a_word_file(self):
        src = self.dir / "a.docx"
        src.write_text("text")
        out = self.dir / "out.docx"
        self.assertEqual(run(src, out).returncode, 1)
        self.assertFalse(out.exists())

    def test_target_must_be_docx(self):
        self.assertEqual(run(template(self.dir, "a.dotx", DOCUMENT), self.dir / "out.dotx").returncode, 2)


if __name__ == "__main__":
    unittest.main()
