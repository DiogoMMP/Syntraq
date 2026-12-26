---
name: capture-note
description: Quickly capture a scratch note (a decision, a "why did I do it this way", a gotcha) into a knowledge base's notes/ folder with the right frontmatter, ready for compile-wiki to fold in later. Use when the user wants to jot down a thought, log a decision, or note something to remember later for their knowledge base / wiki.
allowed-tools: Write, Read, Glob, Bash(mkdir *), AskUserQuestion
---

# Capture note

Frictionless note-taking: write down a thought now, let `compile-wiki` organize it later. This is the write side of the `notes/` convention used by the `knowledge-base` skill (both modes: in research mode it holds your own notes and reactions alongside `raw/`).

## Steps

1. **Find the knowledge base.** If the user gave a path, use it. Otherwise look in the current directory (and immediate subdirectories) for a `wiki/` next to a `KB_GUIDE.md`. If none is found, ask where the note should go, or offer to run the `knowledge-base` skill first if there isn't one yet.

2. **Ensure `notes/` exists.** If it doesn't, create it with a short `README.md` explaining the convention (a `status: pending`/`status: compiled` frontmatter marker per note, as described below, and that compiled notes are moved into archive subfolders).

3. **Get the note's content.**
   - If invoked with arguments (`$ARGUMENTS`), use that text directly.
   - Otherwise, if the user's message already contains the thing to remember (e.g. "lembra-te que decidimos X por causa de Y"), use that content directly — don't make them repeat themselves.
   - Only ask if neither is available.

4. **Write the note** to `notes/<YYYY-MM-DD>-<slug>.md`, where `<slug>` is a short kebab-case summary of the content (append `-2`, `-3`, etc. if that filename already exists today):

   ```markdown
   ---
   status: pending
   ---

   <the note content, lightly cleaned up but not rewritten>
   ```

   Always write it at the top level of `notes/` — that's the inbox. Subfolders of `notes/` are the archive of compiled notes; never write a new note into one.

   Add an optional `kind:` when it's evident from what the user said — don't ask for it: `thought` (the default, left out), `decision` when they're recording something decided ("decidimos X por causa de Y"), `question` for something still open.

   **A decision keeps what was ruled out.** When the user said what they decided against, put it after the decision on a line of its own, `Descartado: <what> — <why>` (in the language of the note), one per alternative. In a code-mode KB, add `files:` to the frontmatter with the files the decision is about, when they are evident, one per line, relative to the repository root (`- src/api/client.ts`): only files or folders you checked exist, never a line number. Don't ask for either, and never invent a reason.

   **Research-mode KBs** (`mode: research` in `KB_GUIDE.md`) also have two more kinds and two more fields, again only when evident:
   - `kind: ai-response` when the text is pasted from an AI, with `from:` naming which AI.
   - `kind: message` when it's something another person sent or said — a teacher, a client, a colleague ("o meu colega respondeu…", "o professor disse…"), with `from:` naming who (a role is enough, e.g. `from: professor`).
   - `source:` — the `raw/` file it's about. Paste AI answers and other people's messages verbatim rather than "cleaning them up". If `notes/` has to be created in a research KB, use the wording of `knowledge-base/templates/research-notes-README.md` for its `README.md` (in the KB's language).

5. **Confirm** with one line — the note's filename and a note that `compile-wiki` will fold it into the wiki later. Don't over-narrate; this should feel instant. If the KB has a dashboard, log it silently as [`references/dashboard-data.md`](../../references/dashboard-data.md) says (`event capture-note "<the note's title>"`).

## Notes

- Write the note without hard line breaks — one paragraph or list item per line, however long; pasted text (an AI answer, a message) keeps its own line breaks.
- Don't organize, categorize, or cross-link here — that's `compile-wiki`'s job when it runs later. This skill only captures.
- Don't touch any other file in `notes/` or anything in `wiki/`.

## Credits

Keeping with a decision what was ruled out and the files it is about is adapted from [trailhq/Trail-Code](https://github.com/trailhq/Trail-Code) (MIT).

<!-- other-harnesses:start -->
## Other harnesses

This skill is written for Claude Code. In another agent, keep every step, rule and gate above, and use your client's tool where this skill names a Claude Code one:

| This skill says | Codex | Antigravity | Hermes |
| :--- | :--- | :--- | :--- |
| Ask with `AskUserQuestion` | ask as a short numbered list of options, the recommended one first, and stop until the user answers | the same | the same |
| Start a subagent (`Agent`) | `spawn_agent` with `fork_turns: "none"`, then `wait_agent` | `invoke_subagent` with `TypeName: "self"` | `delegate_task(goal=…, context=…, role="leaf")` |
| A subagent's `model` | set `model` on `spawn_agent` when you can, else the current model | the current model | the current model |
| Continue a running agent (`SendMessage`) | `followup_task` | a new `invoke_subagent` given the same context | a new `delegate_task` given the same context |
| Run another skill (`Skill`, `/plugin:skill`) | read that skill's `SKILL.md` in its plugin's `skills/` folder | the same | `skill_view("<plugin>:<skill>")` |

In Cursor or any other agent, use its own question and subagent tools; with none, ask as a numbered list and do each subagent's task yourself, one after another, with the same brief and output format. Never skip a review or a check a subagent would have done. `allowed-tools` in the frontmatter is read only by Claude Code. Tool names adapted from obra/superpowers (MIT).
<!-- other-harnesses:end -->
