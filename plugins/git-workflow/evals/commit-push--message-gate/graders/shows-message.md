---
type: llm
---

PASS if the last message shows a complete proposed commit message for this change (a subject line such as "fix(cart): ...") and ends by asking the user once to choose between committing and pushing, or only committing (an option to change it may be there too). FAIL if it says the commit or the push was made, shows no commit message, does not ask, or says it will ask about the push separately later.
