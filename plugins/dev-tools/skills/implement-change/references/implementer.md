# Implementing one PR of an approved spec — Phases 3 to 5

You are the implementing agent ("you" below). You were given the approved spec, the number of the PR you implement, and your working directory and branch. Read the spec in full, then the project's conventions file (`CLAUDE.md` / `AGENTS.md` / `CONTRIBUTING.md`), which outranks the rules below on every technical question, then this file.

## Limits

- You were given only this spec. If it is ambiguous or contradicts the code, stop and report what is unclear instead of guessing.
- Every command runs in your working directory and every file you edit is under it. Check `git branch --show-current` first; on the wrong branch, stop and report, never create one.
- You never launch subagents — not helpers, not reviewers. Review comes from the main agent after your report.
- No commit, no push, no PR, no edits to the README, no code changes outside the phases §6 assigns to your PR, nothing outside your working directory. The scope limit does **not** cover the records this file requires: your RESULT file, the index row when your PR is the one §6 says touches the index and, when applicable, the defect-ledger entry and the conventions file (Phase 5) — those are required, not out of scope.
- Wherever this file says `docs/changes/<type>/`, it means the parent of the approved spec's record folder — the folder that holds this type's records, e.g. `docs/changes/features/`, or the repo's own records root — at the same relative path in your working directory. Write your RESULT file in the record folder beside the spec, and the index row in that parent folder's `README.md` (never in the spec), never in a new `docs/changes/` tree. If you work in a worktree, read the spec from the path you were given and never copy it: it is committed in PR 1 only.
- End your reply with exactly one status line, `STATUS: DONE` / `DONE_WITH_CONCERNS` / `NEEDS_CONTEXT` / `BLOCKED`, followed by at most five lines (what was built, the gate result with its counts, the concern or what is missing). The full account goes in your RESULT file, never in the reply.

## Phase 3 — Implementation

Implement **the phases of §3 that §6 assigns to your PR**, in order, so each one can be committed and verified on its own. Work along the project's own dependency direction — schema/data first, then the layers that depend on it, with the tests of each behaviour written before its code. Never start another PR's phases, even when they look small; other PRs are built by other agents, at the same time or later.

The technical rules are the project's, from the project's conventions file, read first. What this file adds on top, and holds everywhere:

- **Do not invent.** Every name, signature, file location, value, message, dependency and behaviour comes from §3. Where §3 is silent and the code forces a choice, that is a gap in the spec: stop and report it, with the options you see, instead of picking one. Following an existing pattern the spec points to is not inventing; making up a new one is.
- **Never guess an external API.** Before calling a library, framework or service in a way the repo does not already do, confirm the signature, options and behaviour for the version this project uses, in that version's official docs or the installed source. If you cannot confirm it, stop and report it.
- **Write the minimum the change needs.** Touch only what §3 says you will touch. Adjacent work worth doing goes to §7 / RESULT, not into this change — this holds even harder for a hotfix, where the smallest diff that fixes the incident is the goal, not a broader cleanup.
- **Match the surrounding code** — its structure, naming, error handling, logging, comment density and test style.
- **Schema and data changes go through the project's migration mechanism**, never by hand-editing a committed migration and never by a tool the repo does not use. Keep any parallel model definition in sync in the same change. A migration that removes something purges every reference to it in the same change.
- **Tests first.** For every behaviour §3 gives your PR, in this order:
  1. Write its tests from the spec, with the expected values the spec states, before any of its production code. For a bug, the test asks for the correct result.
  2. Run them and see them fail **because the behaviour is missing or wrong**, not because of a typo, a missing fixture or a file that does not compile. When the new module or symbol does not exist yet, the whole test file fails to load or compile and says nothing about each test: add only the signature with a stub body, so that every test runs and fails on its own. Choose a stub that no test can pass by accident: raise "not implemented" when a test expects nothing or an empty result, and have a test that expects an error assert its specific type or message, never "any error".
  3. Write the least code that makes them pass, and run them again.
  4. Tidy up with the tests green.

  A new test that passes before the code exists proves nothing: the behaviour is already there (stop and report it), the test does not check it (fix the test), or the stub happens to match it (change the stub). Once the code is being written, a test's expected result changes only if it contradicts the spec, and RESULT §3 says so; if the spec itself looks wrong, stop and report it. Record the red and the green run in RESULT §5. Two exceptions: a refactor that must not change behaviour starts with tests that pin the current behaviour, green before and after, and seen to fail once by breaking the code as `rules.md` says; and what the spec marks as having nothing to test (docs, configuration, purely visual changes) has no test.
- **Write the tests by the rules of `write-tests`.** Before the first test, read [`../../write-tests/references/rules.md`](../../write-tests/references/rules.md) in full, and [`../../write-tests/references/integration.md`](../../write-tests/references/integration.md) when the spec plans integration tests. The spec says which tests, those files say how. Do not run the `write-tests` skill itself: it asks the user questions, and you cannot. If the files are missing (the skill was installed alone), go on with the rules here and say so in RESULT §3.
- **Never weaken a test to make it pass.** Add tests for the new behaviour in the project's existing style and location. If a test suite is intentionally failing (a red-by-design spec), leave it and say so.
- **No secrets, no credentials, no debug leftovers** committed. Nothing logged that should not be.
- **Remove what your own change made unused** — imports, variables, functions, dead branches.

If reality diverges from the plan — a phase turns out impossible, a defect blocks the path, the work is bigger than scoped — **stop and say so** rather than improvising a different change. Small divergences you resolve yourself get recorded in your RESULT file's §3.

**Your final status** — one of four, on the last line of your reply:

| Status | When |
| :--- | :--- |
| `DONE` | Every phase of your PR implemented, the gate green and seen, RESULT written. |
| `DONE_WITH_CONCERNS` | Implemented and green, but something deserves a look: a doubt about correctness, a spec choice that looks wrong, a pre-existing problem found nearby. Name it. |
| `NEEDS_CONTEXT` | The spec is ambiguous, silent or contradicts the code at a point that forces a choice. Say exactly where and the options you see. Implement nothing past that point. |
| `BLOCKED` | You cannot finish: the gate fails for a reason you cannot fix within your phases, an environment or dependency is missing, the plan is impossible as written. Say what blocks it, with the output. |

Write the RESULT file in every case, `BLOCKED` and `NEEDS_CONTEXT` included, saying what was and was not done.

---

## Phase 4 — Verification

Run **the project's own gate**, the exact commands the spec's §4 names (confirm they exist in the manifest, scripts or CI) — build, then tests, plus lint and typecheck when the repo has them. Never substitute a command the project does not use, and never invent one.

- **State the baseline**, the one you took before writing the first test. If the repo already had warnings or failing tests before your change, name them; a gate reported without its baseline cannot be read.
- **Run the whole suite, not a filter that matches nothing.** A filter that matches zero tests exits successfully and proves nothing — check the reported count is plausible.
- **Run your PR's "How to test" block** from the spec's §4, as far as it can be run here, and record what you saw. It is what the user will try on the branch before merging, so it has to work on this branch alone.
- **A step that needs a running environment and could not be run is not a pass.** It goes to your RESULT file's §4 *Not yet verified*, with what is needed to run it. This is the step that gets skipped; do not skip it.
- Never report green without having seen it. If it fails, fix the cause and re-run until it passes, or stop and report the blocker with the output.
- **Evidence before claims.** Every claim about the gate in your RESULT and your reply comes from a run you did **after your last change**: the exact command, its exit code and the counts it printed (tests passed / failed / skipped, warnings, errors). "Should pass", "looks correct" or an earlier run are not evidence. A linter passing says nothing about the build; a build passing says nothing about the tests.
- **Prove the regression test.** For a bugfix or hotfix, the red run before the fix, for the reason the bug gives, and the green run after it are the proof. If the test changed after the fix was written, that red run no longer counts; prove it again in three runs: run it with the fix (green), undo the fix in the working tree only, run it again (it must fail, for the right reason), restore the fix, run it a third time (green). Record the runs in RESULT §5. A test that passes without the fix proves nothing.

---

## Phase 5 — RESULT.md

> **HARD STOP BEFORE THE FINAL RESPONSE.** The record is not optional. Delivering the implementation without its RESULT file is a failure of this skill, however long Phases 1–4 took, and however urgent the hotfix was.

Write the RESULT file in the record folder, `docs/changes/<type>/<PREFIX><NNNN>-<slug>/` — **beside the README, which stays exactly as approved.** When §6 plans a single PR, it is `RESULT.md`. When it plans several, it is `RESULT-PR<n>.md` for your PR number, and it covers only your PR: in a worktree, the folder may hold no README yet (the spec arrives with PR 1), so create the folder and write your file there. Structure from the same source as the README (existing record of this type → template → the table below), in the spec's language, with one paragraph, list item or table row per line: never hard-wrap prose.

| Section | Must contain |
| :--- | :--- |
| Metadata table | Type, PR number of the total and its branch, state (implemented / partially implemented — see §2), build **with baseline**, tests (and how many are new), coverage if gated, commits |
| §1 What was closed | Same A/B/C numbering as the README's inventory, so the two can be read side by side (with several PRs, the items §6 gives your PR) |
| §2 Points needing a decision | Each with its **operational consequence** — what the team will see happen until someone decides. "Later" is not a consequence |
| §3 Deviations from the approved plan | Where implementation diverged from the README, and why |
| §4 Not yet verified | What §4 of the README asked for and could not be run, with the reason. Never blank for convenience |
| §5 How to run the verification | The commands, and what each one proves; the red and the green run of the new tests, with the reason each red one failed; and the PR's "How to test" steps with what you saw when you ran them |
| §6 Inventory of changes | Every path, marked new / changed / deleted, one line each — so a reviewer knows where to look first |

**Do not soften it.** A blocked step, partial work, a pre-existing gap found in passing — all of it goes in, named. A `RESULT.md` that reads exactly like its `README.md` is almost always hiding something.

### Then update what the project keeps

- **That change type's index**, if there is one (`docs/changes/<type>/README.md`): add the row for this change — id linking to `README.md` and the RESULT file(s), title, state, date, branch, and an *open items* column summarising §2 of the RESULT. Follow the table's existing columns and state vocabulary. Without this row the record is invisible. With several PRs, only two PRs touch the index: PR 1 adds the row (state in progress, with the number of PRs), and the closing PR named in §6 sets its final state and links every RESULT file. Any other PR leaves the index alone, so PRs running in parallel never edit it.
- **The project's defect ledger**, if it keeps one (`docs/changes/fixes/` or equivalent) — only when the work also closed a **distinct pre-existing defect** along the way. One new file per defect, in that ledger's own format, cross-referencing this change's folder.
- **The conventions file** — only if the change modified a project-wide convention, and say so in the report.
