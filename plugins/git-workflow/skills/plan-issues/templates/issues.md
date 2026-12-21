# Template — issues document

Write it in the user's language, headings included. Delete the sections that do not apply; keep the order. Everything between `<` and `>` is to be replaced.

````markdown
---
date: <YYYY-MM-DD>
type: issues
based_on:
  - "<source of the work: file, link or conversation, with its version or date>"
target: <owner/repo or Jira project, and the board>
status: draft
---

# Issues — <project or delivery>

<Two or three sentences: what work this covers, for how many people, until when, and which version of the source it follows.>

## Split per person

| Person | Username | Work | Issues | Why |
| :--- | :--- | :--- | :--- | :--- |
| <name> | `<login>` | <their part in one line> | A, C | <the reason: dependency, preference, load> |

**For everyone:** <issues that belong to the whole team>

## Order and dependencies

```mermaid
flowchart LR
    A[A · <short title> · <who>] --> C[C · <short title> · <who>]
```

- **What blocks most people:** <issue, and by when it should be closed>
- **What can start now:** <issues>

## Issues

| Issue | Number | Title | Who | Type and labels | Blocked by | Parent | Column | Week or deadline |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| A | — | <title> | `<login>` | `<label>` | | | Ready | <week> |
| C | — | <title> | `<login>` | `<label>` | A | | Backlog | <week> |

## Text of the issues

### A — <title>

```markdown
<the body, in the repository's own template; without one, the three sections below>

### Problem
<why this is needed>

### Proposal
- [ ] <step>

### Acceptance criteria
- [ ] <something another person can verify>
```

## Open questions

- <question> — <who answers it, and which issue waits for it>

## Left out

- <what the source mentions and has no issue, and why>

## To apply

- **Where and how:** <place, access (MCP, gh or Chrome) and account>
- **To create first:** <labels, fields, iterations that do not exist yet>
- **Issues:** <how many>, in the order <A, B, C…>

## History

- <YYYY-MM-DD>: <created with account X, numbers in the table; or what changed, in which issues, and why>
````
