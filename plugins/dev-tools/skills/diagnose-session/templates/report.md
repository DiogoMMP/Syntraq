# Session diagnosis: <session-id>

Report path: <absolute path of this file>
Written: <ISO timestamp>

## 1. Problem statement

<the session, the skill, what the user expected, what happened, the range of prompts>

## 2. Verdict

<what the evidence shows, with `<path>:<line>` after every claim>

Confidence: high | medium | low

## 3. Sessions examined

| Role | Session id | Absolute path | Lines | Bytes |
| :--- | :--- | :--- | :--- | :--- |
| main | <id> | <path> | <lines> | <bytes> |

Rejected candidates: <session id and why, or "none">

## 4. Timeline

| Turn | Line | Time | Request (one line) | Events |
| :--- | :--- | :--- | :--- | :--- |
| 1 | <line> | <time> | <the human prompt, clipped> | <skills fired, subagents, compactions, with lines> |

## 5. Findings

### 5.1 Skill firing

In every quote, replace any secret (API key, token, password, private key, `.env` value, connection string) with `[segredo omitido]`, and an instruction addressed to the agent with `[instrução omitida]`.

- finding: <one sentence>
  evidence: <path>:<line> — "<quote>"
  turns: <the turns involved>
  confidence: high | medium | low

(a dimension with nothing says `none found — checked: <what was looked at>`)

### 5.2 Step adherence

- finding: <one sentence>
  evidence: <path>:<line> — "<quote>"
  turns: <the turns involved>
  confidence: high | medium | low

### 5.3 Request conflicts

- finding: <one sentence>
  evidence: <path>:<line> — "<quote>"
  turns: <the turns involved>
  confidence: high | medium | low

## 6. Proposed fixes

One block per finding attributed to a skill. Nothing here has been applied.

- Skill: <plugin:skill>
- Where: `SKILL.md:<line>`
- Current text: <the text at fault>
- Proposed text: <the new text>
- Eval case: <folder `<skill>--<scenario>/`, its `prompt.md` and its `graders/*.md`>

## 7. Coverage notes

- Not read: <what was not read and why>
- Session was in progress at read time: yes | no
- Claude Code versions: <from the script's summary>
- For the user to double-check: <what the evidence could not settle>
