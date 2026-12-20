# Review checklists by language and file kind

Read by `code-analyst` (Step 1, item 7). Each agent gets *All code* plus the sections for the files it reviews, and uses the items that belong to its role. These are prompts for where defects usually hide, not findings: an item becomes a finding only when the diff actually does it, with the line and the trigger. The project's own review rules and conventions win wherever they differ.

## All code

- Null, empty and missing values on every new input path; default values that hide an error.
- Error paths: errors swallowed, logged and ignored, or turned into a success; partial work left behind on failure (no rollback, no cleanup).
- Boundaries: off-by-one, inclusive/exclusive ranges, empty collections, first/last element, integer overflow, division by zero.
- Concurrency: shared mutable state without a lock, check-then-act races, non-atomic read-modify-write, work started and never awaited or joined.
- Resources: files, connections, streams, timers and subscriptions opened without a guaranteed close.
- Time: time zones, DST, `now()` called twice, local time stored where UTC is meant, timeouts missing on network calls.
- Untrusted input reaching a query, a shell, a path, a template, a redirect, a deserialiser or a log, without validation or encoding.
- Data isolation: a read, write or bulk operation on data that belongs to a user, customer or tenant without the owner filter or permission check, or on a path that skips the layer that normally applies it (raw SQL, admin or background code, a join that drops the scope). Reference data shared by everyone and deliberate admin access are not findings.
- Secrets, tokens or personal data in code, config, logs, error messages or test fixtures.
- Changed public contracts (signatures, response shapes, event payloads, config keys) with callers or consumers not updated.
- Performance: queries or network calls inside loops (N+1), unbounded collections or pagination, work repeated per item that could run once.
- Dead code, unused imports and variables the change created; commented-out code; debug output left in.

## Java / Kotlin

- `NullPointerException`: unchecked return of `Map.get`, `Optional.get()` without a check, Kotlin `!!`, platform types from Java returned as non-null.
- `equals` without `hashCode` (or the reverse); mutable fields used in `hashCode`; `==` on boxed numbers or strings in Java.
- Thread safety: `HashMap`/`ArrayList`/`SimpleDateFormat` shared across threads, double-checked locking without `volatile`, `synchronized` on a non-final or public object.
- Resources not in try-with-resources / `use {}`; streams, `ResultSet`, `HttpClient` responses left open.
- Exceptions: catching `Exception`/`Throwable` and continuing, `InterruptedException` swallowed without restoring the interrupt flag, checked exceptions wrapped and lost.
- Spring and friends: `@Transactional` on private methods or self-invocation (does nothing), lazy loading outside a transaction, field injection where the project uses constructors.
- Coroutines: `GlobalScope`, blocking calls on `Dispatchers.Main`/`Default`, cancellation swallowed by `catch (e: Exception)`.
- JPA/SQL built with string concatenation; `@Query` with concatenated parameters.

## C# / .NET

- Nullable reference warnings suppressed with `!`; `FirstOrDefault()` used without a null check.
- `async void` outside event handlers; `.Result` / `.Wait()` on tasks (deadlocks); `ConfigureAwait` inconsistent with the project; missing `CancellationToken` propagation.
- `IDisposable` not disposed (`using` missing): `HttpClient` created per call, `DbContext` held too long or shared across threads.
- EF Core: queries inside loops, `ToList()` before filtering, tracking queries on read-only paths, migrations edited after being applied, raw SQL with interpolation instead of parameters (`FromSqlRaw` with `$""`).
- Dependency injection lifetimes: a scoped service captured by a singleton.
- Exceptions used for control flow; `catch (Exception)` that hides failures; `throw ex;` losing the stack trace.
- `DateTime.Now` where `UtcNow` or an injected clock is the convention.

## TypeScript / JavaScript (Node and shared code)

- `any`, `as` casts and non-null assertions (`!`) that hide a real `undefined`; optional chaining that silently turns an error into `undefined`.
- Promises not awaited or not returned; `forEach` with an `async` callback; unhandled rejections; `Promise.all` where one failure should not cancel the rest.
- `==` vs `===`; truthiness checks that reject `0` or `""` as valid values.
- Mutation of arguments, shared objects or state that should be immutable.
- Injection: `child_process.exec` with interpolated input, `eval`/`new Function`, unsanitised paths in `fs`, prototype pollution through object merges of user input.
- Dates: `new Date(string)` parsing differences, months starting at 0, time zones.
- Dependencies: new packages that duplicate one already used, or that are unmaintained or oddly named (typosquatting).

## Frontend (React, Vue, Angular, HTML, CSS)

- XSS: `dangerouslySetInnerHTML`, `v-html`, `innerHTML`, `bypassSecurityTrust*`, URLs from user input in `href`/`src` (`javascript:`).
- React: missing or wrong `useEffect`/`useMemo`/`useCallback` dependencies, state updated after unmount, effects without cleanup, keys that are array indexes on reorderable lists, derived state copied into state.
- Loading, empty and error states missing for new data fetching; double submits; race between two requests updating the same state.
- Accessibility: images without `alt`, buttons that are `div`s, inputs without labels, focus lost after an action, colour as the only signal.
- Secrets or internal URLs shipped in the client bundle; tokens in `localStorage` where the project uses cookies.
- CSS: global selectors that leak, fixed sizes that break on small screens, `z-index` escalations.

## Python

- Mutable default arguments; late-binding closures in loops.
- `None` handling on dict `.get`, regex matches and optional returns; bare `except:` or `except Exception: pass`.
- Resources outside `with`; files opened without an encoding.
- Injection: SQL built with f-strings or `%`, `subprocess` with `shell=True` and interpolated input, `pickle`/`yaml.load` on untrusted data, `eval`/`exec`, path joins with user input.
- Async: blocking calls (`requests`, `time.sleep`, file I/O) inside `async def`; coroutines never awaited.
- Django/Flask/FastAPI: queries in loops (`select_related`/`prefetch_related` missing), `csrf_exempt`, missing permission checks on new views, raw SQL, `DEBUG` or secrets in settings.
- Integer vs float division, `datetime.now()` without a time zone where aware datetimes are used.

## Go

- Errors ignored (`_ =`), shadowed with `:=` in an inner scope, or wrapped without `%w`.
- Nil maps written to, nil pointer dereference on returned structs, nil interface vs typed nil.
- Goroutine leaks: no cancellation, unbuffered channels nobody reads, `context` not passed down.
- Data races: maps shared between goroutines without a lock, loop variable captured by goroutines (Go < 1.22).
- `defer` inside loops; `defer resp.Body.Close()` before the error check.
- SQL with `fmt.Sprintf`; `exec.Command` with a shell and interpolated input.

## Rust

- `unwrap()`/`expect()` on values that can fail at runtime in non-test code; `panic!` in library code.
- `unsafe` blocks: the invariant they rely on stated and actually held.
- Integer overflow in release builds (wrapping), `as` casts that truncate.
- Blocking calls in async code; holding a `Mutex` guard across `.await`.
- `clone()` added to silence the borrow checker where a reference would do, on hot paths.

## C / C++

- Buffer overflows: `strcpy`, `sprintf`, `gets`, unchecked lengths, off-by-one on terminators.
- Memory: use after free, double free, leaks on early return, ownership unclear between raw pointers; prefer the project's smart-pointer convention.
- Uninitialised variables and members; signed/unsigned comparisons; integer overflow (undefined behaviour for signed).
- Format strings built from input; return values of `malloc`, `read`, `write` unchecked.
- Thread safety of statics and singletons; data races on shared state.

## Swift / Objective-C

- Force unwraps (`!`) and `try!` on values that can be nil or throw at runtime.
- Retain cycles: closures capturing `self` strongly in long-lived objects, delegates not `weak`.
- UI updated off the main thread; `@MainActor` missing where the project uses it.
- Keychain vs `UserDefaults` for secrets.

## PHP

- SQL built by concatenation instead of prepared statements; `extract`, `eval`, `unserialize` on input.
- Output not escaped in templates; `==` loose comparisons on security checks.
- Missing CSRF protection or authorisation on new routes.

## Ruby / Rails

- Mass assignment without strong parameters; `find_by` with user input on scoped resources (missing ownership check).
- N+1 queries (`includes` missing); callbacks with side effects; `html_safe`/`raw` on user content.
- `send`/`constantize` with user input.

## SQL and migrations

- Migrations: not reversible where the project expects it, data loss (dropping or narrowing a column) without a backfill or a plan, a long lock on a big table (adding a non-null column with a default, building an index without `CONCURRENTLY` where supported), an applied migration edited.
- Constraints and indexes missing for new foreign keys and for the columns new queries filter on.
- Queries: `SELECT *` in application code, missing `WHERE` on `UPDATE`/`DELETE`, `NULL` comparisons with `=`, implicit casts that skip indexes.
- Transactions: several writes that must succeed together outside one transaction; isolation assumptions.

## Shell scripts

- Unquoted variables (`$var` instead of `"$var"`), missing `set -euo pipefail` where the project uses it, `cd` without checking it worked.
- `rm -rf` with a variable that can be empty; temp files in predictable paths; `eval` with input.
- Portability: bash-only syntax in a `#!/bin/sh` script; GNU vs BSD flags.

## Dockerfiles and containers

- Running as root; secrets passed as `ARG`/`ENV` or copied into layers; `latest` or unpinned base images.
- `COPY . .` before dependency install (cache), `.dockerignore` missing new sensitive files, `apt-get` without cleanup.
- Health checks and signals (PID 1, `exec` form of `CMD`).

## CI workflows (GitHub Actions, GitLab CI…)

- Actions not pinned (by tag or SHA, as the project does); `pull_request_target` or `workflow_run` running code from forks with secrets.
- Untrusted input (`github.event.*.title`, `body`, branch names) interpolated into `run:` scripts — script injection.
- `permissions` broader than needed; secrets echoed to logs.
- Steps that make a failing check pass (`|| true`, `continue-on-error`) without a reason.

## Infrastructure as code (Terraform, Kubernetes, Helm…)

- Public exposure: open security groups, public buckets, `0.0.0.0/0`, services of type `LoadBalancer` that should be internal.
- Secrets in plain values; IAM policies with `*`.
- Resources without limits or requests; missing probes; `latest` image tags.
- Destructive changes: a renamed resource that Terraform will destroy and recreate; state or backend changes.

## Configuration files (JSON, YAML, TOML, .env examples)

- Secrets or real hosts committed; a new key read by the code but missing from the example config or the docs.
- Environment-specific values in shared config; defaults that are unsafe in production (debug on, permissive CORS).
- YAML gotchas: unquoted `yes`/`no`/`on`, octal-looking numbers, indentation that changes the structure.

## Smart contracts (Solidity)

- Reentrancy: external calls before state updates; missing checks-effects-interactions.
- Access control on new functions; `tx.origin` for authorisation.
- Unchecked return values of `call`/`transfer`; integer issues in `unchecked` blocks; front-running on prices or approvals.
