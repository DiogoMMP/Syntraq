# Preparing a defence

Read this after *Read the project* in `SKILL.md`. Its ground rules apply to everything here.

## 1. Set up

Ask what the request does not say, in one `AskUserQuestion` call with one question per decision: who asks and what they assess (the course, the assignment or the marking criteria, read first when they are in the folder); how much time there is; which part is the user's.

A request that says "tomorrow" or "now" skips them and assumes a technical defence of the whole project. Take the user's parts from `git log` by the author name that matches `git config user.name`, say that it is inferred and ask to be corrected.

## 2. The questions

10 to 15, by order of likelihood, in messages of at most 5. The first 5 mix the user's own parts with "what it does and for whom" and "how do you know it works". The first message holds at most 5 questions, the one-line note about inferred parts when it applies, and the offer of what comes next (more questions, the weak points, the jury); nothing else.

Kinds to cover: what it does and for whom; walk through one case; why this choice and not the alternative; explain a piece of code; how do you know it works (tests, metrics); limits and what failed; what would you do differently; who did what; and the assignment, point by point.

Each one has:

- **The question.**
- **The answer to say:** 2 to 4 sentences in direct speech, sayable without reading code. Only current numbers, at most two, easy to remember.
- **The evidence:** `file:line`, the section of the report or the result.
- **If they push:** the next question and the way out.

## 3. Weak points

In their own message: what the report promises and the code does not do, weak results, decisions with no written reason, parts with no tests. For each, an honest answer that admits it and says the next step. Never teach the user to hide it, to make up a result or to say they did what they did not do.

## 4. Decisions with no recorded reason

Ask the user whether they remember why, together with the question it concerns or with the weak points. If not, give an argument marked "suggestion, confirm it with the group". Never give it as the reason the team had.

## 5. The jury

1. Ask first, with `AskUserQuestion`, for a normal or a demanding jury.
2. One question per message, with no numbering and no hints. The answer is free text. Wait for it, and never give the answer before the user tries or asks for it.
3. The feedback is at most three lines: what was good; what was missing or wrong, with the evidence; and a better way to say it.
4. "I don't know" gets a hint first.
5. After about 8 questions, or when the user stops: what is solid, what to review, and the failed questions again. No mark.

## 6. Last hour

Only when the defence is about an hour away or less ("tomorrow" uses sections 2 and 3): only the 5 most likely questions, the 3 weak points and the opening sentence, which is one sentence to say aloud with what the project does and for whom.
