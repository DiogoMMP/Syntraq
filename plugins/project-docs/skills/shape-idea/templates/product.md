# Product document — template

How to use it: translate the headings and labels to the document's language, fill it in, and delete what does not apply, as well as the title above and this line. Keep it short enough to read in five minutes.

# <Product name>

<One sentence: what it is, for whom, and what changes for them.>

| | |
| :--- | :--- |
| Status | <draft / active / paused / dropped> |
| Owner | <name> |
| Updated | <YYYY-MM-DD> |

*How to read this: plain text was said or decided by the owner; a verified fact has its source linked; ⚠️ marks an assumption not confirmed yet (section 7).*

## 1. Problem

<Who has it, what happens today, how often, what it costs them, and why now.>

## 2. Goals

- <Goal> — measured by <measure>, from <today> to <target>.

**Not a goal:** <what a reader could assume and is not intended>.

## 3. Approach

<The way chosen and why. Then one line for each alternative considered, what already exists included, with why it was not chosen.>

## 4. Features

The smallest useful version is FT1 to FT<n>.

| ID | Feature | For whom and why | Done when | Depends on | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| FT1 | <capability> | As <user>, I want <action>, so that <value> | <what the user can do or see, including one case that must be refused or fail well> | — | <planned / in progress / delivered / dropped> |

To build one, ask: `implementa a FT<n> do documento de produto <link ou caminho>`.

**Out of scope for now:** <capability> — <why, or when to reconsider it>.

## 5. Sprints

Each sprint ends with something that can be used or shown. The smallest useful version is complete at the end of S<n>.

| ID | Goal | Features | At the end we can show | Depends on | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S1 | <one sentence> | FT1, FT2 | <what a person can do or see> | — | <planned / in progress / done / dropped> |

**Later, not in a sprint yet:** <FT…>.

To build a whole sprint, ask: `implementa o S<n> do documento de produto <link ou caminho>`.

## 6. Constraints and context

<High level only: deadlines, budget, platform, law and personal data, systems it must connect to, scale, decisions already made.>

## 7. Assumptions and risks

| ⚠️ Assumption or risk | If it is wrong | Cheapest test | Status |
| :--- | :--- | :--- | :--- |
| <the riskiest first> | <consequence> | <test, and the result that would change the decision> | <open / confirmed / disproved, with the evidence> |

## 8. Open questions

- <Question> — <who can answer it>.

## 9. History

- <YYYY-MM-DD> — <what changed and why>.
