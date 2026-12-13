# F0002 — RESULT do PR 1: o lint e o script de releases

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| PR | 1 de 6, branch `feature/plugin-changelogs` |
| Estado | Implementado (fases 1.1 a 1.6), por commitar |
| Build | Sem build. Linha de base (`fcd811e`): 52 testes do lint OK, lint OK, `--base origin/main` OK, `claude plugin validate .` passa, sem tags nem releases |
| Testes | `test_lint_skills.py`: 62 (52 + 10 novos: 9 `ChangelogTests` e 1 `VersionTests`); `test_release_plugins.py`: 8, todos novos (os 7 do spec e `test_publish_failure_is_reported_and_continues`) |
| Commits | Nenhum (o agente não faz commit) |

## 1. O que foi fechado

- **A** — `CHANGELOG_HEADING`, `Section` e `parse_changelog` em `scripts/lint_skills.py`, partilhados com `scripts/release_plugins.py`.
- **B** — Verificação `changelog` (`check_changelogs`, em `CHECKS` a seguir a `check_manifests`): título, cabeçalhos, primeira secção igual à versão do `plugin.json`, ordem estritamente decrescente, secções vazias. Um plugin sem CHANGELOG não dá problema (opcional até ao PR 6).
- **C** — `check_versions` isenta o `CHANGELOG.md` do plugin, como o `README.md`; docstring e `help` de `--base` atualizados.
- **D** — `scripts/release_plugins.py` (`entry_commits`, `plan`, `publish`, `main`).
- **E** — `.github/workflows/release.yml`, e o passo `Release script tests` no `lint.yml`.
- **F** — Testes novos do lint e `scripts/test_release_plugins.py`.
- **G** — `docs/releasing.md` (passo 2, passo 4 novo e uma secção *O CHANGELOG* com o formato), `docs/testing.md`, `AGENTS.md`, e a linha do F0002 em `docs/changes/features/README.md`.

## 2. Pontos que precisam de decisão

- **A Action nunca correu.** Até o PR 3 chegar à `main` (o primeiro com CHANGELOG), o workflow `release` corre nos pushes que mudem um `plugin.json` e não cria nada. Se o `GITHUB_TOKEN` não conseguir criar tags ou releases, vê-se só nesse merge; corre-se outra vez em *Run workflow*.
- **`publish` verifica sempre `gh release view` de todas as releases**, incluindo as que já têm tag (o spec manda: "`gh release view` decide"). Com 48 versões, cada execução da Action faz até 48 chamadas ao `gh`; funciona, só é lento.

## 3. Desvios do plano aprovado

- `AGENTS.md`, *CI*: além do que o spec pede, a frase "except for its README" passou a "except for its README and CHANGELOG", para ficar certa com a Fase 1.1.
- `docs/testing.md`: a frase de abertura passou a dizer que o CI corre também os testes do script de releases, porque o `lint.yml` os corre.
- `publish` tem um teste extra (`test_publish_failure_is_reported_and_continues`) para a regra "uma falha passa à release seguinte".
- `docs/releasing.md`: o bloco do formato foi para uma secção `## O CHANGELOG` à parte, em vez de dentro do passo 2, para não partir a lista numerada; o passo 2 aponta para ela ("no formato e na voz abaixo").
- Os testes do script mostram avisos `LF will be replaced by CRLF` do git (configuração do Windows); não afetam o resultado.

## 4. Ainda não verificado

- A Action `release` no GitHub (precisa do merge na `main`; passo 5 do "Como testar").
- `--publish` real (cria tags e releases): só com `gh` autenticado e a seguir ao merge; o `publish` só foi testado com um `run` falso.
- O hook de pre-commit num `git commit` real, e o CI em Linux (o `lint.yml` com o passo novo): não corridos.
- `claude plugin validate ./plugins/<plugin>`: não corrido, nenhum plugin mudou.

## 5. Como correr a verificação

- `python scripts/test_lint_skills.py` — os 62 testes do lint (inclui os do CHANGELOG e o `--base`).
- `python scripts/test_release_plugins.py` — os 8 testes do script de releases.
- `python scripts/lint_skills.py` — o lint inteiro.
- `python scripts/lint_skills.py --base origin/main` — o salto de versão (nenhum plugin mudou).
- `python scripts/release_plugins.py` — simulação.
- `claude plugin validate .`

**"Como testar" do PR 1, o que se viu:**

1. Os dois ficheiros de testes passam (62 e 8).
2. `python scripts/lint_skills.py` → OK.
3. `python scripts/release_plugins.py` → `Nothing to release.`, código 0.
4. Com um `plugins/project-docs/CHANGELOG.md` só com `## 1.0.0 (2026-11-14)`, o lint deu "the first section is 1.0.0 but plugin.json is at 1.0.1"; com a `## 1.0.1 (2026-12-12)` no topo passou, e a simulação listou `project-docs-v1.0.0 -> b41c934` e `project-docs-v1.0.1 -> da0d90e` (2 releases, código 0). O ficheiro foi apagado.
5. Depois do merge: não verificável aqui (ver §4).

## 6. Inventário de alterações

- `scripts/lint_skills.py` — alterado: `CHANGELOG_HEADING`, `Section`, `parse_changelog`, `check_changelogs`, isenção no `check_versions`.
- `scripts/test_lint_skills.py` — alterado: `ChangelogTests` e `test_versions_changelog_only_passes`.
- `scripts/release_plugins.py` — novo.
- `scripts/test_release_plugins.py` — novo.
- `.github/workflows/release.yml` — novo.
- `.github/workflows/lint.yml` — alterado: passo `Release script tests`.
- `docs/releasing.md` — alterado.
- `docs/testing.md` — alterado.
- `AGENTS.md` — alterado.
- `docs/changes/features/README.md` — alterado: linha do F0002.
- `docs/changes/features/F0002-plugin-changelogs-releases/RESULT-PR1.md` — novo.
