"""Tests for how the study scripts (render.py, anki_export.py) read Obsidian markdown.

Run: python scripts/test_study_markdown.py. No pandoc or Word needed; python-docx is replaced by a stub when missing.
"""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "plugins" / "study" / "scripts"))
try:
    import docx  # noqa: F401
except ImportError:
    for name in ("docx", "docx.enum", "docx.enum.table", "docx.enum.text", "docx.enum.style", "docx.enum.section",
                 "docx.shared", "docx.oxml", "docx.oxml.ns"):
        sys.modules[name] = mock.MagicMock()
import anki_export  # noqa: E402
import render  # noqa: E402


def blocks(text):
    """The non-blank lines of the prepared source."""
    return [line for line in render.strip_obsidian(text).splitlines() if line.strip()]


class Render(unittest.TestCase):
    def test_folded_callout_is_printed_open(self):
        self.assertEqual(blocks("> [!example]- Resolução\n> **Resposta**\n>\n> | a |\n> | --- |\n\nFim"),
                         ["**Resolução**", "**Resposta**", "| a |", "| --- |", "Fim"])

    def test_blank_lines_pandoc_needs(self):
        self.assertEqual(render.strip_obsidian("antes\n> [!example]- R\n> | a |\ndepois"),
                         "antes\n\n**R**\n\n| a |\n\ndepois\n")

    def test_nested_callout_becomes_a_box(self):
        self.assertEqual(blocks("> [!example]- R\n> x\n>\n> > [!tip] Cotação\n> > - a\n> depois"),
                         ["**R**", "x", '::: {custom-style="Exam box"}', "**Cotação**", "- a", ":::", "depois"])

    def test_box_of_each_type(self):
        for kind, box in (("warning", "Warning"), ("EXAMPLE", "Example"), ("tip", "Exam"), ("question", "Note")):
            with self.subTest(kind=kind):
                self.assertEqual(blocks(f"> [!{kind}]\n> x"), [f'::: {{custom-style="{box} box"}}', "x", ":::"])
        self.assertEqual(blocks("> [!tip]+ T\n> x"), ['::: {custom-style="Exam box"}', "**T**", "x", ":::"])

    def test_code_in_a_callout_keeps_its_content(self):
        self.assertEqual(blocks("> [!example]- R\n> ```prolog\n> p([[a,b]]).\n> > [!tip] x\n> ```"),
                         ["**R**", "```prolog", "p([[a,b]]).", "> [!tip] x", "```"])

    def test_quotes_boxes_and_code_blocks_stay(self):
        for text in ("> citação\n> [x]", '::: {custom-style="Exam box"}\n- a\n:::', "```\n> [!tip]- x\n[[a]]\n```",
                     "> ```prolog\n> x([[a,b]]).\n> ```", "- ```\n  [[a,b]]\n  ```", "````\n```\n[[a]]\n````"):
            with self.subTest(text=text):
                self.assertEqual(blocks(text), text.splitlines())

    def test_formulas_stay(self):
        for text in ("$P[A](1-P[A])$", "$$\nE[X](1-p)/2\n$$", r"$\left[x/y\right](a/b)$", "    handlers[i](evt)"):
            with self.subTest(text=text):
                self.assertEqual(blocks(text), text.splitlines())

    def test_links_after_code_and_prices(self):
        self.assertEqual(blocks("```x``` [[A]]\n[[B]]"), ["```x``` A", "B"])
        self.assertEqual(blocks("> ```\n> [[a]]\n\n[[B]]"), ["> ```", "> [[a]]", "B"])
        self.assertEqual(blocks("custa $5 [[A]] ou $6"), ["custa $5 A ou $6"])

    def test_links(self):
        for text, expected in (
            ("[[A]], [[X/B]], [[C|c]]", "A, B, c"),
            ("| [[C\\|c]] |", "| c |"),
            ("[slides 12–15](<../../raw/aula 3 (v2).pdf#page=12>).", "slides 12–15."),
            ("[f](../raw/f(1).pdf) [w](https://a.pt) [s](#x)", "f [w](https://a.pt) [s](#x)"),
            ("![c](figuras/x.png){width=80%}", "![c](figuras/x.png){width=80%}"),
            ("`[[a,b]]` e `[x](y.pl)`", "`[[a,b]]` e `[x](y.pl)`"),
        ):
            with self.subTest(text=text):
                self.assertEqual(blocks(text), [expected])


    def test_pandoc_gets_the_prepared_text(self):
        seen = []
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(render, "render_mermaid", side_effect=lambda text, _: seen.append(text) or text), \
                mock.patch.object(render.subprocess, "run", return_value=mock.Mock(returncode=0, stdout="pandoc 3.8", stderr="")):
            source = Path(tmp) / "s.md"
            source.write_text("[[A|a]]", encoding="utf-8")
            render.run_pandoc("pandoc", source, Path(tmp) / "s.docx", "ref.docx", False)
        self.assertEqual(seen, ["a\n"])


class Anki(unittest.TestCase):
    def test_source_line_is_plain_text(self):
        html = anki_export.to_html("Fonte: [[Tema]], [slide 14](<../raw/aula 3.pdf#page=14>), [w](https://a.pt)", [])
        self.assertEqual(html, "Fonte: Tema, slide 14, [w](https://a.pt)")


if __name__ == "__main__":
    unittest.main()
