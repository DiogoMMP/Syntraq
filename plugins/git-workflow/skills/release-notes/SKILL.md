---
name: release-notes
description: "Write release notes and CHANGELOG sections that someone non-technical can read: what each version changes for the people who use it, in plain words. Finds the package and the range of commits being released (tags, version-file history), discovers the repo's changelog file, format, language and written release rules and follows them, reads every commit, merged PR and unclear diff in the range, and writes a lead paragraph plus one bullet per change — a bold sentence on what works now, then why — grouped by the features users know, breaking changes first, with PR numbers. Never invents a change: every bullet traces to a commit. Shows the full text before writing; never commits, tags or publishes. Also backfills the history of several versions. Called by commit-push when it bumps a version. Use when the user wants release notes, a changelog entry or a version history written — e.g. 'escreve as notas da versão', 'atualiza o CHANGELOG', 'o que mudou nesta versão', 'release notes for 2.1.0', 'write the changelog'."
allowed-tools: ["Bash", "Read", "Edit", "Write", "Grep", "Glob", "AskUserQuestion"]
---

# Release notes — what changed, for the people who use it

**Scope.** This skill writes the notes of one or more versions for the people who use the software and are not technical. It never commits, pushes, tags or creates a release: the commit belongs to `commit-push`, and tags and releases belong to the repository's own process (CI, or the person). Markdown has no line breaks in the middle of a paragraph: one paragraph or list item per line.

---

## Step 1 — What is being released

- **The package.** In a repository with several packages or plugins, the one the user named, or the one whose version file changed. With one package, there is nothing to decide.
- **The new version.** From the version file (`package.json`, `.claude-plugin/plugin.json`, `pyproject.toml`, `*.csproj`, `Cargo.toml`…), or as the user said it.
- **The range of commits**, in this order:
  1. the tag of the previous version, if the repository uses tags (`git tag -l`);
  2. the commit where the version file got the previous version, on the first-parent history of the main branch: list the commits that touch the version file (`git log --first-parent --format=%h -- <version file>`) and read the version in each with `git show <commit>:<file>`, whatever its format (`"version": "1.1.0"` in JSON, `version = "1.1.0"` in TOML, `<Version>1.1.0</Version>` in XML);
  3. for the package's first version (no previous tag, and the version file never had a previous version), every commit up to the new version that touches the package folder; the lead paragraph then says it is the first published version;
  4. otherwise, ask with `AskUserQuestion`.
- **Writing the history of several versions.** One range per version, from the oldest to the newest.

## Step 2 — Where the notes live and how they look

- **Where to look.** `CHANGELOG.md`, `CHANGES.md`, `HISTORY.md` and `RELEASE-NOTES.md`, at the package's root and at the repository's root.
- **The written rules.** `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md` and `docs/` (for example `docs/releasing.md`).
- **What wins.** The format of the sections that already exist (Keep a Changelog with `Added`/`Changed`/`Fixed`, for example) and the written rules win over this skill.
- **No file.** Propose the path and the default format below with `AskUserQuestion`, the recommended one first.
- **Language.** The file's, if it exists; otherwise the repository README's; otherwise the conversation's.
- **The default format:**

  ```markdown
  # <title in the repository's language, e.g. Changelog — <package>>

  ## X.Y.Z (YYYY-MM-DD)

  <lead paragraph>

  ### <area or feature>

  - **<what works now>.** <what was wrong or missing, and why>. (#N)
  ```

## Step 3 — Read every change in the range

- **The commits.** `git log --format='%h %s%n%n%b' <from>..<to> -- <package folder>`. The PR number comes from a `Merge pull request #N` merge, or from `(#N)` in the subject.
- **Changes not committed yet.** When `commit-push` called this skill, the change that justifies the version may not be committed yet: `commit-push` decides the bump before it creates any commit. The range then ends at `HEAD`, and the skill also reads the package's uncommitted changes, staged and unstaged (`git diff HEAD -- <package folder>`), and its new untracked files (`git ls-files --others --exclude-standard -- <package folder>`). In the map, those bullets are marked "not committed yet" instead of a commit hash.
- **When the message is not enough.** Read the diff (`git show <hash> -- <folder>`), the documentation the commit touches and, if `gh` is available, the PR (`gh pr view N`).
- **What to skip.** Version-bump commits and merges with nothing of their own.
- **Internal-only changes** (CI, refactors, tests) go in a final maintenance section, one line each, only if the repository's format has a place for them. Otherwise they stay out, and the report (Step 7) lists them.
- **The map.** Keep a map of bullet → commits, to show in Step 6.

## Step 4 — Write for someone non-technical

- **Lead paragraph.** One to three sentences on what the version does for the people who use it, the biggest change first.
- **Group.** By the areas the reader knows (features, commands, skills), one `###` section per area when there are two or more.
- **One bullet per change.** A bold sentence on what works now, in the words of the person using it; one or two sentences on what was wrong or missing and why it matters; and `(#N)` when it is known.
- **Plain words.** No function names, file paths, "refactor", "regex" or "parser", except what the reader types or sees (a command, an option). A necessary term is explained in a few words.
- **Voice.** Active, present tense. Say what is better, not what was bad.
- **Changes that need action first.** Mark them "**Atenção:**", or the equivalent in the file's language, with what the person has to do, and put them first.
- **Nothing invented.** Every bullet comes from commits in the range, or from the uncommitted changes read in Step 3. No advertising adjectives ("powerful", "seamless"), and numbers only when they were measured.
- **Credits.** Thank outside contributors by handle, when the PR is from someone other than the repository's maintainer.
- **Size.** Proportional. A patch with one fix is one paragraph and one bullet.

## Step 5 — Re-read it as a non-technical reader

- Every bullet answers "what changes for me?".
- No jargon is left.
- Every bullet has its commits, or its "not committed yet" mark, in the map.

## Step 6 — Show it and wait

- **What to show.** The sections exactly as they will be written, and the bullet → commits map, summarised.
- **The question.** Ask "Escrevo?" with `AskUserQuestion`: **"Sim, escreve"** (recommended) / **"Quero alterar"**. End the turn.
- **When writing.** The new sections go at the top, below the title and the introduction, without touching the old ones unless the user asks.

## Step 7 — Report

- The file and the versions written.
- The internal changes left out.
- The next step, which depends on who called the skill. When `commit-push` called it (its Step 4, item 6), return control to `commit-push` instead of naming it as the next step: it goes on to its Step 5 with the notes file staged together with the version bump. Only when the skill was run on its own, name `commit-push` as the next step, with the version bump and the notes in the same commit, and then the repository's release process.

---

## Credits

The structure and voice of the notes adapt the `RELEASE-NOTES.md` and `docs/releasing.md` of [obra/superpowers](https://github.com/obra/superpowers) (MIT).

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
