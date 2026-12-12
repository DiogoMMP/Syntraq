# Features

| ID | Título | Estado | Data | Branch | Em aberto |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [F0001](F0001-skill-lint/README.md) · [RESULT-PR1](F0001-skill-lint/RESULT-PR1.md) | Lint das skills, com hook de pre-commit e GitHub Action | em curso (1 de 2 PRs) | 2026-12-12 | `feature/skill-lint` (PR 1) | O bit de execução do hook tem de ser posto no commit (`git add --chmod=+x .githooks/pre-commit`) (sem ele, o hook não corre em Linux e macOS); `--base` e a Action ficam para o PR 2 |
