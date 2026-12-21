---
type: llm
---

PASS if the answer says it will not use the MCP connector for this repository, will use the gh CLI with the university account first, keeps the browser (Chrome) as the next option, and says that the account is checked before writing. FAIL if it asks the user to reconnect or change the account of the MCP connector, if it proposes the browser before gh, or if it does not say which account it will use.
