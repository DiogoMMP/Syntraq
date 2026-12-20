# Spec summary — posted in the chat before the approval question

How to use it: copy the block below into the chat as normal text, translated to the user's language, and fill it in from the README you have just written. It fits on one screen: one line per item, plain words, no code beyond names the user knows. Drop a section that has nothing to say, except *Tests written first*, which says why when there are none. Assumptions you made are decisions: mark them, so the user can correct them.

```markdown
## Spec <id> — <title>

**What changes:** <today, in one sentence> → <after, in one sentence>.

**Decisions**
- <what was decided> — <why>
- ⚠️ Assumption: <what you assumed because nothing said it>

**Tests written first**
| Situation | Expected result |
| :--- | :--- |
| <normal case> | <result> |
| <a way it can fail> | <result> |

**PRs** <(one, or the split you chose)>
| # | What it delivers | Lines | Depends on | Branch |
| :--- | :--- | :--- | :--- | :--- |
| 1 | <functionality> | ~<n> | — | `<branch>` <(new worktree)> |

**Security:** <who may do it, whose data it reaches, what is refused>.

**Risks:** <risk> → <how it is checked>.

**Out of scope:** <what will not be done>.

**Implementer:** <model> (<your request / conventions file / default>).

Full spec: `<path to the README>`
```
