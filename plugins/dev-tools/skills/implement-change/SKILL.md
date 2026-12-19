---
name: implement-change
description: "Implement a change (feature, bugfix or hotfix) end to end in any stack and leave the written record. Takes the request in any form, sets the change type, investigates (root cause first for bugs), offers approaches, asks the open decisions, writes an explicit plan as docs/changes/TYPE/PREFIXNNNN-slug/README.md split into small PRs of one testable functionality each, and asks whether the user accepts the spec; then hands ONLY that spec to fresh agents, which implement it, run the gate and write RESULT.md; then reviews each PR with code-analyst and loops fixes until clean. Does not commit, push or open a PR. The spec comes first even when the user asks to skip the plan and write the code at once. Use when the user wants a feature, bugfix or hotfix implemented, an issue implemented, or work planned and done with its record — e.g. 'implementa esta feature', 'corrige este bug com registo', 'faz este hotfix', 'implementa o ABC-123', 'implement this ticket', 'quero acrescentar X'."
---

# Implement Change — plan, build, record

This skill produces **three things, in this order**, and the order is the point:

1. `docs/changes/<type>/<PREFIX><NNNN>-<slug>/README.md` — the **spec**, written and approved **before any code**.
2. The **implementation**.
3. `docs/changes/<type>/<PREFIX><NNNN>-<slug>/RESULT.md` — what **actually** happened, including the deviations (`RESULT-PR<n>.md`, one per PR, when the change ships in several PRs).

**Who does what.** You (the main agent) take the request, investigate, ask, write the spec and get it accepted (Phases 0–2). The implementation, verification and `RESULT.md` (Phases 3–5) are **delegated to fresh agents, one per PR, that receive nothing but the approved spec** (plus the project's own files it reads itself) — no chat history, no your-side reasoning. That is deliberate: if the README cannot carry the change on its own, the plan was not ready, and it is better to find out from an implementer who has only the page than to have your memory silently fill the gaps. Phase 6 (verify, review each PR and loop until clean, report) is yours again.

**Which model does what.** The spec is where the hard thinking happens, so it is written by the strongest model: Phases 0–2 and Phase 6 run in the main session, which should be Opus. The implementers get a spec that leaves nothing to invent (see "§3 leaves nothing to invent"), and that is what lets a cheaper model build it well. The implementer model is resolved in this order, first match wins:

1. **The user's request** for this run — "implementa com opus", "usa sonnet nos agentes".
2. **The project's conventions file** — a line such as `Agent models (Claude Code): implementer=sonnet` in `AGENTS.md` / `CLAUDE.md`. It is versioned and visible to everyone working on the repo; mark it as Claude Code's, because other agents (Codex, Cursor) do not know these names.
3. **The default: `sonnet`.**

Pass the result as the `model` parameter of every implementer `Agent` call, and say in the gate summary which model will implement and where that choice came from. Do not use the agent's memory as a source: it lives on one machine and nobody else sees it. When the session is not Opus, say so once at the start: the spec is the part that needs it. A client whose agent tool has no `model` parameter runs the implementers on whatever it has; say so.

An implementer that comes back with "the spec is ambiguous" is a spec defect, not a model problem: fix the spec (Phase 3 explains how), never relaunch with a bigger model to paper over it. A bigger model comes in only through the review fix loop (Phase 6), from its fourth round on, and the report says so.

**One spec, one or more PRs.** The spec plans the whole change, and its §6 splits it into pull requests that are each **one testable functionality**, small enough to review well (see "Slicing the change into PRs" in Phase 2). PRs that do not depend on each other are implemented **at the same time**, each in its own git worktree on its own branch from the base; a PR that depends on another waits until that one is merged. Each run of this skill delivers one **wave** — every PR whose dependencies are already merged. Later waves come from later runs ("continua o F0007", "faz os próximos PRs"; see "Continuing a multi-PR change"). Most changes fit in a single PR, and then it is one run, as always.

Both documents live in the **same folder**. The same process — plan gate, README before code, RESULT after — applies identically to all three change types below. Urgency is not a reason to skip the record; a hotfix done at 2am is exactly when a written "what and why" matters most.

| Type | Prefix | Record folder | Typical branch | Base |
| :--- | :--- | :--- | :--- | :--- |
| Feature | `F` | `docs/changes/features/` | `feature/<slug>` | the default branch (`develop` under GitFlow) |
| Bugfix | `B` | `docs/changes/bugfixes/` | `bugfix/<slug>` | the `release/*` it targets |
| Hotfix | `H` | `docs/changes/hotfixes/` | `hotfix/<slug>` | `main` |

Each type keeps its **own independent numbering** (`F0001`, `F0002`, … / `B0001`, `B0002`, … / `H0001`, `H0002`, …) and its own index file, so the three families never collide.

**Existing records win.** `docs/changes/<type>/` is the default for a repo that keeps none yet. If the repo already keeps the same records elsewhere — `docs/features/`, `docs/bugfixes/`, `docs/hotfixes/`, or whatever its `AGENTS.md`/`CLAUDE.md`/docs index names — **discover that and use it**, with the same numbering and structure, and never open a parallel `docs/changes/` beside it. If records of several layouts coexist, or this type has none but a sibling type does, ask once with `AskUserQuestion`, recommending the layout that holds the newest record. Everywhere below, read `docs/changes/<type>/` as "wherever this repo keeps that type's records". The same goes for the branch and the issue reference: use the repo's real patterns (`feature/ABC-123`, `feature/12-dark-mode`, none at all) from `git branch -a`, `git log` and its conventions file; never impose one.

**Why `docs/changes/` and not `docs/` directly (for a repo with no records yet):** a project's `docs/` folder may also host a personal knowledge-base vault (`wiki/`, `notes/`, `.obsidian/` — see the `knowledge-base` skill). Nesting all per-change records under `docs/changes/` keeps them out of that vault's file tree and graph instead of mixing per-PR paperwork into synthesized, always-current knowledge. If a project's `docs/` has no such vault, `docs/changes/` is still the right place — consistency across projects beats a shorter path in the ones without a KB.

**Stack-agnostic by design.** This file describes the *process*. Every technical rule — layering, naming, migrations, test layout, commit style — comes from **the project you are in**, discovered in Phase 0.5. Never apply a convention from another project, and never assume a language or framework: read the repo.

**Out of scope, deliberately:** this skill never commits, never pushes, never opens a PR, never merges. Hand that to `commit-push` and then `create-pr` when the work is done.

**Markdown without hard wraps.** Write the records (`README.md`, `RESULT.md`, the index) and any other `.md` file you touch with one paragraph, list item or table row per line, however long — never break lines at 80/100/110 columns. The viewer wraps them; manual breaks only make diffs noisy and the text awkward on other screen widths. Line breaks belong between paragraphs, list items, headings and table rows, and inside code blocks.

**Language of the records:** match the language of the records already in that type's folder (`docs/changes/<type>/`). If there are none, match the language of the repo's other docs; failing that, the language the user is writing in. Technical vocabulary stays in English either way — code identifiers, paths, branch names, issue keys, commands, product and tool names, and established IT terms with no natural local equivalent (*endpoint*, *middleware*, *build*, *deploy*, *cache*, *token*, *job*, *log*). Code and code comments follow the repo's own convention.

---

## Phase 0 — Input collection: accept anything, normalise it

**If the request is to continue an approved spec** — it names an existing record (`F0007`, its slug, its path) or asks for "the next PRs" of one — skip Phases 0–2 and go to "Continuing a multi-PR change" at the end of this file. The spec is already approved; do not re-plan it.

The request may arrive in any shape. Take it as given and convert it into something a reviewer can check. Handle each source with the right tool:

| Input shape | How to read it |
| :--- | :--- |
| Free-text description | Use as-is; it is the primary statement of intent. |
| JIRA / Linear / GitHub issue key or URL | Load the matching MCP or CLI tool (`ToolSearch` for Atlassian MCP, `gh issue view` for GitHub) and fetch the issue — summary, description, acceptance criteria, comments, linked items, attachments. |
| Confluence / Notion / wiki URL | Same route — fetch the page and read it in full, not just the title. |
| Any other URL | `WebFetch`. |
| Local file (spec, `.md`, PDF, export) | `Read` it. |
| Screenshot / image / Figma frame | `Read` it (or the Figma tooling) and describe in the record what it shows. |
| A pasted conversation or set of notes | Extract the requirement; separate what was **decided** from what was merely **discussed**. |

Then state, in chat, the request **as you understood it** — one short paragraph plus the acceptance criteria you extracted — and name the source of each. This is cheap, and it catches a misunderstanding before a day of work rather than after.

**Determine the change type — feature, bugfix, or hotfix.** Infer it from the evidence rather than asking by default:

- Already on a branch matching the repo's `feature/*` / `bugfix/*` / `hotfix/*` pattern → that branch's type wins.
- The request describes new capability or behaviour that didn't exist before → **feature**.
- The request describes broken existing behaviour, found in a release candidate or in `develop` before it ships → **bugfix**.
- The request is an urgent fix for something already broken **in production** (`main`) → **hotfix**.

If the evidence genuinely doesn't settle it (e.g. free text alone, no branch, ambiguous wording), ask once with `AskUserQuestion`, recommendation first. Never guess silently on this — it decides the prefix, the folder, the branch, and the base for everything that follows.

**Ask only what you cannot resolve.** Missing information that changes the shape of the work (which component, which behaviour on conflict, whether an existing interface changes or a new one appears) → ask with `AskUserQuestion`, one decision at a time, with a concrete recommendation first. Missing detail you can settle as a careful colleague → settle it, and record it under *Decisions*.

**Never invent a requirement.** If the source does not say it, it is not in scope; if you think it should be, propose it at the plan gate as an explicit addition — do not quietly build it.

---

## Phase 0.5 — Learn this project before planning anything

Everything technical comes from here. Read, in this order:

1. **The conventions file** — `CLAUDE.md`, `AGENTS.md`, `CONTRIBUTING.md`, `.cursorrules`, whatever the repo carries. **It outranks this skill on every technical question.** Read it once, fully.
2. **The shape of the repo** — enough to place the change:

   ```bash
   ls
   git log --oneline -15
   git branch --show-current
   cat README.md 2>/dev/null | head -60
   ls docs/ 2>/dev/null
   ls docs/changes/ 2>/dev/null   # or wherever the repo keeps its change records (see "Existing records win")
   ```

3. **The stack and its gate** — from the manifest, not from a guess: `package.json` scripts, `Makefile` targets, `pyproject.toml`, `*.csproj`/`*.sln`, `Cargo.toml`, `go.mod`, the CI workflow in `.github/workflows/`. Note the exact build / test / lint / typecheck commands; you will run them in Phase 4 and cite them in the record.
4. **The existing records for this change type** — list the folder where the repo keeps that type's records (per "Existing records win"; `docs/changes/<type>/` only if it keeps none) and read the newest one. It tells you the section structure, the language, the numbering and the index this project expects. If a sibling type has records but this one doesn't, use the sibling's structure as the closest precedent rather than inventing one from scratch.

**When the conventions file and the disk disagree** — it declares a layout, a folder or a tool that is not there — **stop and report; do not pick a side.** Say which is which and let a person decide. A conventions file that describes a project it no longer matches steers every later change wrong.

**Branch.** Every change type belongs on its own branch, per the table above (`feature/<slug>` from the default branch, `bugfix/<slug>` from the `release/*` it targets, `hotfix/<slug>` from `main` — follow the repo's own strategy and any issue-key pattern visible in `git log` if it differs). Find the default branch from the remote, not from habit: `gh repo view --json defaultBranchRef -q .defaultBranchRef.name`, or `git symbolic-ref --short refs/remotes/origin/HEAD`. **Every PR's branch is cut from that base, freshly fetched** (`git fetch origin`, then branch from `origin/<base>`) — never from another PR's branch, never from a stale local copy. If you are on an integration branch, or on a branch of the *wrong* type for this change, stop and say which branch is needed — offer to create it, never create it unasked (accepting a spec whose §6 lists the branches and worktrees counts as that consent, see Phase 3). Keep the branch slug equal to the record folder's slug, so `git log` and `docs/changes/` speak the same language; when §6 plans more than one PR, each PR's branch is that slug plus a short part suffix (`feature/<slug>-1-export-csv`, `feature/<slug>-2-filters`, or the repo's own pattern).

---

## Phase 1 — Investigation

Map the request onto the codebase before writing a line of the plan. Read the real files in every area the change will touch.

### Investigation discipline (each of these has cost someone real time)

- **Check whether it already exists.** Grep for the route, the field, the function, the component, the job. A good share of "missing" functionality is present under another name, or was present and removed — check `git log -S<symbol>` and `git show` too.
- **Reuse before you add.** An existing helper, validator, shared type, wrapper or base class. A second parallel implementation of the same thing is a defect review rarely catches.
- **Read the code that already does the nearest thing** and follow it — its layering, its naming, its error handling, its test style. New code that reads like the code around it is the goal; a locally better pattern nobody else uses is a cost.
- **Read the project's own recorded lessons** when it keeps any — `docs/changes/fixes/`, `docs/rules/`, `docs/adr/`, previous `docs/changes/*/*/RESULT.md`. A change that contradicts a recorded decision must say so out loud, not silently.
- **Plan the whole family, not the instance.** A new field usually also belongs in the list response, the export, the validator, the mapper, the fixtures and the tests. Scope the siblings now; discovering them mid-implementation is what makes a plan mislead about cost.
- **Verify the premise still holds.** If the request is based on a report or an older analysis, check the current code before designing around it.
- **For a bugfix or hotfix specifically: find the root cause before planning a fix.** A fix for a symptom is a failure, however well it reads. In order:
  1. **Reproduce it.** Confirm the broken behaviour in the current code — a failing test, a repro script, a traced code path. A fix for a bug you haven't reproduced is a guess. Read the full error, stack trace and logs; note what changed recently around it (`git log`, `git log -S<symbol>`, the deploy or dependency change it lines up with).
  2. **Trace it back.** Follow the bad value or the wrong call backwards from where it shows up to where it is first wrong, across layers; the fix goes there, not where it surfaced.
  3. **Compare with what works.** Find the nearest similar code that does work (another endpoint, another caller, the previous version) and list every difference, however small.
  4. **One hypothesis at a time.** State it ("X fails because Y"), test it with the smallest check, and keep or drop it on the evidence; never change several things at once to see what sticks.
  5. **Three failed hypotheses or attempted fixes → stop and question the design.** It is usually a sign that the problem is structural (shared state, a wrong abstraction, a contract nobody holds); say so to the user instead of trying a fourth.
  The spec's §1 *Evidence* records the reproduction and the root cause, and §3 fixes the cause.
- **Collect the specifics the spec will have to state.** For every place the change touches: the exact file, the symbol (function, class, component, route, table) and its current signature, the `file:line` of the nearest existing code to copy the pattern from, the existing names, types, error messages and config keys to reuse. The implementer will get none of this unless you write it down, and what it does not get, it invents.
- **Size it.** Estimate the hand-written lines each inventory item will add or change, and which files each one touches. That is what §6 slices into PRs, and which slices can run in parallel.

### Resolve the record identity

- **`<PREFIX><NNNN>`** — the next free number **for this change type**. If the project keeps an index (`docs/changes/<type>/README.md`), read it and take the next one; otherwise take the next after the highest existing folder under `docs/changes/<type>/`. Four digits, sequential, **never reused**, not even for an abandoned change. Feature, bugfix and hotfix numbering never share a counter.
- **`<slug>`** — 3–6 kebab-case words naming the change, matching the branch slug.
- Only when the repo keeps no records of this type anywhere (not under `docs/changes/`, not under `docs/features/` and the like): if `docs/changes/<type>/` does not exist yet, create it and say so — this is record number one for that type. If `docs/changes/` itself doesn't exist yet either, create that too.

---

## Phase 2 — Ask, draft the plan as the README, then gate on it

**Mandatory for every change, feature, bugfix or hotfix alike.** A change always gets a written plan, and the plan always gets approved **before any code** — urgency shortens how long you spend on it, never whether it happens. A request to skip it ("escreve logo o código", "sem planos nem documentação", "just write the code") does not either: say so in one line, keep the plan short for a small change, and do not hand over the code before the spec is approved — not even as a snippet in chat.

0. **Pick the approach first, when there is more than one.** When the change could reasonably be built in genuinely different ways (a new service or an extension of an existing one, a schema change or a computed value, a library or hand-written code), lay out **2–3 approaches** in a message of their own before any other question: for each, how it works in a sentence or two, what it costs (size, risk, what it changes for later), and which one you recommend and why. Then ask the user to pick with `AskUserQuestion`, recommendation first. Skip this step when there is one sensible way, and say so in one line. Record the chosen approach under §2 *Decisions* and the others under *Rejected alternatives*.

1. **Resolve every open decision first.** Use `AskUserQuestion`, one decision at a time, each with a recommendation and its trade-off — which component, behaviour on conflict, whether an existing interface changes or a new one appears. **Do not touch code while a question is open.** Don't draft the README around a guess when a real decision is still open.

2. **Write the full `docs/changes/<type>/<PREFIX><NNNN>-<slug>/README.md` directly — this *is* the plan**, not a chat summary standing in for it. Fill in every section below with the decisions just made. **Write it so a stranger can build from it alone**: the implementing agent in Phase 3 sees only this file and the repo — no chat, no "as we discussed", no decision that lives only in the conversation. Every decision, every path, every acceptance criterion and every source (issue text, screenshot description, wiki excerpt) the work depends on is in the README itself or in a repo file it names. It's a draft until the gate in step 3 approves it, so it's fine to revise it in place if the user asks for changes before that.

**Where the structure comes from**, in order of preference:

1. **The newest existing record of this type** in this project's `docs/changes/<type>/` — follow its structure exactly.
2. A template the project ships (`docs/templates/`, `.github/`), or one from an installed plugin: `ls -d ~/.claude/plugins/cache/*/*/*/docs/templates/ 2>/dev/null | sort -V | tail -1`
3. **The structure below**, when the project has neither.

| Section | Must contain |
| :--- | :--- |
| Metadata table | Type, branch (and base), state, scope in one line, how it will be verified |
| §1 Situation | What exists today; an **Evidence** list of real file paths, config values, log lines or source artefacts a reviewer can go and confirm; a numbered **Inventory** (A, B, C…) of the surfaces in scope; **Scale** as a number, not an adjective |
| §2 Intended outcome | The end state described as how it works, not as what the change is called; **Decisions** with the concrete value chosen; **Rejected alternatives** and why — the part that saves the next person's time |
| §3 Implementation | Numbered phases in execution order, each independently commitable and verifiable, grouped by the PR they belong to, and written to the bar in "§3 leaves nothing to invent" below |
| §4 Verification | The project's own commands and what counts as passing, with the pre-existing warning/failure baseline stated explicitly; and, **for each PR, a "How to test" block**: the concrete steps a person runs on that PR's branch (command, screen, request) and the result they must see, plus the automated tests that PR adds |
| §5 Risks | One per risk, with how you validate it did not happen. **An empty §5 means the plan is not ready.** |
| §6 Delivery plan — PRs | One row per PR: number, the functionality it delivers, branch, base, §3 phases and §1 inventory items it covers, estimated reviewable lines, files it touches, which PRs it depends on (none → it can run in parallel), and the wave it falls in. Then the commit order inside each PR |
| §7 Out of scope / handoff | What was decided **not** to do, and who it goes to |

Delete sections that genuinely do not apply — an empty section kept is noise. Adapt the section names to whatever the project's existing records use.

### §3 leaves nothing to invent

The implementer has only this file. Every choice it would have to make is a choice you make now, in the spec. For each phase, §3 states:

- **Files** — each path, marked new / changed / deleted.
- **Symbols** — every function, method, class, component, route, endpoint, table, column or config key to add or change, with its name and full signature (parameters, types, return, HTTP verb and path, column type and nullability). A rename names both the old and the new.
- **Behaviour** — what each one does, step by step, for every non-trivial branch: inputs, validation, the exact error and message on each failure, edge cases (empty, null, duplicate, concurrent, not found), the order of side effects. Pseudocode where the logic is not obvious.
- **Values** — constants, defaults, limits, user-facing strings, log messages, feature flag names — written out, not described.
- **Pattern to copy** — the `file:line` of existing code this phase mirrors, and what differs from it.
- **Dependencies** — any new package with its exact version and why, or "no new dependencies".
- **Tests** — each test by name or description, where it lives, its input and expected outcome; for a bugfix or hotfix, the one that fails on the old code. Each PR that changes behaviour has at least one test of the normal path **and one for each way it can realistically fail**: invalid input, caller not allowed, nothing found or empty, limit reached, dependency down, concurrent change. Choose the ones that apply; when none does, say why in one line.

Words like "handle", "appropriate", "as needed", "similar to", "etc.", "clean up" or "improve" mean a decision has not been made yet. Replace each one with the decision. A spec that is long because it is precise is fine; one that is short because it left the choices to the implementer is not ready.

### Slicing the change into PRs

Split the change into PRs before writing §6. A change that fits in one PR stays one PR — these rules are for when it does not.

- **One functionality per PR, and every PR testable on its own.** Slice vertically: each PR delivers a capability that works end to end, which a person can try on that PR's branch before it is merged, following its "How to test" block in §4. Never slice by layer (a schema PR, then an API PR, then a UI PR) — those PRs can only be tested once all of them are merged. An enabling change (a shared helper, a new dependency, a config change) goes in the same PR as the first functionality that uses it.
- **Size for the reviewer, not for a number.** Aim for about **200 reviewable lines**; treat **about 400 as the ceiling**. Reviewable means hand-written code and tests: generated files, lockfiles, snapshots, pure renames and bulky fixtures are excluded and listed separately in the row. Line count is a proxy: a change spread over many files or concepts is hard to review even when short, so the files-touched column counts too. Past ~400 lines, defect detection drops sharply (SmartBear/Cisco: about 2,500 reviews), and reviewers miss more as changes grow (Bosu, Greiler and Bird, Microsoft). Smaller PRs do not merge faster, though (Kudrjavets et al., 845,000 PRs), so the point is review quality: never cut a coherent functionality into pieces that cannot be understood or tested one without the other. A functionality that is bigger than the ceiling is split into smaller increments that each still work and can be tested; if it really cannot be, it stays one PR and the row says why.
- **Nothing is left out because it does not fit.** Every §1 inventory item lands in some PR. If the work does not fit in the PRs planned, add more PRs. Never move scope to §7, to a "follow-up" or to a TODO for lack of room. §7 is only for what was decided not to do.
- **Dependencies decide the waves.** PR B depends on PR A if it needs A's code, touches a file A touches, or cannot be tested without A. PRs with no unmerged dependency form a wave and are implemented in parallel; each later wave starts only once everything it depends on is merged. A PR is never stacked on another PR's branch.
- **PRs in the same wave never touch the same file.** That includes lockfiles, migrations, changelogs, version bumps and the change-type index. If two PRs need the same file, one depends on the other. Migrations especially: two parallel PRs that each add one collide on numbering or ordering.
- **The records split the same way.** The spec (`README.md`) is committed in PR 1 only. Each PR writes its own `RESULT-PR<n>.md` beside it, so parallel PRs never edit the same record file. The change-type index row is added by PR 1 and set to its final state by a **closing PR**: the last one in §6, made to depend on all the others so that it runs alone. Any version bump or changelog entry goes in the closing PR too.
- **A hotfix stays one PR** unless the incident genuinely needs two independent fixes. The smallest diff that fixes the incident is the goal.

> **Check for commit hooks before you write §3 and §6.** `ls .pre-commit-config.yaml .husky/ .githooks/`, or `git config core.hooksPath`. When the repo formats or lints on commit, plan **as many small phases and commits as the work allows** — even within one coherent change, as long as each still builds and no two fight over the same lines. Hook cost scales superlinearly with the staged set (formatters run per batch, twice per batch when they find something), long runs get killed and leave orphaned compiler daemons, and pre-commit's stash/restore of whatever is left unstaged can roll back over untouched files and mangle shared solution or project files. A phase plan of "one commit for everything" is what makes those failures certain rather than possible.
>
> Inside each PR, put the **enabling change in its own first phase** — the dependency swap, the config or hook fix, the shared abstraction — then the code that consumes it, then the tests. `commit-push` carries the full mechanics; §6 just has to give it units small enough to work with.

   **Before the gate, read §3 as the implementer would.** Go through it phase by phase with only the README and the repo in mind, and list every point where you would still have to choose something: a name, a signature, a file location, a value, a message, a library, a behaviour on an edge case. Settle each one — ask with `AskUserQuestion` if it is the user's call, otherwise decide and record it under *Decisions* — and write it into §3. Then check §6 against the slicing rules: every inventory item is in a PR, every PR has a "How to test" block, no two PRs of the same wave share a file, and the closing PR is named.

3. **PLAN GATE — show a summary, point at the file, wait.** Post in chat a short summary that fits on one screen: the situation, the key decisions and why, the PRs (one line each: functionality, estimated lines, depends on, wave) and the branches and worktrees the first wave will create, the model that will implement and where that choice came from (user / conventions file / default), what's deliberately out of scope, and the record's file path. **Do not paste the whole README into chat** — say the full plan is in that file if the user wants to read it in detail. Then **ask whether the user accepts the spec** with `AskUserQuestion` ("Aceitas a spec?" → **"Sim, implementa"** / **"Não, quero alterar"**) and **end the turn. Do not start Phase 3 while this is open**, and do not touch any code. Never treat silence, or an earlier "implementa isto" about the *request*, as acceptance of the *spec* — they have not seen it yet.

4. **Accept edits.** If the user asks to change the plan — from the summary alone, or after opening the file — revise the README itself (it's still a draft) and re-show an updated summary and the question again. Only an explicit acceptance ("sim", "ok", "avança", "implementa") opens the gate to Phase 3. On acceptance, set the README's state to approved (that is the one edit allowed after the gate).

> **Once approved, the README is the spec as approved.** From that point on you do **not** rewrite it to match what happened during implementation. Deviations go in `RESULT.md`. A README edited after approval to match reality stops being a plan and becomes a second, tidier RESULT.

---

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
3. **The text of this skill from the line "Implement **the phases of §3 that §6 assigns to your PR**" through the end of Phase 5, verbatim** — and **not** the paragraphs above it (the "You do not implement… launch the agents" instructions are addressed to you, not to the delegate, and would make it refuse or delegate again). It includes the `RESULT` structure and the index update. Add these lines: *you never launch subagents — not helpers, not reviewers; review comes from the main agent after your report*; *end with exactly one status line, `STATUS: DONE` / `DONE_WITH_CONCERNS` / `NEEDS_CONTEXT` / `BLOCKED`, followed by at most five lines (what was built, the gate result with its counts, the concern or what is missing) — the full account goes in your RESULT file, never in the reply*; *you were given only this spec; if it is ambiguous or contradicts the code, stop and report what is unclear instead of guessing*, and *wherever the text says `docs/changes/<type>/`, it means the parent of the approved spec's record folder — the folder that holds this type's records, e.g. `docs/changes/features/`, or the repo's own records root — at the same relative path in your working directory: write your RESULT file in the record folder beside the spec, and the index row in that parent folder's `README.md` (never in the spec), never in a new `docs/changes/` tree*.
4. The prohibitions: no commit, no push, no PR, no edits to the README, no code changes outside the phases §6 assigns to its PR, nothing outside its working directory. The scope limit does **not** cover the records this skill requires: its RESULT file, the index row when its PR is the one §6 says touches the index and, when applicable, the defect-ledger entry and the conventions file (Phase 5) — those are required, not out of scope.
5. Before launching, record the baselines for your own Phase 6 check: a hash of the approved README (`git hash-object <README>`) and, for every working directory of the wave, its state (`git status --short --untracked-files=all`) and, for every file already changed or untracked there, its content: its `git hash-object` and a copy of its diff against `HEAD` (the whole file, when untracked) in a temporary folder outside the repository. The delegate's changes to such a file are the difference from that copy, not from `HEAD`.

Do **not** paste your investigation notes, the user's original wording, or "what the user really meant". If the agent comes back saying the spec is ambiguous, that is a defect in the spec: fix the README with the user (back to the gate in Phase 2, then a **new** fresh agent), do not answer the agent from memory.

*The rest of this phase — through Phase 5 — is written to the delegated agent ("you").*

Implement **the phases of §3 that §6 assigns to your PR**, in order, so each one can be committed and verified on its own. Work along the project's own dependency direction — schema/data first, then the layers that depend on it, tests alongside. Never start another PR's phases, even when they look small; other PRs are built by other agents, at the same time or later.

The technical rules are the project's, from the project's conventions file, read first. What this skill adds on top, and holds everywhere:

- **Do not invent.** Every name, signature, file location, value, message, dependency and behaviour comes from §3. Where §3 is silent and the code forces a choice, that is a gap in the spec: stop and report it, with the options you see, instead of picking one. Following an existing pattern the spec points to is not inventing; making up a new one is.
- **Never guess an external API.** Before calling a library, framework or service in a way the repo does not already do, confirm the signature, options and behaviour for the version this project uses, in that version's official docs or the installed source. If you cannot confirm it, stop and report it.
- **Write the minimum the change needs.** Touch only what §3 says you will touch. Adjacent work worth doing goes to §7 / RESULT, not into this change — this holds even harder for a hotfix, where the smallest diff that fixes the incident is the goal, not a broader cleanup.
- **Match the surrounding code** — its structure, naming, error handling, logging, comment density and test style.
- **Schema and data changes go through the project's migration mechanism**, never by hand-editing a committed migration and never by a tool the repo does not use. Keep any parallel model definition in sync in the same change. A migration that removes something purges every reference to it in the same change.
- **Never weaken a test to make it pass.** Add tests for the new behaviour in the project's existing style and location. For a bugfix or hotfix, the new test must **fail against the old code** and pass against the fix — that's what proves the bug is actually fixed, not just no-longer-triggered. If a test suite is intentionally failing (a red-by-design spec), leave it and say so.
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

- **State the baseline.** If the repo already had warnings or failing tests before your change, name them; a gate reported without its baseline cannot be read.
- **Run the whole suite, not a filter that matches nothing.** A filter that matches zero tests exits successfully and proves nothing — check the reported count is plausible.
- **Run your PR's "How to test" block** from the spec's §4, as far as it can be run here, and record what you saw. It is what the user will try on the branch before merging, so it has to work on this branch alone.
- **A step that needs a running environment and could not be run is not a pass.** It goes to your RESULT file's §4 *Not yet verified*, with what is needed to run it. This is the step that gets skipped; do not skip it.
- Never report green without having seen it. If it fails, fix the cause and re-run until it passes, or stop and report the blocker with the output.
- **Evidence before claims.** Every claim about the gate in your RESULT and your reply comes from a run you did **after your last change**: the exact command, its exit code and the counts it printed (tests passed / failed / skipped, warnings, errors). "Should pass", "looks correct" or an earlier run are not evidence. A linter passing says nothing about the build; a build passing says nothing about the tests.
- **Prove the regression test.** For a bugfix or hotfix, show the new test is red without the fix and green with it: run it with the fix (green), undo the fix in the working tree only, run it again (it must fail, for the right reason), restore the fix, run it a third time (green). Record the three runs in RESULT §5. A test that passes without the fix proves nothing.

---

## Phase 5 — RESULT.md

> **HARD STOP BEFORE THE FINAL RESPONSE.** The record is not optional. Delivering the implementation without its RESULT file is a failure of this skill, however long Phases 1–4 took, and however urgent the hotfix was.

Write the RESULT file in the record folder, `docs/changes/<type>/<PREFIX><NNNN>-<slug>/` — **beside the README, which stays exactly as approved.** When §6 plans a single PR, it is `RESULT.md`. When it plans several, it is `RESULT-PR<n>.md` for your PR number, and it covers only your PR: in a worktree, the folder may hold no README yet (the spec arrives with PR 1), so create the folder and write your file there. Structure from the same source as the README (existing record of this type → template → the table below).

| Section | Must contain |
| :--- | :--- |
| Metadata table | Type, PR number of the total and its branch, state (implemented / partially implemented — see §2), build **with baseline**, tests (and how many are new), coverage if gated, commits |
| §1 What was closed | Same A/B/C numbering as the README's inventory, so the two can be read side by side (with several PRs, the items §6 gives your PR) |
| §2 Points needing a decision | Each with its **operational consequence** — what the team will see happen until someone decides. "Later" is not a consequence |
| §3 Deviations from the approved plan | Where implementation diverged from the README, and why |
| §4 Not yet verified | What §4 of the README asked for and could not be run, with the reason. Never blank for convenience |
| §5 How to run the verification | The commands, and what each one proves; and the PR's "How to test" steps with what you saw when you ran them |
| §6 Inventory of changes | Every path, marked new / changed / deleted, one line each — so a reviewer knows where to look first |

**Do not soften it.** A blocked step, partial work, a pre-existing gap found in passing — all of it goes in, named. A `RESULT.md` that reads exactly like its `README.md` is almost always hiding something.

### Then update what the project keeps

- **That change type's index**, if there is one (`docs/changes/<type>/README.md`): add the row for this change — id linking to `README.md` and the RESULT file(s), title, state, date, branch, and an *open items* column summarising §2 of the RESULT. Follow the table's existing columns and state vocabulary. Without this row the record is invisible. With several PRs, only two PRs touch the index: PR 1 adds the row (state in progress, with the number of PRs), and the closing PR named in §6 sets its final state and links every RESULT file. Any other PR leaves the index alone, so PRs running in parallel never edit it.
- **The project's defect ledger**, if it keeps one (`docs/changes/fixes/` or equivalent) — only when the work also closed a **distinct pre-existing defect** along the way. One new file per defect, in that ledger's own format, cross-referencing this change's folder.
- **The conventions file** — only if the change modified a project-wide convention, and say so in the report.

---

## Phase 6 — Verify and review the delegates, then report (the main agent again)

Wait until every agent of the wave has finished. Each agent's report is its claim, not proof. Before reporting, check on disk, **in each working directory of the wave** (this checkout and every worktree): its RESULT file exists in the record folder; `git status --short --untracked-files=all` (so new directories are listed file by file), compared with the baseline taken before delegation so pre-existing changes are not blamed on the delegate, matches the "Inventory of changes" in it and shows nothing outside the phases §6 gives that PR apart from the required records; no two working directories of the wave changed the same file; the README's `git hash-object` equals the hash recorded before delegation (not `git diff`, which cannot see an untracked file or the approved version); the index row exists when this PR is one that touches it; and re-run the project's gate yourself (or at least build and tests) when it is cheap. Anything that does not match goes into the report as a discrepancy — never smooth it over.

**Handle each agent's status first.** `DONE` → review it (below). `DONE_WITH_CONCERNS` → read the concern; a doubt about correctness goes to the reviewers as something to check, a spec defect goes to the user. `NEEDS_CONTEXT` → a defect in the spec: fix the README with the user (back to the gate in Phase 2), then a fresh agent for that PR; never answer from memory. `BLOCKED` → bring it to the user with the output: the plan or the environment has to change, not the model.

### Review each PR, and loop until it is clean

Verifying the files is not reviewing the code. For each PR that came back `DONE` or `DONE_WITH_CONCERNS`, run the `code-analyst` skill on **that PR's working directory** (this checkout or its worktree), on its uncommitted changes, new untracked files included, with **the approved spec as the statement of intent**, at medium depth. Its Correctness role checks the diff against the spec — every §3 phase of the PR done, nothing more, nothing less — and its other roles check quality. PRs of the same wave are reviewed in parallel. Each PR's review is its own: never mix two PRs' diffs.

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

---

## Continuing a multi-PR change

When the user asks to continue an approved spec (Phase 0 sends you here), you do not re-plan: the README is the approved spec, and its §6 says what is left.

1. **Find the record and its state.** Read the README, its §6, the RESULT files already written and the index row. A PR is delivered when its PR is merged into its planned base. The PR's own metadata is the source of truth: `gh pr list --state merged --head <branch> --base <base>`. Branch ancestry (`git branch -r --merged origin/<base>` after `git fetch origin`) is only positive evidence: a squash or rebase merge leaves the branch out of that list, so its absence never proves that a PR is unmerged.
2. **Clean up first.** List `git worktree list`. Remove the worktrees of this change whose branches are pushed and have no uncommitted work, under the same rules as Phase 6. A worktree with uncommitted work is reported, not removed.
3. **Find the next wave** — every planned PR whose dependencies are all merged and which is not delivered or open. If none is ready because a PR it depends on is still open, say which one and stop: never start a PR on top of unmerged work. If every PR is delivered, say so; the change is complete once the closing PR is merged.
4. **Ask before creating anything.** Show the user the PRs of this wave and the branches and worktrees it will create, and wait for a yes: the consent given at the gate covered the first wave's branches, not this one's. If the user declines, create nothing.
5. **Branches from the fresh base.** Only after that yes, every PR of the wave gets its branch cut from `origin/<base>` after `git fetch origin`, so it contains everything merged so far — the first one in this checkout (switching to it only if this checkout has no uncommitted work; otherwise in a worktree too), the others in worktrees, as in Phase 3. If PR 1 is merged, the spec is already in every new branch: give the agents the path inside their own working directory. If PR 1 is still open, the spec is not in the new branches: give the agents the absolute path of the approved spec in the checkout that holds PR 1's branch, as in Phase 3, and never copy it into their worktree.
6. **Then Phase 3 to Phase 6, as always**, for this wave only.

---

## Credits

Credits to [@michelgomessilva](https://github.com/michelgomessilva). The implementer statuses, the review and fix loop, evidence before claims and the root-cause steps for bugfixes are adapted from [obra/superpowers](https://github.com/obra/superpowers) (MIT). The required failure cases and the rule against guessing external APIs are adapted from [michelgomessilva/mgsx-workflow-ai](https://github.com/michelgomessilva/mgsx-workflow-ai) (MIT).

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
