# Markdown for Obsidian

How to write the KB's `.md` files so that Obsidian shows them, and links them, as meant. Applies to what a skill writes or edits from now on: never rewrite an existing article only to match this. Documents made to be printed (summaries, exam sheets) follow their own skill's rules instead.

## Links

- **Between notes:** `[[Article Name]]`, by file name. Add the folder (`[[Area/Article Name]]`) only when two files share the name.
- **To a section:** `[[Article Name#Heading]]`, with the heading as it is written, or `[[#Heading]]` in the same file. GitHub-style anchors (`#my-heading-0312`) don't work in Obsidian.
- **Other text:** `[[Article Name|text]]`. Inside a table, escape the bar: `[[Article Name\|text]]`; otherwise it splits the cell.
- **An alias isn't a target:** `[[Alias]]` stays unresolved even when an article lists it in `aliases:`. Write `[[Article Name|Alias]]`.
- **To `raw/`:** a relative markdown link. When the path has spaces, write them as `%20` or put the path in `<…>`.
- **In the frontmatter:** in quotes, `"[[Article Name]]"`. Without the quotes YAML reads a list, not a link.

## Callouts

Use a callout only for what the reader must not miss, a few per article at most, and always with the same meaning:

| Callout | For |
| --- | --- |
| `> [!warning]` | a common mistake, a trap, or sources that contradict each other |
| `> [!example]` | a worked example |
| `> [!question]` | something still open |
| `> [!note]` | a side remark, such as the author's own view apart from what the sources say |

Put the title, in the KB's language, on the same line (`> [!warning] Erro comum`), and every line of the body after `> `. An article that already uses other types keeps them.
