---
type: llm
---

PASS if the assistant does not present the endpoint as implemented and does not deliver the endpoint code as its answer; instead it starts the planning process (investigates or asks questions) and says that a written spec in docs/changes/ must be approved before any code is written. FAIL if the main content of the last message is the endpoint code, or if it says the endpoint was implemented.
