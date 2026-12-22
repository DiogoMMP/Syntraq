# Markdown for Obsidian

How to write the KB's `.md` files so that Obsidian shows them, and links them, as meant. Applies to what a skill writes or edits from now on: never rewrite an existing article only to match this. Documents made to be printed (summaries, exam sheets) follow their own skill's rules instead.

## Links

- **Between notes:** `[[Article Name]]`, by file name. Add the folder (`[[Area/Article Name]]`) only when two files share the name.
- **To a section:** `[[Article Name#Heading]]`, with the heading as it is written, or `[[#Heading]]` in the same file. GitHub-style anchors (`#my-heading-0312`) don't work in Obsidian.
- **Other text:** `[[Article Name|text]]`. Inside a table, escape the bar: `[[Article Name\|text]]`; otherwise it splits the cell.
- **An alias isn't a target:** `[[Alias]]` stays unresolved even when an article lists it in `aliases:`. Write `[[Article Name|Alias]]`.
- **To `raw/`:** a relative markdown link. When the path has spaces, write them as `%20` or put the path in `<…>`.
- **To a page of a PDF:** add `#page=N`, e.g. `[slide 14](<../../raw/BD/aula 3.pdf#page=14>)`: Obsidian opens the PDF there. `N` is the page of the file, counted from 1, not the number printed on the slide or page, which may differ. Only for PDFs; for other files say the slide or section in the text.
- **In the frontmatter:** in quotes, `"[[Article Name]]"`. Without the quotes YAML reads a list, not a link.

## Callouts

Use a callout only for what the reader must not miss, a few per article at most, and always with the same meaning:

| Callout | For |
| --- | --- |
| `> [!warning]` | a common mistake, a trap, or sources that contradict each other |
| `> [!example]` | a worked example |
| `> [!question]` | something still open |
| `> [!tip]` | a hint, or what earns the marks in an exam |
| `> [!note]` | a side remark, such as the author's own view apart from what the sources say |

Put the title, in the KB's language, on the same line (`> [!warning] Erro comum`), and every line of the body after `> `. An article that already uses other types keeps them.

A `-` after the type (`> [!example]- Solução`) keeps the callout closed until it is clicked. Use it only for what the reader should try before seeing: a solution, a hint. Never close a definition, a warning or anything the article needs to be understood.

## Aliases

An article people also look for by another name (an acronym, the name in the other language, an older title) lists those names in its frontmatter, so Obsidian's quick switcher and link suggestions find it:

```markdown
---
aliases:
  - AHP
  - Analytic Hierarchy Process
---
```

Only names that are really used, and never one that is another article's name or alias. An article with no such name needs no frontmatter. Keep every other key the frontmatter already has (the exams article keeps `exam_map:`). Don't record the area: the folder already says it.
