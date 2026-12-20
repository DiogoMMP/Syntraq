# Integration-test infrastructure

Read when integration tests are in scope: by `write-tests` in its Phase 2, by `implement-change` when its spec plans integration tests, and by the agent that implements them. An implementing agent follows what its spec decided here and never asks the user: where the spec is silent, it stops and reports.

1. **Identify exactly what real dependency is involved** — a specific database, an external HTTP service, a queue/broker, the filesystem. Don't generalize "it needs infrastructure" — name it.
2. **Decide how to stand it up**, preferring what the repo already has over introducing a second pattern:
   - An **existing docker-compose test/CI profile** or existing integration-test project → reuse it.
   - **Testcontainers** (available for .NET, Java, Node, Python, Go and most other stacks) when Docker is available and there's no existing pattern — spins up the real engine, not a substitute.
   - An **in-process test host** (`WebApplicationFactory`, Spring's `@SpringBootTest`, a Node app instance passed straight to `supertest`) to hit real routing/DI without a deployed server.
   - An **in-memory fake** (e.g. SQLite in place of Postgres) only when a real instance is genuinely impractical — and say so explicitly, naming the fidelity gap (a fake won't catch an engine-specific query bug).
   - **Ask** (an implementing agent stops and reports instead) when the repo shows no existing pattern and more than one option is reasonable — same "ask, don't assume" rule as everywhere else in this plugin.
3. **State the isolation strategy** — transaction rollback per test, a fresh container per suite, seed data reset between tests — so runs don't leak state into each other. Say which one and why.
4. **Bring it up once before writing a test** — start the container, the profile or the host and run one existing integration test, or one trivial query or request when there is none. An environment that does not start is reported now, with the output, not discovered after the tests are written.
