# Rules for writing tests

Read before writing the first test, by `write-tests` (Phases 3 and 4) and by the agents that implement a spec for `implement-change`. The project's conventions file outranks these rules, and for an implementing agent the approved spec decides which tests to write and at which level; these rules say how.

## Before writing

- **Start from a known state.** Run the existing suite first and note the result. Tests that already fail are named in the report and left alone; without this, nobody can tell an old failure from a new one.

## Writing

**Keep the suite proportionate — every test is a recurring CI/CD cost, not a one-off.** More tests isn't automatically better coverage; it's slower pipelines and flakier suites for whoever runs them after you. Concretely:

- **Write the fewest tests that prove the behaviour**, not one per trivial input permutation. A parameterized/table test covering genuinely distinct cases is fine; five near-identical tests exercising the same code path with slightly different numbers is not — collapse them into one.
- **Don't duplicate the same check at both levels.** If a unit test already proves the business logic, the integration test for that same code path only needs to prove the *seam* works (the real query runs, the real route wires up) — it doesn't need to re-walk every branch the unit test already covers.
- **Prefer the cheaper level whenever it can prove the same thing.** Unit tests are faster and run everywhere; reserve integration tests for what only they can prove — an actual SQL dialect quirk, a real serialization boundary, an actual auth middleware — not as a heavier substitute for a unit test. This matters more for integration tests specifically: each one usually spins up a container or a real host, and that cost is paid on every CI run, for as long as the test exists.
- **Each test proves one named behaviour** — an acceptance criterion, a documented rule, a reported bug. Take the expected value from that source, never from what the code happens to return today: a test that copies the current output also copies its bugs. When nothing says what is right, say so instead of guessing.
- **Unit** — isolate the unit under test; mock/stub its dependencies via the project's own mocking pattern; one behaviour per test; cover the happy path, the edge cases, and the error paths — not just the happy path repeated with different data.
- **Integration** — exercise the real wiring through the real entry point (the actual repository against the actual database, the actual HTTP route). **Don't mock away the seam you're supposed to be proving works** — a mocked-out "integration" test is a unit test wearing a costume. Each boundary tested gets at least one normal case and one case of a way it can realistically fail: invalid input, caller not allowed, not found, conflict, dependency down. When none applies, say why.
- **Independent and repeatable** — every test passes alone, in any order and twice in a row: it creates the data it needs, removes or rolls back what it created, and fixes the clock, the random seed and the time zone when the result depends on them. Never hide a flaky test with a `sleep`, a retry or a longer timeout: wait for the condition itself, or fix the cause.
- **For a bug fix specifically**, the new test must **fail against the old code and pass against the fix** — that's what proves the bug is actually fixed, not just no-longer-triggered. Prove it, don't assume it: run the test with the fix (green), undo the fix in the working tree only, run it again (it must fail, and for the reason the bug gives, not a compile error or a missing fixture), restore the fix and run it a third time (green). Report the three runs. When the fix is not in the working tree (already merged), check the red run against the commit before the fix in a temporary worktree instead.
- **Never weaken production code to make a test pass**, and never write a test that encodes a bug as correct behaviour. If writing the test surfaces a real defect outside the agreed scope, stop and report it rather than quietly working around it.
- **Don't manufacture a test for behaviour that isn't there** — a pure passthrough with no logic doesn't need one; say so instead of padding a number.
- Match the surrounding test style — assertion library, naming, fixture/builder patterns — found in the existing tests.

## Running

- **Run the tests you just wrote**, using the project's own test command. Never claim a pass without having actually seen it: every claim in the report names the command, its exit code and the counts it printed, from a run after your last change. "Should pass" or an earlier run is not evidence.
- **See a test fail before trusting it.** A test written before its code and seen to fail for the missing behaviour already has this proof. For code that already exists, take the main behaviour of each target: save a copy of the production file outside the repository, break the code on purpose in the working tree (flip the condition, drop the filter, return a constant), run the test and see it fail for that reason, then put the copy back and check that the file is identical to it (`git diff` does not show a new, untracked file). Run the tests again after restoring. One break per target, not per test. A test that stays green is not testing that behaviour: fix it. A bug fix has it in its red and green runs.
- An unexpected failure means either the test is wrong or the code has a real defect — fix whichever it is, or stop and report if it's outside the agreed scope.
- **Run the broader suite too** when that's cheap enough, to catch a regression the new tests triggered elsewhere. If the full suite is slow, say what you ran vs. what you skipped, and why.
