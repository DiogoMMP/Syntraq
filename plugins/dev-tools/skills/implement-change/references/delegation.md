# Delegating and reviewing — Phases 3 and 6

Read by the main agent once the spec is accepted. `implementer.md` is the part written to the implementing agents.

## Models

**Which model does what.** The spec is where the hard thinking happens, so it is written by the strongest model: Phases 0–2 and Phase 6 run in the main session, which should be Opus. The implementers get a spec that leaves nothing to invent (see "§3 leaves nothing to invent" in `spec.md`), and that is what lets a cheaper model build it well. The implementer model is resolved in this order, first match wins:

1. **The user's request** for this run — "implementa com opus", "usa sonnet nos agentes".
2. **The project's conventions file** — a line such as `Agent models (Claude Code): implementer=sonnet` in `AGENTS.md` / `CLAUDE.md`. It is versioned and visible to everyone working on the repo; mark it as Claude Code's, because other agents (Codex, Cursor) do not know these names.
3. **The default: `sonnet`.**

Pass the result as the `model` parameter of every implementer `Agent` call, and say in the gate summary which model will implement and where that choice came from. Do not use the agent's memory as a source: it lives on one machine and nobody else sees it. When the session is not Opus, say so once at the start: the spec is the part that needs it. A client whose agent tool has no `model` parameter runs the implementers on whatever it has; say so.

An implementer that comes back with "the spec is ambiguous" is a spec defect, not a model problem: fix the spec (Phase 3 explains how), never relaunch with a bigger model to paper over it. A bigger model comes in only through the review fix loop (Phase 6), from its fourth round on, and the report says so.

## Phase 3 — Implementation (delegated to a fresh agent)

**You do not implement.** Once the spec is accepted, implement the current **wave** — every PR in §6 whose dependencies are all merged (on the first run, the PRs with no dependencies). Each PR gets **one** agent of its own, launched with the `Agent` tool: `subagent_type: "general-purpose"`, **never `"fork"`** (a fork inherits this conversation, which is exactly what must not happen), and `model` set to the implementer model resolved in "Which model does what" (`sonnet` unless the user or the conventions file says otherwise).

**Where each PR is built.** The first PR of the wave is built in this checkout, on its branch (the spec is already here). Every other PR of the wave gets its own git worktree, outside the repository, on a new branch cut from the freshly fetched base:

```bash
git fetch origin
git worktree add "../<repo>-worktrees/<branch-with-slashes-as-dashes>" -b <branch> origin/<base>
```

Accepting the spec is the consent to create the branches and worktrees its gate summary listed — no others. Launch the agents of a wave **in the same message**, so they run at the same time; a wave with one PR is one agent, in this checkout.

Each agent's prompt is built from only these parts, and nothing else from the chat:

1. The absolute path of the approved spec, `docs/changes/<type>/<PREFIX><NNNN>-<slug>/README.md` **in this checkout**, and the instruction to read it in full first, then the project's conventions file (`CLAUDE.md` / `AGENTS.md` / `CONTRIBUTING.md`) — which outranks the rules below on every technical question. An agent in a worktree reads the spec from that path and never copies it into its worktree: the spec is committed in PR 1 only.
2. **Which PR it implements** — its number from §6 — and the absolute path of its working directory (this checkout or its worktree) and branch. Every command runs there and every file it edits is under it; it checks `git branch --show-current` first, and on a wrong branch it stops and reports, never creates one.
3. **The absolute path of [`implementer.md`](implementer.md)**, beside this file, and the instruction to read it in full, after the spec and before touching any file. Give the path; do not copy its text into the prompt. If the agent says it cannot read it (a permission or a sandbox), send it the whole text, verbatim, and say so in the report. Do not give it this file or `SKILL.md`: they are written to you, and would make it refuse or delegate again.
4. The limits, repeated in the prompt because they hold even if a file is not read: no commit, no push, no PR, no subagents, no edits to the README, nothing outside its PR's phases and its working directory, apart from the records `implementer.md` requires.
5. Before launching, record the baselines for your own Phase 6 check: a hash of the approved README (`git hash-object <README>`) and, for every working directory of the wave, its state (`git status --short --untracked-files=all`) and, for every file already changed or untracked there, its content: its `git hash-object` and a copy of its diff against `HEAD` (the whole file, when untracked) in a temporary folder outside the repository. The delegate's changes to such a file are the difference from that copy, not from `HEAD`.

Do **not** paste your investigation notes, the user's original wording, or "what the user really meant". If the agent comes back saying the spec is ambiguous, that is a defect in the spec: fix the README with the user (back to the gate in Phase 2, then a **new** fresh agent), do not answer the agent from memory.

## Phase 6 — Verify and review the delegates, then report (the main agent again)

Wait until every agent of the wave has finished. Each agent's report is its claim, not proof. Before reporting, check on disk, **in each working directory of the wave** (this checkout and every worktree): its RESULT file exists in the record folder; `git status --short --untracked-files=all` (so new directories are listed file by file), compared with the baseline taken before delegation so pre-existing changes are not blamed on the delegate, matches the "Inventory of changes" in it and shows nothing outside the phases §6 gives that PR apart from the required records; no two working directories of the wave changed the same file; the README's `git hash-object` equals the hash recorded before delegation (not `git diff`, which cannot see an untracked file or the approved version); the index row exists when this PR is one that touches it; RESULT §5 shows the new tests failing before the code and passing after it, for the reason the spec gives; and re-run the project's gate yourself (or at least build and tests) when it is cheap. Anything that does not match goes into the report as a discrepancy — never smooth it over.

**Handle each agent's status first.** `DONE` → review it (below). `DONE_WITH_CONCERNS` → read the concern; a doubt about correctness goes to the reviewers as something to check, a spec defect goes to the user. `NEEDS_CONTEXT` → a defect in the spec: fix the README with the user (back to the gate in Phase 2), then a fresh agent for that PR; never answer from memory. `BLOCKED` → bring it to the user with the output: the plan or the environment has to change, not the model.

### Review each PR, and loop until it is clean

Verifying the files is not reviewing the code, and neither is reading the diff yourself: you wrote the spec, so you would miss what it missed. No diff is too small for this step. For each PR that came back `DONE` or `DONE_WITH_CONCERNS`, run the `code-analyst` skill on **that PR's working directory** (this checkout or its worktree), on its uncommitted changes, new untracked files included, with **the approved spec as the statement of intent**, at medium depth. Its Correctness role checks the diff against the spec — every §3 phase of the PR done, nothing more, nothing less — and its other roles check quality. PRs of the same wave are reviewed in parallel. Each PR's review is its own: never mix two PRs' diffs.

- **Only the delegate's changes are under review.** Pass the analyst the baseline taken before delegation (step 5): in a file unchanged since then (same hash) every change is pre-existing; in a file changed since, only the difference from the saved copy is the delegate's. A finding that lies only in pre-existing changes goes to the report as "already there", never to the fix loop.
- **Without `code-analyst`** (the `git-workflow` plugin is not installed), say so in the report and run one fresh reviewer agent instead, on the model the *Agent models* line gives `reviewer` (default `sonnet`): read-only, given the spec, the PR's working directory and the baseline, asked to read every changed file's diff and on-disk contents and report findings as `file:line` — severity — evidence — under two questions, *does it do what the spec's phases for this PR say, nothing more or less?* and *is it well built?*. Then check each finding yourself before acting on it, as the analyst's refuter would.

- **Clean** (no `blocker` or `major` left after the refuter and your own check) → the PR is done. Its `minor`s go into the report.
- **Findings** → the **fix loop**, at most five rounds per PR. A round is one fix by an implementer plus one review **scoped to the fix**, by the same reviewer as the first review (`code-analyst`, or the fallback reviewer when it is not installed) on that working directory, told which findings to check and that only the fix is new.
  - **Rounds 1–3 — the same implementer.** Send the open findings, verbatim, to the agent that built the PR (`SendMessage` to its id); it still has its context. It fixes, re-runs the gate and the tests that cover the change, adds a "Review round <n>" entry to its RESULT file (findings, what it changed, the commands and their output) and replies with a status line. When the round changed the regression test or the fix it proves, it repeats the three-run proof (Phase 4) and replaces the runs in RESULT §5, so the recorded red run is the final test's. Where the client cannot message a running agent, a fresh one with the spec, the RESULT file and the findings.
  - **Rounds 4–5 — a fresh implementer on `opus`**, with the spec, the RESULT file and the open findings, told: *a previous implementer tried this [n] times; you own it now; the RESULT file says what was tried*. A loop that survives three rounds usually means the implementer cannot see its own problem.
  - **Never fix the code yourself.** Your fixes would skip review, and your context is for coordinating.
  - **At the cap**, decide each finding still open: the reviewer is wrong or it is arguable → keep the code and say why; real but nothing builds on it → record it as known; real and a later PR builds on it → it is a spec defect, take it to the user. Each decision goes into the report and into that PR's RESULT §2 (through the implementer: one message, no code change).
  - **Minors never enter the loop.** They go to the report, and to RESULT §2 through the implementer's next round, or one closing message when there was no round.

After each round, re-check that PR's working directory as above (RESULT present, files inside its phases, README hash unchanged).

### Report

Short and factual:

- **Type and record folder** — feature/bugfix/hotfix, the path, and confirmation that the README and the RESULT file(s) are where they should be.
- **PRs of this wave** — one block per PR: number of the total, the functionality, the model that implemented it, its final status, the review result (clean, or how many fix rounds and what changed; any round on `opus`, with why; the findings decided at the cap), branch, working directory (this checkout or the worktree path), and its **"How to test"** steps so the user can try it on the branch before merging.
- **What was built** — one line per §1 inventory item, closed or not, and which PR closed it.
- **Files changed** — the full list, per PR.
- **Gate** — the commands you ran and their real results, with the baseline.
- **Open items** — everything in RESULT §2 and §4, each with its consequence.
- **Index / ledger** — what you updated.
- **What is still planned** — the PRs of later waves, each with what it waits for (which PR has to be merged first).
- **Next step** — the work is uncommitted: in each working directory, `commit-push` to commit and push, then `create-pr` to open that PR. Do not run them from here. Once a worktree's branch is committed and pushed, remove the worktree (`git worktree remove <path>`, then `git worktree prune`); the branch stays and the PR is unaffected. Never remove a worktree that `git status` shows uncommitted or unpushed work in, and never with `--force`. If the PR needs review fixes later, add a worktree for the same branch again. When the PRs a later wave depends on are merged, run this skill again for that record ("continua o F0007").
