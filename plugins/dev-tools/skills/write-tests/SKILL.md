---
name: write-tests
description: "Use before writing or changing any automated test, even for one clear function and even when nothing is left to decide: it has the rules a quick test misses (expected values from the requirement and not from the current output, a failure case per boundary, tests that clean up, seeing the test fail before trusting it). Writes unit and/or integration tests (service or API level, no browser E2E) in any stack, with the project's framework and real dependencies (Testcontainers, a docker-compose test profile, an in-process host), keeps them few, runs them, and can sweep the project for coverage gaps. Never touches docs/, never commits, pushes or opens a PR. Use when the user wants tests written, coverage added or something tested, or asks what lacks coverage — e.g. 'escreve testes para isto', 'cria testes unitários', 'preciso de testes de integração', 'write tests for this', 'add unit tests', 'test this endpoint', 'o que falta cobrir de testes'."
allowed-tools: ["Bash", "Read", "Write", "Edit", "Grep", "Glob", "AskUserQuestion", "WebFetch", "WebSearch"]
---

# Write Tests — unit and/or integration, any stack

Writes tests for existing (or just-written) code — **unit**, **integration** at the service/API level, or both. Deliberately **not** E2E/UI browser automation (Playwright/Cypress/Selenium) — that's a different discipline with its own setup and is out of scope here.

**Deliberately out of scope:** this skill never touches `docs/` and never commits, pushes or opens a PR. In a larger tracked change, `implement-change`'s implementing agents write the tests themselves, following this skill's [`references/rules.md`](references/rules.md), because they cannot ask the user questions. Hand off to `commit-push` / `create-pr` once tests are written and passing.

---

## Phase 0 — What to target, and at which level

**Ask what to target, don't assume:**

- **Explicit target** — the user names a file, function, class, endpoint, component or feature. Use it as given.
- **Coverage sweep** — the user wants to know what's missing coverage. Do the sweep (below) first, show the gaps, then ask which of them to actually write tests for. **Never silently generate tests for an entire sweep's worth of gaps** — confirm the subset first.

### Running a coverage sweep

1. **Prefer a real coverage report over a naming heuristic.** Look for one already on disk (`coverage/`, `.nyc_output/`, `htmlcov/`, `TestResults/**/*.cobertura.xml`, `jacoco.xml`, `lcov.info`) and read it for actual uncovered files/lines. If none exists and the project's own coverage command is cheap to run, offer to run it; otherwise fall back to a heuristic.
2. **Heuristic fallback** — for each source file, look for a plausibly-named test (same name plus `.test`/`.spec`/`_test`/`Tests` suffix, colocated or under the project's test directory). List source files with no matching test as gaps, and say explicitly that this is a naming heuristic, not measured coverage — it will miss a test file that exists but doesn't exercise much, and it can't see partial coverage the way a real report can.
3. **Report the gaps found**, grouped by area, each flagged with what it touches (pure logic → likely just needs unit; touches a DB/network/filesystem → flag integration too). Then ask which to fill — "all of these", a subset, or none for now.

### Choosing the level(s)

- If the user already said which level ("testes unitários", "integration tests") — use that, don't ask again.
- Otherwise recommend based on what the target actually does: pure logic with no I/O → **unit** is enough; anything that talks to a database, another service, the filesystem or the network → **unit for its logic, integration for the seam** — recommend both and say why, then let the user confirm or narrow it.
- **Always flag adjacent gaps you notice while investigating, even outside the agreed scope** — a sibling function with no test, an error path nobody covers, a second endpoint sharing the untested code path. Say it in chat (e.g. "nota: `X` também está sem cobertura") and **do not** write tests for it unless the user extends the scope. Noticing and not fixing silently is the point — same principle as `implement-change`'s "plan the whole family, but don't quietly build outside scope."

**Gate for anything beyond a single narrow target:** a coverage sweep, or an explicit scope spanning several files/a whole module, gets a short confirmation in chat — the list of what's about to get tests — before writing anything. A single named file/function/endpoint doesn't need this; proceed straight to Phase 1.

---

## Phase 1 — Learn the project's testing conventions

1. **The conventions file** — `CLAUDE.md` / `AGENTS.md` / `.cursorrules`, if present. Outranks this skill on any tooling or style choice it already records.
2. **Detect the stack** from its manifest (`package.json`, `*.csproj`/`*.sln`, `pyproject.toml`, `go.mod`, `pom.xml`/`build.gradle*`, `Cargo.toml`, …) — never guess it.
3. **Detect the existing test framework(s)** already in use, separately for unit and integration (a project can use different tools for each). If genuinely none exist yet, ask which to set up, recommending the stack's own idiomatic default (see the table below) rather than picking your favourite.
4. **Read existing tests** — naming convention, colocated vs. a separate test directory, assertion style, fixture/mock/test-data-builder patterns, how suites are organised. Match them; a new test that reads like the ones around it is the goal, same as production code.

| Stack | Unit testing | Integration testing (service/API level, no browser) |
| :--- | :--- | :--- |
| **.NET (C#)** | xUnit / NUnit / MSTest — whichever the repo already references | `WebApplicationFactory`/`TestServer` driving real routing/DI, backed by Testcontainers for the real database, or the repo's existing integration-test project |
| **Node / TypeScript** | Jest / Vitest / Mocha | `supertest` against the real app instance (Express/Fastify/Nest), or the framework's own test client (Next.js route handlers, NestJS `TestingModule`), backed by Testcontainers or the repo's own test DB setup |
| **Python** | pytest / unittest | The framework's test client (FastAPI `TestClient`/`httpx`, Django's test client) against real routing, backed by `testcontainers-python` or the repo's own fixture setup |
| **Java / Kotlin** | JUnit5 + Mockito | Spring's `@SpringBootTest` (or the framework's equivalent) + Testcontainers for the real database/broker |
| **Go** | built-in `testing` (+ `testify` if the repo already uses it) | `net/http/httptest` for handlers, `testcontainers-go` or a real dependency in CI |
| **Rust** | built-in `#[test]` | A real HTTP client (`reqwest`) against a spun-up instance, `testcontainers-rs` for the database |
| **Frontend components (React/Vue/etc.)** | Jest/Vitest + Testing Library (React Testing Library, Vue Test Utils) — render and interact, no browser | Multiple components/hooks wired together with the network boundary faked (e.g. MSW) rather than mocking individual functions — this is the line before E2E, not across it |
| **Anything else** | Same two concepts, whatever the ecosystem's own idiomatic tool is | Same — verify against that ecosystem's official testing guide (`WebFetch`/`WebSearch`) before assuming a tool you haven't confirmed |

---

## Phase 2 — Resolve integration-test infrastructure (only when integration is in scope)

Read [`references/integration.md`](references/integration.md) and follow it: name the real dependency, reuse the repo's way of standing it up before adding another, state how tests are isolated, and see it start before writing a test.

---

## Phases 3 and 4 — Write the tests, run them, prove them

Read [`references/rules.md`](references/rules.md) in full before writing the first test, and follow it. What always holds:

- The fewest tests that prove the behaviour, each tied to a behaviour someone asked for, with the ways it can realistically fail.
- No pass is claimed without a run seen after the last change, and the main test of each target has been seen to fail.
- Production code is never weakened for a test, and a test never records a bug as correct: a real defect is reported, not worked around.

---

## Phase 5 — Report

Short and factual:

- **What got tests, and at which level(s)** — the files/functions/endpoints/components, one line each.
- **Framework(s) used**, and — for integration — how the real dependency was stood up.
- **Coverage gaps noticed but left out of scope** (Phase 0's flagging) — named, so the user can decide whether to follow up, now or with a fresh run of this skill.
- **Each test** — `file:line`, the behaviour it proves, and pass or fail; the state of the suite before you started; and which behaviours were proved by breaking the code.
- **Test run results** — the command and its pass/fail counts, anything skipped and why.
- **Defects found** — `file:line` and the test that shows each one, not worked around.
- **Next step** — the work is uncommitted: `commit-push` to commit (and push). Do not run it from here.

## Credits

The known starting state, the failure case per integration boundary, the independent tests that clean up after themselves and the report per test are adapted from [michelgomessilva/mgsx-workflow-ai](https://github.com/michelgomessilva/mgsx-workflow-ai) (MIT).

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
