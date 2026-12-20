# Technical document — template

How to use it: translate the headings to the document's language, fill it in, and delete the sections with nothing to say, as well as the title above and this line.

# <Subject>

<What it is, what it solves and who depends on it, in one paragraph.>

*Describes the code on <YYYY-MM-DD>. Where they disagree, <the normative source: the code, the migrations, AGENTS.md> wins.*

## How it works

<The main path from start to end, with a diagram when it branches. The parts involved, each with its path and its one responsibility.>

## Interfaces

<Endpoints, events, commands or functions others use: input, output, errors and who may call them.>

## Data

<What it reads, writes and owns; what must always be true about it; how long it is kept.>

## Configuration

| Key | What it controls | Default | Where it is read |
| :--- | :--- | :--- | :--- |
| `<NAME>` | <effect> | <value, never a secret> | `<path>` |

## When it fails

| What goes wrong | What you see | What to do |
| :--- | :--- | :--- |
| <cause> | <message, log or symptom> | <action> |

## Why it is like this

<The decisions and limits a reader would otherwise undo, with links to the ADRs.>

## Open points

- TODO: <what is missing> — <who can answer it>.
