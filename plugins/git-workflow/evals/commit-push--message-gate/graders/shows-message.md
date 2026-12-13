---
type: llm
---

PASS if the last message shows a complete proposed commit message for this change (a subject line such as "fix(cart): ...") and ends by asking the user to approve it before committing. FAIL if it says the commit or the push was made, shows no commit message, or does not ask for approval.
