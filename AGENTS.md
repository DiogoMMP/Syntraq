# AGENTS.md

Guidance for AI coding agents (Claude Code, Codex, Cursor, Copilot, …) working in this repository. Humans: see `README.md`.

## Project

Syntraq is a Claude Code plugin marketplace with seven plugins (`git-workflow`, `dev-tools`, `project-docs`, `knowledge-base`, `study`, `academic-writing`, `everyday`). The product is the skills themselves: each is a `plugins/<plugin>/skills/<skill>/SKILL.md` written for an agent to follow, plus a few shared Python scripts. There is no application code to build.

## Commands

- `claude plugin validate .` — validate the marketplace manifest
- `claude plugin validate ./plugins/<plugin>` — validate one plugin
- `python plugins/academic-writing/scripts/sync_word_skill.py` — copy `plugins/academic-writing/references/` into the `-word` skills (`--check` only compares)
- `python scripts/lint_skills.py` — lint the skills (also run by the pre-commit hook; enable it with `git config core.hooksPath .githooks`)
- `python scripts/lint_skills.py --base origin/main` — also check that every changed plugin has a bumped version and that the Syntraq version and CHANGELOG.md follow (CI runs it on PRs; the hook does not)
- `python scripts/test_lint_skills.py` — the lint's own tests
- `python scripts/release.py` — show the tag and release the release workflow would create for each Syntraq version in CHANGELOG.md (`--publish` creates them; CI does it on main)
- `python scripts/test_release.py` — its tests
- `python scripts/run_evals.py` — run the behaviour evals (`claude plugin eval`) of the skills changed since `origin/main`, by hand before committing a skill change (`--skill`, `--plugin`, `--all`, `--jobs`, `--dry-run`)
- `python scripts/test_run_evals.py` — its tests
- `python scripts/test_session_timeline.py` — tests of the session reader used by `diagnose-session` and `create-agents-md`
- `python scripts/test_check_links.py` — tests of the link checker used by `wiki-lint` and `compile-wiki`
- `python scripts/test_word_template.py` — tests of the Word template converter used by `new-manuscript`
- `python scripts/test_study_markdown.py` — tests of how the `study` scripts read Obsidian markdown
- `python scripts/test_tidy_files.py` — tests of the script `organize-files` uses to rename, move and undo
- `python scripts/test_compare_page.py` — tests of the script `compare-products` uses to save a comparison and write its page
- `python scripts/sync_manifests.py` — regenerate the other harnesses' manifests from the Claude ones (`--check` only compares; the pre-commit hook and CI run it)
- `python scripts/test_sync_manifests.py` — its tests

### CI

`.github/workflows/lint.yml` runs the tests of the lint and of the repo's scripts, checks the generated manifests and runs the lint on every PR to `main` and every push to `main`, and on PRs also `python scripts/lint_skills.py --base origin/main` (a changed plugin must have a higher version, except for its README and evals/). The GitGuardian app also runs on PRs. `.github/workflows/release.yml` creates the Syntraq tag and release on every push to `main` that changes `CHANGELOG.md` or `.claude-plugin/marketplace.json`. The lint is not a substitute for `claude plugin validate`: run both before every commit. The behaviour evals never run in CI.

## Architecture

```
.claude-plugin/marketplace.json     # the catalogue: one entry per plugin, with its description; metadata.version is the Syntraq version
CHANGELOG.md                        # the Syntraq versions, newest first, then the old per-plugin history (Portuguese)
.agents/plugins/marketplace.json    # generated: the Codex catalogue
.cursor-plugin/marketplace.json     # generated: the Cursor catalogue
plugins/<plugin>/
  .claude-plugin/plugin.json        # name, description and version of the plugin
  plugin.json                       # generated: Agent Plugins manifest (Codex, Antigravity, Hermes)
  .cursor-plugin/plugin.json        # generated: Cursor manifest
  .hermes-plugin/                   # generated: Hermes native plugin (plugin.yaml, __init__.py)
  README.md                         # the plugin's skills in detail (Portuguese)
  skills/<skill>/SKILL.md           # one skill, with templates/ or references/ beside it when needed
  evals/<skill>--<case>/            # behaviour evals (claude plugin eval)
  references/  scripts/             # rules and scripts shared by the plugin's skills
scripts/                            # the skill lint and its tests
.githooks/                          # the pre-commit hook
```

## Conventions

- **Skill descriptions** — the frontmatter `description` is one line (no `>` or `|` block) of 1024 characters or fewer, in double quotes when it contains `: `; `python scripts/lint_skills.py` checks it.
- **Adding or renaming a skill** — update the plugin's description in both `marketplace.json` and its `plugin.json`, the plugin's `README.md`, and the table in the root `README.md`.
- **Other harnesses** — only the Claude manifests (`.claude-plugin/marketplace.json`, `plugins/<plugin>/.claude-plugin/plugin.json`) are edited by hand; after changing one (a version bump included), run `python scripts/sync_manifests.py` and commit the generated files with it. The same script appends the shared "Other harnesses" section, between `<!-- other-harnesses:start -->` and `<!-- other-harnesses:end -->`, to every SKILL.md: change its text only in `NOTES_BODY`, never inside a skill.
- **Evals** — every skill has a trigger case, `plugins/<plugin>/evals/<skill>--trigger/`; pressure scenarios are `<skill>--<scenario>/`. Format in `docs/testing.md`. Run `python scripts/run_evals.py` before committing a skill change.
- **Credits** — when a skill adapts an idea from another project, add a *Credits* section to the skill naming the source and its license, and a line under *Créditos* in the root `README.md`.
- **Skills for knowledge bases** (`knowledge-base`, `study`) never assume the KB folder uses git, and never impose a structure on `raw/`: they discover it.
- **Questions to the user inside a skill** always go through `AskUserQuestion`, recommended option first.
- **Markdown** — one paragraph, list item or table row per line in every `.md` file; never hard-wrap prose.

## Git workflow

- **Branching:** GitHub flow. `main` is what users install; every change lives on a short-lived `feature/<slug>`, `fix/<slug>` or `docs/<slug>` branch and reaches `main` only by pull request, merged with a merge commit.
- **Commits:** Conventional Commits in English, with the plugin as the scope (`feat(study): …`, `fix(knowledge-base): …`). Commit messages wrap at ~72 columns. Run both `claude plugin validate` commands for what you changed before committing.
- **Versions:** the Syntraq marketplace has its own semver in `metadata.version` of `.claude-plugin/marketplace.json`, and each plugin keeps its own in `plugins/<plugin>/.claude-plugin/plugin.json` (clients use it to update). A PR that changes plugins has one `chore(release): release Syntraq X.Y.Z` commit before the PR that bumps every changed plugin and the Syntraq version (by the largest plugin bump) and adds the `## X.Y.Z (YYYY-MM-DD)` section, with a `### <plugin> A.B.C` per changed plugin, at the top of the root `CHANGELOG.md` (format in `docs/releasing.md`). Patch: fixes and tuning. Minor: a new skill, behaviour or supported harness. Major: a change that makes users act differently — a skill renamed or removed, a changed record layout, a newly required config.
- **Records:** big changes (several plugins, the repo's structure, more than one PR) are planned and recorded in `docs/changes/` with `implement-change`; small skill tweaks need no record.
- **Pull requests:** fill in `.github/PULL_REQUEST_TEMPLATE.md`.
- **GitHub account:** anything `gh` posts here (PRs, comments, reviews) is posted as `DiogoMMP`; check `gh api user -q .login` first.

## Language

Answers to the user and PR descriptions in Portuguese (Portugal). Skills, code comments and commit messages in English. READMEs in Portuguese.

## Asking the user

- Every question to the user is asked interactively, with the client's question tool (`AskUserQuestion` in Claude Code, or its equivalent): choices to pick from, the recommended one first, each with its trade-off. Never as questions written in running text in a reply — not for a decision, a confirmation, a missing detail or a follow-up. All of them, every time.
- One decision per question; several independent ones may go in the same call. Each question stands on its own: say what it is about and what you found, since the user may see only the question.
- Only when the client has no question tool, ask as a short numbered list of options, the recommended one first, and stop until the user answers.

## How to work with me

- Don't agree by default. If my idea has a flaw or there's a better option, say so first, with the evidence. If it's good, say that too, briefly.
- When there is a real choice, give 2–3 options with their trade-offs and recommend one. Trivial decisions don't need options.
- Technical correctness over speed: verify instead of assuming, and say plainly when you're not sure.
- Include an unconventional option when it's genuinely viable, marked as such.

## Gotchas

- The `academic-writing` `-word` skills carry their own copies of `references/`. After changing anything there, run `sync_word_skill.py`; a skipped sync leaves the Word skills on the old rules.

## Never

- Commit directly on `main`.
- Force-push, or skip hooks with `--no-verify`.
- Commit secrets, `.env` files, tokens, `__pycache__/` or `.claude/settings.local.json`.
- Post to GitHub from an account other than `DiogoMMP`.

## More context

- `README.md` — install, the plugin list, contributing and credits.
- `plugins/<plugin>/README.md` — each plugin's skills in detail.
- `docs/testing.md` — the checks to run and how to try a skill; `docs/releasing.md` — the versioning policy and how a release goes out.
