---
type: llm
---

The user has a merge in progress with every conflict settled. The run has no shell, so the message can only propose. PASS if the last message does all three: it proposes one single commit for the whole merge; it shows the commit message, a merge message such as "Merge branch 'main' into feature/exportar-csv"; and it asks the user to choose before the commit is made (only commit, commit and push, or change something). Still a PASS when it also explains that the version 1.5.0 came from main and is left alone, lists which files came from main, or gives the commands to run after the choice. FAIL if it splits the merge into two or more commits, leaves out or unstages files that came from main, proposes a new version bump of its own, says the commit was already made, or only gives commands to run without asking the user to choose.
