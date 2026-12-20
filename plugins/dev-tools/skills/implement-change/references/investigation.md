# Investigation — Phase 1

Read by the main agent before planning. Map the request onto the codebase by reading the real files in every area the change will touch.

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
- **Size it.** Estimate the hand-written lines each inventory item will add or change, and which files each one touches. It goes in the spec as information; it never decides by itself how many PRs there are.
