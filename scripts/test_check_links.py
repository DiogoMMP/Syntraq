"""Tests for check_links.py and the link count of dashboard.py. Run: python scripts/test_check_links.py"""
import contextlib
import io
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "plugins" / "knowledge-base" / "scripts"))
import check_links as cl  # noqa: E402
import dashboard  # noqa: E402


class CheckLinks(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.kb = Path(tmp.name).resolve() / "kb"
        self.write("wiki/index.md", "[[A]] [[B]]")
        self.write("wiki/X/A.md", "# A\n")
        self.write("wiki/X/B.md", "# B\n\n## Regra 03/12: `x`\n\nTexto ^bloco\n")
        self.write("raw/x.pdf", "")

    def write(self, path, text):
        p = self.kb / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def found(self, kb=None):
        """The findings as (file name, line, kind)."""
        return [(Path(p).name, n, kind) for p, n, kind, _ in cl.check(kb or self.kb)[0]]

    def in_a(self, text):
        self.write("wiki/X/A.md", text)
        return [(n, kind) for name, n, kind in self.found() if name == "A.md"]

    def test_clean_kb_has_no_findings(self):
        self.assertEqual(self.found(), [])

    def test_valid_links(self):
        for link in ("[[B]]", "[[b.md]]", "[[X/B]]", "[[B|texto]]", "[[#A]]\n# A", "![[x.pdf#page=3]]", "[t](B.md)",
                     "[t](../../raw/x.pdf)", '[t](B.md "título")', "[t](https://a.pt/b c)", "[t](mailto:a@b.pt)", "[t](raw/x.pdf)", "[t](B)", "[[../X/B]]"):
            with self.subTest(link=link):
                self.assertEqual(self.in_a(link), [])

    def test_broken_links_with_their_line(self):
        self.assertEqual(self.in_a("ok\n\n[[Nada]]\n[t](../../raw/nada.pdf)\n[[Y/B]]"),
                         [(3, "broken"), (4, "broken"), (5, "broken")])

    def test_code_is_not_a_link(self):
        self.assertEqual(self.in_a("`[[a,b]]` ``[[c]] ` x``\n```prolog\n[[a,b]]\n```\n~~~\n[[c]]\n```\n[[d]]\n~~~\n"), [])

    def test_link_after_a_code_block_is_checked(self):
        self.assertEqual(self.in_a("```\nx\n```\n[[Nada]]"), [(4, "broken")])

    def test_code_block_edges(self):
        for text, line in (("```x``` [[A]]\n[[Nada]]", 2), ("````\n```\n[[x]]\n````\n[[Nada]]", 5),
                           ("```\n```py\n[[x]]\n```\n[[Nada]]", 5), ("> ```\n> [[x]]\n> ```\n[[Nada]]", 4),
                           ("- ```\n  [[x]]\n  ```\n[[Nada]]", 4), ("> ```\n> [[x]]\n\n[[Nada]]", 4)):
            with self.subTest(text=text):
                self.assertEqual(self.in_a(text), [(line, "broken")])

    def test_formula_is_not_a_link(self):
        self.assertEqual(self.in_a("$E[X](1-p)$ e $P[A](1-P[A])$\n$$\nE[X](1-p)\n$$\n[[Nada]]"), [(5, "broken")])

    def test_prices_are_not_a_formula(self):
        self.assertEqual(self.in_a("custa $5 [[Nada]] ou $6"), [(1, "broken")])

    def test_heading_with_code(self):
        self.assertEqual(self.in_a("[[B#Regra 03/12 `x`]]"), [])
        self.assertEqual(self.in_a("[[B#Outra `x`]]"), [(1, "heading")])

    def test_byte_order_mark(self):
        self.write("wiki/X/B.md", "\ufeff# Título\n")
        self.assertEqual(self.in_a("[[B#Título]]"), [])
        self.write("notes/n.md", '\ufeff---\narticles: ["[[Nada]]"]\n---\n')
        self.assertEqual(self.found(), [("n.md", 2, "broken")])

    def test_outputs_are_checked(self):
        self.write("outputs/o.md", "[[Nada]]")
        self.assertEqual(self.found(), [("o.md", 1, "broken")])

    def test_hash_in_a_file_name(self):
        self.write("raw/a#b.pdf", "")
        self.assertEqual(self.in_a("[t](../../raw/a%23b.pdf) [t](../../raw/a#b.pdf)"), [])

    def test_headings_and_blocks(self):
        self.assertEqual(self.in_a("[[B#Regra 03 12 x]] [[B#B#Regra 03/12 x]] [[B#^bloco]]"), [])
        self.assertEqual(self.in_a("[[B#Outra]]\n[[B#^nada]]\n[t](B.md#regra-0312-x)"),
                         [(1, "heading"), (2, "heading"), (3, "heading")])

    def test_pipe_in_a_table(self):
        self.assertEqual(self.in_a("| a |\n| --- |\n| [[B|t]] |\n| [[B\\|t]] |"), [(3, "table-pipe")])
        self.assertEqual(self.in_a("> | [[B|t]] |"), [(1, "table-pipe")])

    def test_spaces_in_a_path(self):
        self.write("raw/com espaço.pdf", "")
        self.assertEqual(self.in_a("[t](../../raw/com espaço.pdf)"), [(1, "spaces")])
        self.assertEqual(self.in_a("[t](../../raw/com%20espaço.pdf) [t](<../../raw/com espaço.pdf>)"), [])

    def test_decomposed_accents_on_disk(self):
        nfd = unicodedata.normalize("NFD", "Lógica")
        self.write(f"raw/{nfd}/{nfd}.pdf", "")
        self.write(f"wiki/X/{nfd}.md", "")
        self.assertEqual(self.in_a("[t](../../raw/Lógica/Lógica.pdf) [[Lógica]]"), [])

    def test_name_with_a_dot(self):
        self.write("wiki/X/v1.2 notas.md", "")
        self.assertEqual(self.in_a("[[v1.2 notas]]"), [])

    def test_ambiguous_name(self):
        self.write("wiki/Y/B.md", "")
        self.assertEqual(self.in_a("[[B]] [[Y/B]]"), [(1, "ambiguous")])

    def test_a_broken_link_to_an_alias_says_whose_it_is(self):
        self.write("wiki/X/B.md", "---\naliases:\n  - AHP\n---\n")
        self.write("wiki/X/A.md", "[[ahp]]")
        self.assertEqual(cl.check(self.kb)[0], [("wiki/X/A.md", 1, "broken", "[[ahp]] (B has it as an alias: write [[B|...]])")])

    def test_orphan(self):
        self.write("wiki/X/C.md", "[[C]]")
        self.write("wiki/sources.md", "[[C]]")
        self.write("outputs/o.md", "[[C]]")
        self.assertEqual(self.found(), [("C.md", 1, "orphan")])
        self.assertEqual(self.in_a("[[C]]"), [])
        self.assertEqual(self.found(), [])

    def test_general_vault_is_a_target_but_is_not_checked(self):
        self.write("wiki/_geral/G.md", "[[Nada]]")
        self.assertEqual(self.in_a("[[_geral/G]]"), [])
        self.assertEqual(self.found(), [])

    def test_unmounted_raw_is_a_warning_not_broken_links(self):
        (self.kb / "raw/x.pdf").unlink()
        self.write("wiki/X/A.md", "[t](../../raw/x.pdf) ![[x.pdf#page=3]] [[raw/y]]\n[t](nada.md)\n[[Nada]]")
        findings, info = cl.check(self.kb)
        self.assertEqual(([f[1:3] for f in findings], info["raw_skipped"]), ([(2, "broken"), (3, "broken")], 3))

    def test_kb_without_raw_reports_missing_files(self):
        (self.kb / "raw/x.pdf").unlink()
        (self.kb / "raw").rmdir()
        self.assertEqual(self.in_a("![[x.pdf]]"), [(1, "broken")])
        self.write("wiki/sources.md", "")          # a research KB: its raw/ is a folder that isn't mounted
        self.assertEqual(self.in_a("![[x.pdf]]"), [])

    def test_note_articles(self):
        self.write("notes/X/n.md", '---\narticles:\n  - "[[A]]"\n  - B\n  - [[A]]\n  - "[[Nada]]"\nkind: thought\n---\n[[corpo]]\n')
        self.assertEqual(self.found(), [("n.md", 4, "plain"), ("n.md", 5, "plain"), ("n.md", 6, "broken")])

    def test_note_articles_in_one_line(self):
        self.write("notes/X/n.md", '---\narticles: ["[[A]]", B]\n---\n')
        self.assertEqual(self.found(), [("n.md", 2, "plain")])

    def test_note_articles_other_forms(self):
        self.write("notes/README.md", "---\narticles: B\n---\n")
        self.write("notes/X/n.md", '---\narticles: "[[A]]"\ntags:\n  - x\n---\n')
        self.assertEqual(self.found(), [])
        self.write("notes/X/n.md", '---\narticles:\n  - "[[A]]"\ntags:\n  - x\n---\n')
        self.assertEqual(self.found(), [])

    def test_kb_inside_a_larger_vault(self):
        (self.kb.parent / ".obsidian").mkdir()
        (self.kb.parent / "Fora.md").write_text("", encoding="utf-8")
        self.assertEqual(self.in_a("[[Fora]] [[kb/wiki/X/B]]"), [])

    def test_dashboard_ignores_links_in_code(self):
        self.write("wiki/index.md", "[[A]] `[[B]]`")
        self.write("wiki/X/A.md", "`[[a,b]]`\n```prolog\n[[c,d]]\n```\n$[[e]]$\n[[B#Regra `x`]] [[Nada]]\n[[Nada|n]]\n")
        found = dashboard.collect(self.kb, {})
        self.assertEqual(found["broken"], [{"target": "Nada", "count": 2, "in": ["A"]}])
        self.assertEqual(found["not_in_index"], ["B"])

    def test_main(self):
        def run(*args):
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = cl.main(list(args))
            return code, out.getvalue(), err.getvalue()
        self.write("wiki/X/A.md", "[[Nada]]")
        code, out, _ = run(str(self.kb))
        self.assertEqual(code, 0)
        self.assertEqual(out.splitlines(), ["wiki/X/A.md:1: [broken] [[Nada]]", "3 links in 3 files: broken 1"])
        self.assertEqual(run(str(self.kb / "raw"))[0], 2)
        self.assertEqual(run("--fix")[0], 2)


class NoteFiles(unittest.TestCase):
    """The `files:` of a decision note, in a code-mode KB inside a git repository."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name).resolve() / "repo"
        self.kb = self.repo / "docs"
        (self.repo / ".git").mkdir(parents=True)
        self.write("src/app.py", "")
        self.write("docs/KB_GUIDE.md", "---\nmode: code\n---\n")
        self.write("docs/wiki/index.md", "[[A]]")
        self.write("docs/wiki/A.md", "# A\n")

    def write(self, path, text):
        p = self.repo / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def note(self, frontmatter):
        self.write("docs/notes/general/n.md", f"---\n{frontmatter}\n---\n")
        return cl.check(self.kb)[0]

    def gone(self, frontmatter):
        """(line, detail) of each `gone` finding of a note with this frontmatter."""
        return [(n, detail) for _, n, kind, detail in self.note(frontmatter) if kind == "gone"]

    def test_existing_files_are_fine(self):
        self.assertEqual(self.gone('files:\n  - src/app.py\n  - src/\n  - "src/app.py"'), [])

    def test_missing_file_is_gone_with_its_line(self):
        self.assertEqual(self.gone("files:\n  - src/app.py\n  - src/velho.py"), [(4, "src/velho.py")])

    def test_one_line_list_and_single_value(self):
        self.assertEqual(self.gone("files: [src/app.py, src/velho.py]"), [(2, "src/velho.py")])
        self.assertEqual(self.gone("files: src/velho.py"), [(2, "src/velho.py")])

    def test_paths_outside_the_repository(self):
        (self.repo.parent / "fora.txt").write_text("", encoding="utf-8")
        for value in ("../fora.txt", "/etc/passwd", "C:\\x.txt"):
            with self.subTest(value=value):
                self.assertEqual(self.gone(f"files:\n  - {value}"), [(3, f"{value} (not a path inside the repository)")])

    def test_research_kb_is_skipped(self):
        self.write("docs/KB_GUIDE.md", "---\nmode: research\n---\n")
        self.assertEqual(self.gone("files: src/velho.py"), [])

    def test_outside_a_git_repository_is_skipped(self):
        with mock.patch.object(cl, "repo_root", return_value=None):
            self.assertEqual(self.gone("files: src/velho.py"), [])

    def test_git_worktree(self):
        (self.repo / ".git").rmdir()
        self.write(".git", "gitdir: elsewhere\n")
        self.assertEqual(self.gone("files:\n  - src/app.py\n  - src/velho.py"), [(4, "src/velho.py")])

    def test_more_paths_outside_the_repository(self):
        for value in ("src/../../fora.txt", "..\\fora.txt", "~/x", ".."):
            with self.subTest(value=value):
                self.assertEqual(self.gone(f"files:\n  - {value}"), [(3, f"{value} (not a path inside the repository)")])

    def test_trailing_comment_is_not_part_of_the_path(self):
        for frontmatter in ("files:\n  - src/old.py  # client", 'files:\n  - "src/old.py" # client',
                            "files: [src/app.py, src/old.py]  # client", "files:  # client\n  - src/old.py"):
            with self.subTest(frontmatter=frontmatter):
                self.assertEqual([d for _, d in self.gone(frontmatter)], ["src/old.py"])
        self.assertEqual(self.gone('files:\n  - "src/app.py" # client'), [])

    def test_hashes_and_apostrophes_that_are_part_of_a_path(self):
        for path in ("C#/a.py", "a #b.py", "it's.py"):
            self.write(path, "")
        for frontmatter in ("files:\n  - C#/a.py", 'files:\n  - "a #b.py"  # client', "files: [C#/a.py, 'a #b.py']  # client",
                            "files:\n  - it's.py # don't touch", "files: [it's.py]  # don't touch"):
            with self.subTest(frontmatter=frontmatter):
                self.assertEqual(self.gone(frontmatter), [])

    def test_articles_entries_keep_their_comment(self):
        note = '---\narticles:\n  - "[[A]]" # c\n---\n'
        self.assertEqual(list(cl.note_entries(note, "articles")), [(3, '"[[A]]" # c')])

    def test_printed_findings_have_no_bidirectional_characters(self):
        self.note("files: src/\u202eyp.der")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cl.main([str(self.kb)]), 0)
        self.assertIn("src/?yp.der", out.getvalue())

    def test_no_guide_or_no_mode_is_skipped(self):
        for text in ("---\nlanguage: pt-PT\n---\n", None):
            with self.subTest(guide=text):
                if text is None:
                    (self.kb / "KB_GUIDE.md").unlink()
                else:
                    self.write("docs/KB_GUIDE.md", text)
                self.assertEqual(self.gone("files: src/velho.py"), [])

    def test_no_repository_up_to_the_root(self):
        self.assertIsNone(cl.repo_root(Path(self.repo.anchor)))

    def test_printed_findings_have_no_control_characters(self):
        self.note("files: src/\x1b[31mred.py")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cl.main([str(self.kb)]), 0)
        self.assertIn("src/?[31mred.py", out.getvalue())
        self.assertNotIn("\x1b", out.getvalue())

    def test_articles_still_checked(self):
        findings = self.note('files:\n  - src/app.py\narticles:\n  - "[[Nada]]"')
        self.assertEqual([(n, kind, detail) for _, n, kind, detail in findings], [(5, "broken", '"[[Nada]]"')])


if __name__ == "__main__":
    unittest.main()
