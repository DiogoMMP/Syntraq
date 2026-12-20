# Writing the spec — Phase 2

Read by the main agent before drafting the README. It says what the spec must contain, to what level of detail, and when and how the change is split into PRs and branches.

## Structure

**Where the structure comes from**, in order of preference:

1. **The newest existing record of this type** in this project's `docs/changes/<type>/` — follow its structure exactly, and when it has no place for the acceptance criteria and the security part of §2 below, put them with the intended outcome.
2. A template the project ships (`docs/templates/`, `.github/`), or one from an installed plugin: `ls -d ~/.claude/plugins/cache/*/*/*/docs/templates/ 2>/dev/null | sort -V | tail -1`
3. **The structure below**, when the project has neither.

| Section | Must contain |
| :--- | :--- |
| Metadata table | Type, branch (and base), state, scope in one line, how it will be verified |
| §1 Situation | What exists today; an **Evidence** list of real file paths, config values, log lines or source artefacts a reviewer can go and confirm; a numbered **Inventory** (A, B, C…) of the surfaces in scope; **Scale** as a number, not an adjective |
| §2 Intended outcome | The end state described as how it works, not as what the change is called; **Acceptance criteria**, numbered (AC1, AC2…), each one a situation and its expected result, the normal case and the ways it must fail or refuse, with a number when the user asked for a speed, a limit or a volume; **Security**, when the change touches an entry point, user input, permissions or someone's data: who may do it and where that is checked, whose data it can reach, what input is refused, what must never reach a log or an error message; **Decisions** with the concrete value chosen; **Rejected alternatives** and why — the part that saves the next person's time |
| §3 Implementation | Numbered phases in execution order, each independently commitable and verifiable, grouped by the PR they belong to, and written to the bar in "§3 leaves nothing to invent" below |
| §4 Verification | The project's own commands and what counts as passing, with the pre-existing warning/failure baseline stated explicitly; and, **for each PR, a "How to test" block**: the concrete steps a person runs on that PR's branch (command, screen, request) and the result they must see, plus the automated tests that PR adds |
| §5 Risks | One per risk, with how you validate it did not happen. **An empty §5 means the plan is not ready.** |
| §6 Delivery plan — PRs | One row per PR (a single row by default): number, the functionality it delivers, branch, base, §3 phases and §1 inventory items it covers, estimated lines (information only), files it touches, which PRs it depends on (none → it can run in parallel), and the wave it falls in. Then the commit order inside each PR |
| §7 Out of scope / handoff | What was decided **not** to do, and who it goes to |

Delete sections that genuinely do not apply — an empty section kept is noise. Adapt the section names to whatever the project's existing records use.

## §3 leaves nothing to invent

The implementer has only this file. Every choice it would have to make is a choice you make now, in the spec. For each phase, §3 states:

- **Files** — each path, marked new / changed / deleted.
- **Symbols** — every function, method, class, component, route, endpoint, table, column or config key to add or change, with its name and full signature (parameters, types, return, HTTP verb and path, column type and nullability). A rename names both the old and the new.
- **Behaviour** — what each one does, step by step, for every non-trivial branch: inputs, validation, the exact error and message on each failure, edge cases (empty, null, duplicate, concurrent, not found), the order of side effects. Pseudocode where the logic is not obvious.
- **Values** — constants, defaults, limits, user-facing strings, log messages, feature flag names — written out, not described.
- **Pattern to copy** — the `file:line` of existing code this phase mirrors, and what differs from it.
- **Dependencies** — any new package with its exact version and why, or "no new dependencies".
- **Tests, before the code** — they are written first and seen to fail, so they come first in each phase. Derive them from the acceptance criteria of §2, not from the planned code: every criterion has at least one test, which names it (AC1), and so does each refusal under *Security*, and for a bug the test states the correct result the user wants. A phase with nothing to test (docs, configuration, purely visual) says so; tests the user said not to write are recorded under *Decisions*. For a refactor, the criteria are the behaviours that must not change, with tests that pin them. For each test: its name or description, where it lives, its level (unit or integration), its input and expected outcome; for an integration test, also the real dependency, how it is started and how tests are isolated, decided with [`../../write-tests/references/integration.md`](../../write-tests/references/integration.md); for a bugfix or hotfix, the one that fails on the old code. Each PR that changes behaviour has at least one test of the normal path **and one for each way it can realistically fail**: invalid input, caller not allowed, nothing found or empty, limit reached, dependency down, concurrent change. Choose the ones that apply; when none does, say why in one line.

Words like "handle", "appropriate", "as needed", "similar to", "etc.", "clean up" or "improve" mean a decision has not been made yet. Replace each one with the decision. A spec that is long because it is precise is fine; one that is short because it left the choices to the implementer is not ready.

## One PR, or several

**One PR is the default.** Splitting has a cost: branches, worktrees, records and merges to wait for, and parts that have to fit together at the end. Never split because of the number of lines or files, and never to fill a size target.

**Offer a split only when all of this is true:**

- the change holds two or more functionalities that are each useful and can be tried by a person **without the others**;
- each one can be merged alone and leave the project working;
- there is a real gain: one can ship before the other, they are reviewed by different people, or one is risky and should be easy to revert alone.

**The user decides.** Ask with `AskUserQuestion` before drafting §6: **one PR** or **the split you propose**, naming what each PR would deliver, with your recommendation first and the reason. Say the estimated size as information. When the user already said how they want it, follow that without asking. Record the choice under *Decisions*. A hotfix is always one PR, unless the incident needs two independent fixes.

**Every §1 inventory item lands in a PR.** Never move scope to §7, to a "follow-up" or to a TODO for lack of room. §7 is only for what was decided not to do.

### When the user chose several PRs

- **Slice by functionality, never by layer.** Each PR works end to end and a person can try it on its branch before it is merged, following its "How to test" block in §4. A schema PR, then an API PR, then a UI PR can only be tested once all of them are merged. An enabling change (a shared helper, a new dependency, a config change) goes in the same PR as the first functionality that uses it.
- **Dependencies decide the waves.** PR B depends on PR A if it needs A's code, touches a file A touches, or cannot be tested without A. PRs with no unmerged dependency form a wave and are implemented in parallel; each later wave starts only once everything it depends on is merged. A PR is never stacked on another PR's branch.
- **PRs in the same wave never touch the same file.** That includes lockfiles, migrations, changelogs, version bumps and the change-type index. If two PRs need the same file, one depends on the other. Migrations especially: two parallel PRs that each add one collide on numbering or ordering.
- **The records split the same way.** The spec (`README.md`) is committed in PR 1 only. Each PR writes its own `RESULT-PR<n>.md` beside it, so parallel PRs never edit the same record file. The change-type index row is added by PR 1 and set to its final state by a **closing PR**: the last functional PR in §6, made to depend on all the others so that it runs alone. Any version bump or changelog entry goes in the closing PR too. So a split in two is built one after the other: put first the one that has to ship first, and say so when you ask.

### Phases and commits inside a PR

In a large PR, the order of the phases and one commit per phase are what keep the review readable.

> **Check for commit hooks before you write §3 and §6.** `ls .pre-commit-config.yaml .husky/ .githooks/`, or `git config core.hooksPath`. When the repo formats or lints on commit, plan **as many small phases and commits as the work allows** — even within one coherent change, as long as each still builds and no two fight over the same lines. Hook cost scales superlinearly with the staged set (formatters run per batch, twice per batch when they find something), long runs get killed and leave orphaned compiler daemons, and pre-commit's stash/restore of whatever is left unstaged can roll back over untouched files and mangle shared solution or project files. A phase plan of "one commit for everything" is what makes those failures certain rather than possible.
>
> Inside each PR, put the **enabling change in its own first phase** — the dependency swap, the config or hook fix, the shared abstraction — then the tests of the behaviour, then the code that makes them pass. Tests and code of one behaviour go in the same commit, so no commit is left failing. `commit-push` carries the full mechanics; §6 just has to give it units small enough to work with.

## Before the gate

**Before the gate, read §3 as the implementer would.** Go through it phase by phase with only the README and the repo in mind, and list every point where you would still have to choose something: a name, a signature, a file location, a value, a message, a library, a behaviour on an edge case. Settle each one — ask with `AskUserQuestion` if it is the user's call, otherwise decide and record it under *Decisions* — and write it into §3. Then check §6: every inventory item is in a PR, every acceptance criterion has a test and every PR has a "How to test" block. With several PRs, also that the user chose the split, that no two PRs of the same wave share a file, and that the closing PR is named.

## Branches

**Branch.** Every change type belongs on its own branch, per the table in `SKILL.md` (`feature/<slug>` from the default branch, `bugfix/<slug>` from the `release/*` it targets, `hotfix/<slug>` from `main` — follow the repo's own strategy and any issue-key pattern visible in `git log` if it differs). Find the default branch from the remote, not from habit: `gh repo view --json defaultBranchRef -q .defaultBranchRef.name`, or `git symbolic-ref --short refs/remotes/origin/HEAD`. **Every PR's branch is cut from that base, freshly fetched** (`git fetch origin`, then branch from `origin/<base>`) — never from another PR's branch, never from a stale local copy. Keep the branch slug equal to the record folder's slug, so `git log` and `docs/changes/` speak the same language; when §6 plans more than one PR, each PR's branch is that slug plus a short part suffix (`feature/<slug>-1-export-csv`, `feature/<slug>-2-filters`, or the repo's own pattern).

## Writing the records

**Markdown without hard wraps.** Write the records (`README.md`, `RESULT.md`, the index) and any other `.md` file you touch with one paragraph, list item or table row per line, however long — never break lines at 80/100/110 columns. The viewer wraps them; manual breaks only make diffs noisy and the text awkward on other screen widths. Line breaks belong between paragraphs, list items, headings and table rows, and inside code blocks.

**Language of the records:** match the language of the records already in that type's folder (`docs/changes/<type>/`). If there are none, match the language of the repo's other docs; failing that, the language the user is writing in. Technical vocabulary stays in English either way — code identifiers, paths, branch names, issue keys, commands, product and tool names, and established IT terms with no natural local equivalent (*endpoint*, *middleware*, *build*, *deploy*, *cache*, *token*, *job*, *log*). Code and code comments follow the repo's own convention.

## Why `docs/changes/`

**Why `docs/changes/` and not `docs/` directly (for a repo with no records yet):** a project's `docs/` folder may also host a personal knowledge-base vault (`wiki/`, `notes/`, `.obsidian/` — see the `knowledge-base` skill). Nesting all per-change records under `docs/changes/` keeps them out of that vault's file tree and graph instead of mixing per-PR paperwork into synthesized, always-current knowledge. If a project's `docs/` has no such vault, `docs/changes/` is still the right place — consistency across projects beats a shorter path in the ones without a KB.
