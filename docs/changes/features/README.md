# Features

| ID | Título | Estado | Data | Branch | Em aberto |
| :--- | :--- | :--- | :--- | :--- | :--- |
| [F0001](F0001-skill-lint/README.md) · [RESULT-PR1](F0001-skill-lint/RESULT-PR1.md) · [RESULT-PR2](F0001-skill-lint/RESULT-PR2.md) | Lint das skills, com hook de pre-commit e GitHub Action | implementada | 2026-12-12 | `feature/skill-lint` (PR 1), `feature/skill-lint-2-ci` (PR 2) | A Action só se vê a correr no PR 2 aberto (o passo `--base` com `fetch-depth: 0`); `claude plugin validate` por plugin e o `git commit` recusado pelo hook em Linux e macOS não foram verificados |
| [F0002](F0002-plugin-changelogs-releases/README.md) · [RESULT-PR1](F0002-plugin-changelogs-releases/RESULT-PR1.md) | CHANGELOG por plugin, skill de notas de versão, e tags e GitHub Releases automáticas | em curso (1 de 6 PRs) | 2026-12-13 | `feature/plugin-changelogs` (PR 1) | A Action `release` só se vê a correr depois do merge do PR 3 (permissões do `GITHUB_TOKEN` para criar tags e releases); o CHANGELOG continua opcional até ao PR 6; `claude plugin validate` e o `git commit` com o hook não foram corridos |
