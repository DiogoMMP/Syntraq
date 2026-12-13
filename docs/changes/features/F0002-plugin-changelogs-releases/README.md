# F0002 — CHANGELOG por plugin, skill de notas de versão, e tags e GitHub Releases automáticas

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| Branches | `feature/plugin-changelogs` (PR 1), `feature/plugin-changelogs-2-release-notes-skill` (PR 2), `feature/plugin-changelogs-3-knowledge-base` (PR 3), `feature/plugin-changelogs-4-study-reports` (PR 4), `feature/plugin-changelogs-5-dev-git-docs` (PR 5), `feature/plugin-changelogs-6-close` (PR 6), todas de `main` |
| Estado | Aprovada (2026-12-13) |
| Âmbito | Um `CHANGELOG.md` por plugin, em português, com o histórico completo das versões que chegaram à `main`; o lint verifica-o; um script e uma GitHub Action criam a tag `<plugin>-vX.Y.Z` e a GitHub Release de cada versão a partir da secção do CHANGELOG; uma skill nova, `release-notes` (git-workflow), escreve notas de versão que quem não é técnico percebe, e a `commit-push` chama-a quando sobe uma versão |
| Verificação | `python scripts/test_lint_skills.py`, `python scripts/test_release_plugins.py`, `python scripts/lint_skills.py`, `python scripts/release_plugins.py` (simulação) e, depois de cada merge, as tags e releases criadas no GitHub |

## 1. Situação

Cada plugin tem a sua versão em `plugins/<plugin>/.claude-plugin/plugin.json`, que sobe à mão num commit `chore(release): bump <plugin> to X.Y.Z` antes do PR (`AGENTS.md`, *Git workflow*; `docs/releasing.md`). Só o `git log` diz o que mudou em cada versão: não há CHANGELOG, tags nem releases.

**Evidência:**

- `git tag` e `gh release list` não devolvem nada (2026-12-13).
- `ls plugins/*/CHANGELOG*` não encontra nenhum ficheiro.
- `scripts/lint_skills.py`:
  - `check_versions` (linha 262) exige que um plugin alterado suba de versão, exceto quando só muda o `README.md` do plugin (linha 276: `parts[2] != "README.md"`);
  - `CHECKS` (linha 300) é a lista das verificações que correm sempre;
  - `split_frontmatter`, `read_lines`, `load_json`, `rel` e `Problem` são os auxiliares a reutilizar.
- `scripts/test_lint_skills.py`: o padrão dos testes, com `make_repo(files)` (repositório git temporário) e `plugin_files(name, version)`. Os testes de versões fazem commits com `-c user.name=t -c user.email=t@t -c commit.gpgsign=false`.
- `plugins/git-workflow/`: versão 1.7.0; descrição em `.claude-plugin/plugin.json` e em `.claude-plugin/marketplace.json`; tabela *Skills* e blocos `<details>` em `README.md` (o da `review-pr` é o modelo); cinco skills em `skills/`. A `commit-push` (`skills/commit-push/SKILL.md`) trata o salto de versão no *Step 4* (item 5, linha 133) e não tem `Skill` nas `allowed-tools` (linha 4); a `create-pr` e a `review-pr` têm.
- `README.md` (raiz): tabela do `git-workflow` (linhas 53–59) e, em *Créditos*, a linha do superpowers (linha 157).
- `.github/workflows/lint.yml`: o padrão do workflow (`actions/checkout@v7` com `fetch-depth: 0`, `actions/setup-python@v7` com Python 3.12).
- O estilo das notas de versão de referência é o `RELEASE-NOTES.md` do [obra/superpowers](https://github.com/obra/superpowers) (MIT). Tem uma secção por versão com a data e um parágrafo de abertura sobre o que a versão faz por quem usa. Segue-se uma secção `###` por skill. Cada mudança é um ponto que começa com uma frase a negrito a dizer o que funciona agora, seguida do porquê, e termina com o número do PR entre parênteses.
- As versões de cada plugin que chegaram à `main`, com o commit de primeiro pai da `main` onde entraram e a data desse commit (`git rev-list --first-parent origin/main`, a ler o `plugin.json` em cada commit):
  - **dev-tools** (7): 1.0.0 em `eaee721` (2026-09-29); 1.2.2 em `b9115c0` (2026-10-17); 1.2.3 em `0d8e85c` (2026-11-11); 1.3.0 em `f647444` (2026-11-11); 1.3.1 em `57bf6cd` (2026-11-14); 1.4.0 em `b964457` (2026-11-29); 1.5.0 em `ff4931d` (2026-12-12).
  - **git-workflow** (9): 1.0.0 em `eaee721` (2026-09-29); 1.2.1 em `b9115c0` (2026-10-17); 1.2.2 em `868233a` (2026-10-18); 1.3.0 em `f647444` (2026-11-11); 1.4.0 em `b8501b6` (2026-11-11); 1.5.0 em `d94814e` (2026-11-12); 1.5.1 em `66fcb9f` (2026-11-12); 1.6.0 em `90a5f1e` (2026-11-14); 1.7.0 em `ff4931d` (2026-12-12).
  - **knowledge-base** (15): 1.0.0 em `eaee721` (2026-09-29); 1.1.0 em `7b72276` (2026-10-01); 1.2.0 em `089b6f5` (2026-10-01); 1.3.0 em `7e67c24` (2026-10-03); 2.0.0 em `e8dce47` (2026-10-16); 2.1.3 em `84be4b9` (2026-10-17); 2.1.4 em `f038243` (2026-10-30); 2.2.0 em `2f7be51` (2026-11-11); 2.3.0 em `d94814e` (2026-11-12); 2.3.1 em `7b9e7e8` (2026-11-12); 2.3.2 em `66fcb9f` (2026-11-12); 2.3.3 em `2a11e51` (2026-11-19); 2.4.0 em `597cdff` (2026-11-19); 2.4.1 em `7078775` (2026-11-19); 2.4.2 em `3df80d8` (2026-12-01).
  - **project-docs** (2): 1.0.0 em `b41c934` (2026-11-14); 1.0.1 em `da0d90e` (2026-12-12).
  - **reports** (3): 1.1.0 em `0d8e85c` (2026-11-11); 1.1.1 em `05c2083` (2026-11-12); 1.2.0 em `3df80d8` (2026-12-01).
  - **study** (11): 1.0.1 em `84be4b9` (2026-10-17); 1.0.2 em `868233a` (2026-10-18); 1.1.0 em `bcebf6c` (2026-10-23); 1.1.1 em `0d8e85c` (2026-11-11); 1.2.0 em `2f7be51` (2026-11-11); 1.3.0 em `d94814e` (2026-11-12); 1.3.1 em `d92083c` (2026-11-12); 1.3.2 em `7b9e7e8` (2026-11-12); 1.3.3 em `66fcb9f` (2026-11-12); 1.3.4 em `597cdff` (2026-11-19); 1.3.5 em `ff4931d` (2026-12-12).
  - As versões que só existiram numa branch (por exemplo dev-tools 1.1.0 a 1.2.1) não entram: nunca chegaram a quem instala a partir da `main`.

**Inventário:**

- **A** — Formato do CHANGELOG e o seu parser (`parse_changelog`), partilhado pelo lint e pelo script de releases.
- **B** — Verificação `changelog` no lint.
- **C** — `check_versions`: uma mudança só ao `CHANGELOG.md` do plugin não obriga a subir a versão.
- **D** — Script `scripts/release_plugins.py`, que cria as tags e as releases.
- **E** — Workflow `.github/workflows/release.yml`.
- **F** — Testes: os novos do lint, e `scripts/test_release_plugins.py`.
- **G** — Documentação: `docs/releasing.md`, `docs/testing.md`, `AGENTS.md`.
- **M** — Skill `release-notes` no git-workflow, com os manifestos, os READMEs e os *Créditos*.
- **N** — A `commit-push` chama a `release-notes` quando sobe uma versão num repositório com CHANGELOG.
- **O** — git-workflow 1.7.0 → 1.8.0.
- **H** — CHANGELOG do knowledge-base (15 versões).
- **I** — CHANGELOGs do study (11) e do reports (3).
- **J** — CHANGELOGs do dev-tools (7), do git-workflow (10, com a 1.8.0) e do project-docs (2).
- **K** — Link para o CHANGELOG no README de cada plugin.
- **L** — O CHANGELOG passa a ser obrigatório em todos os plugins, o `docs/releasing.md` aponta para a `release-notes`, e o registo fecha.

**Escala:** 6 plugins, 48 versões (as 47 da evidência e a git-workflow 1.8.0 do PR 2), 48 tags e 48 releases criadas pela Action depois dos merges dos PRs 3 a 5. Código: cerca de 380 linhas no PR 1. Skill: cerca de 150 linhas no PR 2. Texto: cerca de 150 a 250 linhas de CHANGELOG em cada um dos PRs 3 a 5.

## 2. Resultado pretendido

Cada plugin tem `plugins/<plugin>/CHANGELOG.md`, com uma secção por versão, da mais recente para a mais antiga. Quem sobe a versão escreve a secção nova no mesmo commit `chore(release)`. O lint recusa o commit se a primeira secção do CHANGELOG não for a versão do `plugin.json`. Quando uma versão nova entra na `main`, a Action `release` cria a tag anotada `<plugin>-vX.Y.Z` no commit da `main` onde a versão entrou e a GitHub Release `<plugin> X.Y.Z`, com o texto da secção. O mesmo mecanismo cria, no primeiro push depois de cada PR de CHANGELOG, as tags e releases das versões antigas desse plugin.

**Decisões:**

- **Abordagem:** CHANGELOG escrito à mão, com tags e releases geradas a partir dele (escolhida pelo utilizador).
- **Histórico completo:** as 47 versões da evidência entram nos CHANGELOGs, com tags e releases (escolhido pelo utilizador).
- **Língua:** português de Portugal, como os READMEs (escolhida pelo utilizador). Termos técnicos, nomes de skills, comandos e caminhos ficam como estão.
- **Formato do ficheiro** (exato):

  ```markdown
  # Histórico de versões — <plugin>

  Mudanças de cada versão do plugin `<plugin>`, da mais recente para a mais antiga.

  ## X.Y.Z (AAAA-MM-DD)

  <parágrafo de abertura: o que esta versão faz por quem usa, a maior mudança primeiro>

  ### <nome-da-skill>

  - **<frase que diz o que funciona agora>.** <o que estava mal ou faltava, e porquê>. (#N)
  ```

  - O título é `# Histórico de versões — <plugin>`, com travessão (U+2014).
  - O cabeçalho de versão casa exatamente `^## (\d+\.\d+\.\d+) \((\d{4}-\d{2}-\d{2})\)$`.
  - A data é a do commit da `main` onde a versão entrou (`git show -s --format=%cs <commit>`).
  - Usa-se uma secção `### <skill>` por skill afetada quando a versão mexe em duas ou mais skills; quando mexe numa só, ou só em ficheiros partilhados, os pontos vêm logo a seguir ao parágrafo, sem `###`. Scripts, referências partilhadas e manifestos vão em `### Manutenção`, no fim.
  - `(#N)` é o número do PR quando o commit de entrada é `Merge pull request #N`. Sem PR, o ponto termina sem parênteses.
  - Voz: ativa, concreta, para quem usa ("A skill pergunta agora…"), sem descrever internals.
  - Na primeira versão de cada plugin, o parágrafo diz que é a primeira versão publicada, e há um ponto por skill com o que ela faz.
- **Tag:** `<plugin>-v<X.Y.Z>`, anotada, com a mensagem `<plugin> <X.Y.Z>`, criada pelo `github-actions[bot]`.
- **Release:** título `<plugin> <X.Y.Z>`, corpo = o texto da secção sem o cabeçalho `##`, criada com `--latest=false`. O repositório tem seis plugins, por isso uma só release "Latest" enganaria: o GitHub compararia versões de plugins diferentes.
- **Uma mudança só ao `CHANGELOG.md`** de um plugin não exige subir a versão, tal como o `README.md`. Corrigir o texto de uma versão antiga não é uma versão nova.
- **A verificação `changelog` corre sempre** (no hook, no CI e à mão), não só com `--base`. O commit `chore(release)` leva o `plugin.json` e o CHANGELOG juntos, por isso o hook passa nesse commit.
- **Até ao PR 6, o CHANGELOG é opcional:** a verificação só valida os que existem. O PR 6 torna-o obrigatório, depois de os PRs 3 a 5 escreverem os seis.
- **Skill `release-notes` no git-workflow** (escolhido pelo utilizador): fica ao lado da `commit-push`, que sobe as versões. É genérica, para qualquer repositório, e o Syntraq é o primeiro uso: os PRs 3 a 5 escrevem o histórico seguindo-a. Nunca faz commit, tag nem publica.
- **A `commit-push` chama a `release-notes`** quando sobe uma versão num pacote com ficheiro de notas (escolhido pelo utilizador). A secção nova entra no mesmo commit que o salto de versão.
- **git-workflow sobe para 1.8.0** (minor: uma skill nova), num commit `chore(release)` à parte no PR 2.
- **Sem dependências novas:** biblioteca padrão do Python, e o `gh` e o `git` que o runner `ubuntu-latest` já traz.

**Alternativas rejeitadas:**

- *release-please* — gera os CHANGELOGs e as versões a partir dos commits, por PRs de release, o que muda a regra do `AGENTS.md` (a versão sobe à mão num commit `chore(release)`). As notas também sairiam com o texto dos commits, não para quem usa.
- *Só GitHub Releases com notas automáticas* — o histórico não ficaria no repositório.
- *Começar o CHANGELOG na versão atual* — esconderia as 47 versões já publicadas.
- *Uma release "Latest"* — sem sentido num repositório com seis versões independentes.
- *Uma action de terceiros para criar releases* — o `gh` já está no runner, e o `GITHUB_TOKEN` chega.
- *A skill numa feature à parte, depois* — os CHANGELOGs antigos seriam escritos sem ela, e o estilo divergiria do das versões futuras.
- *A skill no project-docs ou no dev-tools* — ficaria longe da `commit-push`, que é quem sobe as versões.

## 3. Implementação

### PR 1 — O lint e o script de releases

#### Fase 1.1 — `parse_changelog` e a verificação `changelog` em `scripts/lint_skills.py`

- Constante nova: `CHANGELOG_HEADING = re.compile(r"^## (\d+\.\d+\.\d+) \((\d{4}-\d{2}-\d{2})\)$")`.
- `class Section(NamedTuple)`: `version: str`, `date: str`, `line: int` (1-based, a do cabeçalho), `body: str` (as linhas entre este cabeçalho e o próximo `## `, ou o fim do ficheiro, juntas com `"\n"` e sem linhas vazias no início e no fim).
- `parse_changelog(lines: List[str]) -> Tuple[List[Section], List[Tuple[int, str]]]`. Percorre as linhas fora de blocos de código (`fence_states`).
  - Uma linha que começa por `"## "` e casa `CHANGELOG_HEADING` abre uma secção.
  - Uma linha que começa por `"## "` e não casa vai para a lista de erros, como `(linha, "bad version heading: write it as '## X.Y.Z (YYYY-MM-DD)'")`.
  - Devolve as secções por ordem do ficheiro e a lista de erros.
- `check_changelogs(root: Path) -> List[Problem]`. Para cada entrada do marketplace com `name` e `source` válidos (a mesma leitura de `check_manifests`):
  - Sem `<source>/CHANGELOG.md`, devolve nada (até ao PR 6, ver Fase 6.1). Quando existe, lê-o com `read_lines`.
  - A linha 1 tem de ser exatamente `# Histórico de versões — <name>`. Senão, `Problem(<rel>, 1, "changelog", f"first line must be '# Histórico de versões — {name}'")`.
  - Cada erro de `parse_changelog` dá um `Problem(<rel>, linha, "changelog", mensagem)`.
  - Sem secções, `Problem(<rel>, 0, "changelog", "no version section")`, e passa ao plugin seguinte.
  - Se a primeira secção não for a versão do `plugin.json` (quando esta é válida): `Problem(<rel>, secção.line, "changelog", f"the first section is {v} but plugin.json is at {pv}: add a '## {pv} (YYYY-MM-DD)' section at the top")`.
  - As versões têm de descer estritamente, comparadas como tuplos de inteiros. Senão, na linha da secção fora de ordem ou repetida: `f"version {v} is not lower than the one above it"`.
  - Uma secção com o corpo vazio dá `f"version {v} has no text"`.
- `CHECKS` passa a ter `check_changelogs` a seguir a `check_manifests`.
- `check_versions`: a condição `parts[2] != "README.md"` passa a ser `parts[2] not in ("README.md", "CHANGELOG.md")`. A docstring do topo e o `help` de `--base` passam a dizer "other than its README.md or CHANGELOG.md".

#### Fase 1.2 — Testes do lint em `scripts/test_lint_skills.py`

Uma classe nova `ChangelogTests`, com `plugin_files` e um auxiliar `changelog(name, *sections)` que monta o ficheiro com o título, a linha de descrição e as secções `(versão, data, corpo)`:

- `test_changelog_absent_passes` — sem CHANGELOG, nada.
- `test_changelog_ok` — versão 1.1.0 no `plugin.json`, secções 1.1.0 e 1.0.0 com texto: nada.
- `test_changelog_wrong_title` — título com outro nome: um problema na linha 1.
- `test_changelog_bad_heading` — `## v1.1.0` ou `## 1.1.0 - 2026-01-01`: um problema na linha desse cabeçalho.
- `test_changelog_top_not_current` — `plugin.json` em 1.2.0 e a primeira secção 1.1.0: um problema com "plugin.json is at 1.2.0".
- `test_changelog_order` — secções 1.0.0 e depois 1.1.0: um problema na linha da 1.1.0.
- `test_changelog_duplicate` — duas secções 1.0.0: um problema.
- `test_changelog_empty_section` — secção sem texto: um problema.
- `test_changelog_heading_in_code_block_ignored` — um `## qualquer coisa` dentro de um bloco de código no corpo: nada.
- `test_versions_changelog_only_passes` — na classe `VersionTests`, uma mudança só ao `plugins/p/CHANGELOG.md` entre os dois commits: nada.

#### Fase 1.3 — `scripts/release_plugins.py` (novo)

Script executável, só biblioteca padrão, que importa `lint_skills` (`sys.path.insert(0, str(Path(__file__).parent))`) para usar `parse_changelog`, `read_lines`, `load_json` e `VERSION`. Docstring: `Usage: python scripts/release_plugins.py [--publish]`, a explicar que sem `--publish` só mostra o que faria.

- `ROOT = Path(__file__).resolve().parent.parent`.
- `class Release(NamedTuple)`: `plugin: str`, `version: str`, `commit: str` (hash completo), `notes: str`, `tag: str` (`f"{plugin}-v{version}"`), `tag_exists: bool`.
- `entry_commits(root: Path, plugin_json: str) -> Dict[str, str]`. Percorre `git rev-list --first-parent --reverse HEAD` em `root`. Em cada commit lê `git show <commit>:<plugin_json>`; se falhar ou o JSON for inválido, salta. Devolve, para cada versão, o primeiro commit onde ela aparece.
- `plan(root: Path) -> Tuple[List[Release], List[str]]`.
  - Lê o marketplace e os plugins como em `check_manifests`.
  - Para cada plugin com `CHANGELOG.md`, faz `parse_changelog` das suas linhas.
  - Lê as tags existentes uma vez: `git tag -l "*-v*"`.
  - Para cada secção, da mais antiga para a mais recente, procura o commit em `entry_commits`.
    - Sem commit, junta o erro `f"{plugin} {version}: no commit on the first-parent history of HEAD has this version in plugin.json"` e não cria release.
    - Com commit, junta um `Release`.
  - Devolve as releases e os erros.
- `publish(releases: List[Release], run=subprocess.run) -> List[str]`. Para cada release, por ordem, com `cwd=ROOT`:
  1. Se `tag_exists` for falso: `git tag -a <tag> <commit> -m "<plugin> <version>"`, e depois `git push origin <tag>`.
  2. `gh release view <tag>`. Se sair com código diferente de 0, cria a release: `gh release create <tag> --title "<plugin> <version>" --notes-file - --latest=false --verify-tag`, com `input=notes`.
  3. Uma falha em qualquer passo junta `f"{tag}: {comando} failed: {stderr}"` e passa à release seguinte.
  
  Devolve os erros.
- `main(argv=None) -> int`.
  - `argparse` com `--publish`. Reconfigura o stdout para UTF-8, como o lint.
  - Corre `plan(ROOT)`.
  - Imprime uma linha por release ainda sem tag: `f"{tag} -> {commit[:7]}"`.
  - Sem `--publish`, imprime no fim `f"{n} release(s) to create (dry run; pass --publish to create them)."`, ou `"Nothing to release."` quando não há nenhuma.
  - Com `--publish`, publica só as releases com `tag_exists` falso, e também as que têm tag mas não release: para essas, `gh release view` decide.
  - Imprime os erros no stderr e devolve 1 se houver algum, senão 0.
  - Uma falha a correr `git` (`OSError`, `CalledProcessError`) dá `release_plugins: git failed: <erro>` e devolve 2.

#### Fase 1.4 — `scripts/test_release_plugins.py` (novo)

`unittest`, com um `make_repo` igual ao de `scripts/test_lint_skills.py` (copiado, não importado), commits com `-c user.name=t -c user.email=t@t -c commit.gpgsign=false`. Cada teste cria um repositório com o marketplace, um plugin `p` e o seu `CHANGELOG.md`:

- `test_entry_commits_first_appearance` — três commits com as versões 1.0.0, 1.0.0 e 1.1.0: a 1.0.0 aponta para o primeiro commit, a 1.1.0 para o terceiro.
- `test_plan_lists_untagged_versions` — duas versões no CHANGELOG, e a mais antiga já tem tag: duas releases, só a nova com `tag_exists` falso, as duas com as notas certas.
- `test_plan_missing_version_errors` — o CHANGELOG tem uma versão que nenhum commit teve: um erro, e essa versão fica fora da lista.
- `test_plan_ignores_plugin_without_changelog` — um plugin sem CHANGELOG: nenhuma release.
- `test_publish_commands` — `publish` com um `run` falso que regista os comandos, e `gh release view` a sair com 1: os comandos são `git tag -a …`, `git push origin p-v1.0.0`, `gh release view p-v1.0.0` e `gh release create p-v1.0.0 --title "p 1.0.0" --notes-file - --latest=false --verify-tag`, por esta ordem, com as notas no `input`.
- `test_publish_existing_release_skipped` — `tag_exists` verdadeiro e `gh release view` a sair com 0: só corre `gh release view`.
- `test_main_dry_run` — `main([])` com `ROOT` substituído: imprime a linha da tag e o resumo de simulação, e devolve 0.

#### Fase 1.5 — `.github/workflows/release.yml` (novo)

```yaml
name: release
on:
  push:
    branches: [main]
    paths:
      - "plugins/*/CHANGELOG.md"
      - "plugins/*/.claude-plugin/plugin.json"
  workflow_dispatch:
permissions:
  contents: write
concurrency:
  group: release
  cancel-in-progress: false
jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
        with:
          fetch-depth: 0
          fetch-tags: true
      - uses: actions/setup-python@v7
        with:
          python-version: "3.12"
      - name: Git identity for the tags
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
      - name: Create tags and releases
        env:
          GH_TOKEN: ${{ github.token }}
        run: python scripts/release_plugins.py --publish
```

O `lint.yml` passa a correr também `python scripts/test_release_plugins.py`, num passo `Release script tests` a seguir a `Lint tests`.

#### Fase 1.6 — Documentação

- `docs/releasing.md`:
  - O passo 2 passa a dizer que o commit `chore(release)` leva também a secção nova no topo do `CHANGELOG.md` do plugin, com o formato e a voz de §2 (o bloco do formato copiado para lá).
  - Um passo 4 novo: depois do merge, a Action `release` cria a tag `<plugin>-vX.Y.Z` e a GitHub Release com o texto da secção. Se falhar, corre-se outra vez em *Actions → release → Run workflow*, e só cria o que falta. À mão, `python scripts/release_plugins.py` mostra o que seria criado.
- `docs/testing.md`, na lista do lint: acrescentar o CHANGELOG (título, cabeçalhos, a primeira secção igual à versão do `plugin.json`, ordem) e `python scripts/test_release_plugins.py`.
- `AGENTS.md`:
  - *Commands*: acrescentar `python scripts/release_plugins.py` — show the tags and releases the release workflow would create (`--publish` creates them; CI does it on main) e `python scripts/test_release_plugins.py` — its tests.
  - *CI*: acrescentar que `.github/workflows/release.yml` cria as tags e releases em cada push para a `main` que mude um CHANGELOG ou um `plugin.json`.
  - *Architecture*: acrescentar `CHANGELOG.md  # the plugin's versions, newest first (Portuguese)` em `plugins/<plugin>/`.
  - *Git workflow*, linha *Versions*: o commit `chore(release)` leva também a secção `## X.Y.Z (YYYY-MM-DD)` no topo do `CHANGELOG.md` do plugin (formato em `docs/releasing.md`).
- `docs/changes/features/README.md`: a linha do F0002, "em curso (1 de 6 PRs)".

### PR 2 — Skill `release-notes` e a ligação à `commit-push`

#### Fase 2.1 — `plugins/git-workflow/skills/release-notes/SKILL.md` (novo)

Em inglês, como as outras skills. Segue a forma das skills vizinhas (`skills/create-pr/SKILL.md`, `skills/review-pr/SKILL.md`): frontmatter, um parágrafo de âmbito, passos numerados `## Step N — …`, e *Credits* no fim.

- **Frontmatter:**
  - `name: release-notes`;
  - `allowed-tools: ["Bash", "Read", "Edit", "Write", "Grep", "Glob", "AskUserQuestion"]`;
  - `description`, entre aspas e numa só linha:

    `"Write release notes and CHANGELOG sections that someone non-technical can read: what each version changes for the people who use it, in plain words. Finds the package and the range of commits being released (tags, version-file history), discovers the repo's changelog file, format, language and written release rules and follows them, reads every commit, merged PR and unclear diff in the range, and writes a lead paragraph plus one bullet per change — a bold sentence on what works now, then why — grouped by the features users know, breaking changes first, with PR numbers. Never invents a change: every bullet traces to a commit. Shows the full text before writing; never commits, tags or publishes. Also backfills the history of several versions. Called by commit-push when it bumps a version. Use when the user wants release notes, a changelog entry or a version history written — e.g. 'escreve as notas da versão', 'atualiza o CHANGELOG', 'o que mudou nesta versão', 'release notes for 2.1.0', 'write the changelog'."`
- **Âmbito** (parágrafo inicial): a skill escreve as notas de uma ou mais versões para quem usa o software e não é técnico. Nunca faz commit, push, tag nem release: o commit é da `commit-push`, e as tags e releases são do processo do repositório (CI ou a pessoa). O Markdown não tem quebras de linha a meio dos parágrafos.
- **Step 1 — What is being released.**
  - **O pacote:** num repositório com vários pacotes ou plugins, o que a pessoa disse, ou o pacote cujo ficheiro de versão mudou.
  - **A versão nova:** do ficheiro de versão (`package.json`, `.claude-plugin/plugin.json`, `pyproject.toml`, `*.csproj`, `Cargo.toml`…), ou dita pela pessoa.
  - **O intervalo de commits,** por esta ordem:
    1. a tag da versão anterior, se o repositório usa tags (`git tag -l`);
    2. o commit onde o ficheiro de versão passou a ter a versão anterior, no histórico de primeiro pai da branch principal (`git log --first-parent -G'"version"' -- <ficheiro de versão>`, confirmado com `git show <commit>:<ficheiro>`);
    3. senão, pergunta com `AskUserQuestion`.
  - **Para escrever o histórico de várias versões:** um intervalo por versão, da mais antiga para a mais recente.
- **Step 2 — Where the notes live and how they look.**
  - **Onde procurar:** `CHANGELOG.md`, `CHANGES.md`, `HISTORY.md` e `RELEASE-NOTES.md`, na raiz do pacote e na raiz do repositório.
  - **As regras escritas:** em `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md` e `docs/` (por exemplo `docs/releasing.md`).
  - **O que manda:** o formato das secções que já existem (por exemplo Keep a Changelog, com `Added`/`Changed`/`Fixed`) e as regras escritas ganham a esta skill.
  - **Sem ficheiro:** propõe, com `AskUserQuestion`, o caminho e o formato por defeito abaixo.
  - **Língua:** a do ficheiro, se existe; senão a do README do repositório; senão a da conversa.
  - **O formato por defeito** (exato):

    ```markdown
    # <título na língua do repositório, ex.: Changelog — <pacote>>

    ## X.Y.Z (YYYY-MM-DD)

    <parágrafo de abertura>

    ### <área ou funcionalidade>

    - **<o que funciona agora>.** <o que estava mal ou faltava, e porquê>. (#N)
    ```
- **Step 3 — Read every change in the range.**
  - **Os commits:** `git log --format='%h %s%n%n%b' <de>..<até> -- <pasta do pacote>`. O número do PR vem de um merge `Merge pull request #N`, ou de `(#N)` no assunto.
  - **Quando a mensagem não chega:** lê o diff (`git show <hash> -- <pasta>`), a documentação que o commit mexe e, se houver `gh`, o PR (`gh pr view N`).
  - **O que salta:** os commits de salto de versão e os merges sem conteúdo próprio.
  - **Mudanças só internas** (CI, refactor, testes): ficam numa secção final de manutenção, uma linha cada, só se o formato do repositório tiver lugar para elas. Senão, ficam de fora e o relatório (Step 7) diz quais foram.
  - **O mapa:** guarda, para mostrar no Step 6, o mapa ponto → commits.
- **Step 4 — Write for someone non-technical.** Estas são as regras centrais, cada uma numa linha da skill:
  - **Abertura:** um parágrafo de 1 a 3 frases sobre o que a versão faz por quem usa, com a maior mudança primeiro.
  - **Agrupar:** pelas áreas que o leitor conhece (funcionalidades, comandos, skills), uma secção `###` por área, quando há duas ou mais.
  - **Um ponto por mudança:** uma frase a negrito sobre o que funciona agora, nas palavras de quem usa; uma ou duas frases sobre o que estava mal ou faltava e porque importa; e `(#N)` quando se sabe.
  - **Palavras simples:** sem nomes de funções, caminhos de ficheiros, "refactor", "regex" ou "parser", a não ser o que o leitor escreve ou vê (um comando, uma opção). Um termo necessário explica-se em poucas palavras.
  - **Voz:** ativa, no presente. Diz o que está melhor, não o que estava mau.
  - **Mudanças que obrigam a agir primeiro:** assinaladas com "**Atenção:**", ou o equivalente na língua do ficheiro, com o que a pessoa tem de fazer.
  - **Nada inventado:** cada ponto vem de commits do intervalo. Sem adjetivos de publicidade ("poderoso", "fluido"), e números só quando foram medidos.
  - **Créditos:** agradece por handle a quem contribuiu de fora, quando o PR é de outra pessoa que não quem mantém o repositório.
  - **Tamanho:** proporcional. Um patch com uma correção é um parágrafo e um ponto.
- **Step 5 — Re-read it as a non-technical reader.**
  - Cada ponto responde a "o que muda para mim?".
  - Não sobra jargão.
  - Cada ponto tem os seus commits no mapa.
- **Step 6 — Show it and wait.**
  - **O que mostra:** as secções exatamente como vão ficar, e o mapa ponto → commits, resumido.
  - **A pergunta:** "Escrevo?" com `AskUserQuestion`: **"Sim, escreve"** / **"Quero alterar"**. Termina o turno.
  - **Ao escrever:** as secções novas ficam no topo, abaixo do título e da introdução, sem mexer nas antigas, a não ser que a pessoa o peça.
- **Step 7 — Report.**
  - O ficheiro e as versões escritas.
  - As mudanças internas que ficaram de fora.
  - O passo seguinte: a `commit-push`, com o salto de versão e as notas no mesmo commit, e depois o processo de releases do repositório.
- **Credits:** a estrutura e a voz das notas adaptam o `RELEASE-NOTES.md` e o `docs/releasing.md` do [obra/superpowers](https://github.com/obra/superpowers) (MIT).

#### Fase 2.2 — A `commit-push` chama a `release-notes`

Em `plugins/git-workflow/skills/commit-push/SKILL.md`:

- **Frontmatter:** `allowed-tools` passa a `["Bash", "AskUserQuestion", "Read", "Grep", "Glob", "Skill"]`.
- **Step 4, um item 6 novo, depois do item 5:**

  `6. **Release notes.** When this step bumped a version and the package has a notes file (`CHANGELOG.md`, `CHANGES.md`, `HISTORY.md` or `RELEASE-NOTES.md`, at the package's root or the repo's), or the repo's rules say each release gets notes, invoke the `release-notes` skill (Skill tool) for that version before Step 5. The section it writes is staged in the same commit as the bump. If the skill is not installed, say so and leave the notes to the user.`
- **Step 9, linha *Version*:** acrescentar "and whether release notes were written, and where".

#### Fase 2.3 — Manifestos, READMEs e créditos

- **`plugins/git-workflow/.claude-plugin/plugin.json`**, `description`: `"Git & GitHub workflow skills: Conventional Commits with GitFlow (commit-push), pull requests from the repo template (create-pr), a parallel code-analyst with a refuter, address-bot-review, review-pr to review and comment on a pull request, and release-notes to write changelogs anyone can read."`
- **`.claude-plugin/marketplace.json`**, a `description` do git-workflow: a mesma frase sem o prefixo "Git & GitHub workflow skills: ", ou seja `"Conventional Commits with GitFlow (commit-push), pull requests from the repo template (create-pr), a parallel code-analyst with a refuter, address-bot-review, review-pr to review and comment on a pull request, and release-notes to write changelogs anyone can read."`
- **`plugins/git-workflow/README.md`:**
  - na tabela *Skills*, depois da `review-pr`: `| [`release-notes`](skills/release-notes/SKILL.md) | Escreve as notas de uma versão em linguagem que quem não é técnico percebe, a partir dos commits |`;
  - em *Em detalhe*, um bloco `<details>` no fim, com o sumário `<b><code>release-notes</code></b> — Escreve as notas de uma versão em linguagem que quem não é técnico percebe, a partir dos commits` e um parágrafo, no estilo do bloco da `review-pr`, que resume os Steps 1 a 7. O parágrafo diz também que a `commit-push` a chama quando sobe uma versão, e termina com `→ [`SKILL.md`](skills/release-notes/SKILL.md)`.
  - O bloco da `commit-push` ganha a frase "Quando sobe uma versão num pacote com CHANGELOG, chama a `release-notes` para escrever as notas dessa versão no mesmo commit."
- **`README.md` (raiz):**
  - na tabela do `git-workflow`, depois da `review-pr`: `| `release-notes` | Escreve as notas de uma versão (CHANGELOG ou release) em linguagem que quem não é técnico percebe, a partir dos commits; é chamada pela `commit-push` quando sobe uma versão |`;
  - em *Créditos*, na linha do superpowers, este texto:

    ```markdown
    funciona e as regras de receção de reviews da [`address-bot-review`](plugins/git-workflow/README.md) adaptam
    ```

    passa a ser este, e o resto da frase não muda:

    ```markdown
    funciona, as regras de receção de reviews da [`address-bot-review`](plugins/git-workflow/README.md) e a forma de escrever notas de versão da [`release-notes`](plugins/git-workflow/README.md) adaptam
    ```

#### Fase 2.4 — Versão

`plugins/git-workflow/.claude-plugin/plugin.json`: `version` de `1.7.0` para `1.8.0`, num commit à parte, `chore(release): bump git-workflow to 1.8.0`. O git-workflow ainda não tem CHANGELOG (o PR 5 escreve-o, já com a 1.8.0), por isso a verificação `changelog` não se aplica.

### PR 3 — CHANGELOG do knowledge-base

#### Fase 3.1 — `plugins/knowledge-base/CHANGELOG.md` (novo) e o link no README

- **O ficheiro:** uma secção por cada versão do knowledge-base na evidência de §1 (15), no formato de §2, com a data aí indicada.
- **Como se escreve:** segue as regras dos Steps 3 a 5 da skill `plugins/git-workflow/skills/release-notes/SKILL.md` (na `main` depois do merge do PR 2), com o formato de §2 deste README. O Step 6 da skill (mostrar e esperar) é substituído pela revisão do PR.
- **De onde vem o texto de cada versão:** os commits entre o commit de entrada da versão anterior (exclusive) e o desta (inclusive), que mexem no plugin: `git log --format='%h %s%n%n%b' <anterior>..<este> -- plugins/knowledge-base`. Na primeira versão, `git log --format='%h %s%n%n%b' <este> -- plugins/knowledge-base`. Saltam-se os commits `chore(release)`.
- **Para perceber uma mudança:** quando a mensagem não chega, lê-se o diff do commit (`git show <hash> -- plugins/knowledge-base`) e o `SKILL.md` em causa. Nada se inventa: cada ponto corresponde a um commit, e o que um commit não mostra não se escreve.
- **O link no README:** no fim de `plugins/knowledge-base/README.md`, uma secção nova `## Versões` com a linha `As mudanças de cada versão estão no [CHANGELOG](CHANGELOG.md).`.
- **Verificação:** `python scripts/lint_skills.py` (o CHANGELOG passa a verificação `changelog` e a das quebras de linha) e `python scripts/release_plugins.py`. A simulação tem de listar as 15 tags `knowledge-base-v…` com os commits da evidência, e nenhum erro.

### PR 4 — CHANGELOGs do study e do reports

#### Fase 4.1 — `plugins/study/CHANGELOG.md` e `plugins/reports/CHANGELOG.md` (novos), e os links nos dois READMEs

Com as mesmas regras da Fase 3.1, para o study (11 versões) e o reports (3 versões). A simulação tem de listar 14 tags.

### PR 5 — CHANGELOGs do dev-tools, do git-workflow e do project-docs

#### Fase 5.1 — `plugins/dev-tools/CHANGELOG.md`, `plugins/git-workflow/CHANGELOG.md` e `plugins/project-docs/CHANGELOG.md` (novos), e os links nos três READMEs

Com as mesmas regras da Fase 3.1, para o dev-tools (7), o git-workflow (10) e o project-docs (2). As 10 versões do git-workflow são as 9 da evidência mais a 1.8.0, cujo commit de entrada é o merge do PR 2 na `main` (`git log --first-parent --oneline origin/main -- plugins/git-workflow/.claude-plugin/plugin.json` mostra-o). A simulação tem de listar 19 tags.

### PR 6 — Fecho: o CHANGELOG passa a ser obrigatório

#### Fase 6.1 — `scripts/lint_skills.py` e testes

- Em `check_changelogs`, um plugin sem `CHANGELOG.md` passa a dar `Problem(f"{source sem './'}/CHANGELOG.md", 0, "changelog", "missing CHANGELOG.md: add one (format in docs/releasing.md)")`.
- Em `scripts/test_lint_skills.py`, `test_changelog_absent_passes` passa a chamar-se `test_changelog_missing_fails` e espera um problema. Os testes que montam repositórios para outras verificações e chamam `main` ou `check_changelogs` acrescentam um CHANGELOG válido aos ficheiros.

#### Fase 6.2 — `docs/releasing.md` aponta para a skill

No passo 2 de *Como se lança*, a frase sobre a secção do CHANGELOG ganha: "A `commit-push` escreve-a com a skill `release-notes` quando sobe a versão; também se pode pedir à parte (por exemplo "escreve as notas da versão X.Y.Z do <plugin>")."

#### Fase 6.3 — Fecho do registo

`docs/changes/features/README.md`: a linha do F0002 passa a "implementada", com links para o README e os seis RESULT.

## 4. Verificação

Linha de base (2026-12-13, `fcd811e`):
- `python scripts/test_lint_skills.py` → 52 testes OK;
- `python scripts/lint_skills.py` → OK;
- `python scripts/lint_skills.py --base origin/main` → OK;
- `claude plugin validate .` e `claude plugin validate ./plugins/git-workflow` passam;
- não há tags nem releases.

**PR 1 — Como testar** (na branch `feature/plugin-changelogs`):

1. `python scripts/test_lint_skills.py` e `python scripts/test_release_plugins.py` → todos os testes passam.
2. `python scripts/lint_skills.py` → OK (ainda não há CHANGELOGs).
3. `python scripts/release_plugins.py` → `Nothing to release.`
4. Criar à mão um `plugins/project-docs/CHANGELOG.md` com o título, a linha de descrição e só `## 1.0.0 (2026-11-14)` com texto. `python scripts/lint_skills.py` dá o problema "the first section is 1.0.0 but plugin.json is at 1.0.1". Acrescentar no topo a `## 1.0.1 (2026-12-12)` com texto: o lint passa, e `python scripts/release_plugins.py` lista `project-docs-v1.0.0 -> b41c934` e `project-docs-v1.0.1 -> da0d90e`. Apagar o ficheiro.
5. Depois do merge: a Action `release` corre e não cria nada.

**PR 2 — Como testar** (na branch `feature/plugin-changelogs-2-release-notes-skill`):

1. `python scripts/lint_skills.py` → OK (a descrição tem uma linha e no máximo 1024 caracteres; os links resolvem).
2. `python scripts/lint_skills.py --base origin/main` → OK, porque o git-workflow subiu para 1.8.0.
3. `claude plugin validate .` e `claude plugin validate ./plugins/git-workflow` → passam.
4. `claude --plugin-dir ./plugins/git-workflow`, neste repositório, e pedir "escreve as notas da versão 2.4.2 do knowledge-base". A skill encontra o intervalo de commits entre a 2.4.1 e a 2.4.2, propõe `plugins/knowledge-base/CHANGELOG.md` com o formato por defeito, mostra o texto com o mapa ponto → commits, e espera. Responder "Quero alterar" e sair, sem escrever.

**PR 3, 4 e 5 — Como testar** (cada um na sua branch):

1. `python scripts/lint_skills.py` → OK.
2. `python scripts/release_plugins.py` → lista as tags do PR (15, 14 e 19), cada uma com o commit da evidência de §1 (a git-workflow 1.8.0 com o merge do PR 2), sem erros.
3. Ler o CHANGELOG: cada versão tem um parágrafo de abertura e pontos que quem não é técnico percebe, e o número do PR quando o houve.
4. Depois do merge: a Action `release` cria essas tags e releases. Confirma-se com `gh release list` e com `git ls-remote --tags origin`.

**PR 6 — Como testar:**

1. `python scripts/test_lint_skills.py` → passa.
2. `python scripts/lint_skills.py` → OK, porque os seis CHANGELOGs já existem.
3. Apagar um CHANGELOG à mão → o lint dá "missing CHANGELOG.md". Repor o ficheiro.

## 5. Riscos

- **A Action cria tags no commit errado** — validado pelo teste `test_entry_commits_first_appearance`, pela simulação de cada PR, que tem de bater com a evidência de §1, e pelo passo 4 do PR 1.
- **Uma falha a meio deixa tags sem release** — o script trata cada release à parte e verifica a release com `gh release view` mesmo quando a tag já existe. Correr a Action outra vez completa o que falta (`test_publish_existing_release_skipped` e `test_publish_commands`).
- **O `GITHUB_TOKEN` não pode criar tags nem releases** — `permissions: contents: write` no workflow. Valida-se no primeiro merge com CHANGELOG (PR 3); se falhar, o RESULT do PR 3 regista-o e a Action corre-se outra vez à mão.
- **Texto inventado no histórico** — cada ponto tem de corresponder a um commit do intervalo dessa versão (regra da skill, Step 4). A revisão de cada PR de CHANGELOG compara uma amostra de versões com o `git log` do intervalo.
- **Notas técnicas demais** — o Step 5 da skill relê o texto como alguém não técnico. A revisão dos PRs 3 a 5 procura nomes de funções, caminhos e jargão nos pontos.
- **A `commit-push` passa a fazer mais do que devia** — só chama a skill quando subiu uma versão e há ficheiro de notas, ou regra escrita. O teste é o passo 4 do PR 2 e, depois, o primeiro `chore(release)` real.
- **Um PR de CHANGELOG falha o `--base` do CI** — a Fase 1.1 isenta o `CHANGELOG.md` e o `README.md` do salto de versão. Os PRs 3 a 5 só mudam esses dois ficheiros em cada plugin.
- **48 releases de uma vez geram ruído** — com `--latest=false`, nenhuma aparece como "Latest". Os títulos `<plugin> X.Y.Z` permitem filtrar por plugin.

## 6. Plano de entrega — PRs

| PR | Funcionalidade | Branch | Base | Fases | Inventário | Linhas revisíveis (estim.) | Ficheiros | Depende de | Vaga |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | O lint verifica os CHANGELOGs, e a Action cria tags e releases a partir deles | `feature/plugin-changelogs` | `main` | 1.1–1.6 | A–G | ~380 (lint ~80, testes do lint ~90, script ~130, testes do script ~110, workflow e docs ~30) | `scripts/lint_skills.py`, `scripts/test_lint_skills.py`, `scripts/release_plugins.py`, `scripts/test_release_plugins.py`, `.github/workflows/release.yml`, `.github/workflows/lint.yml`, `docs/releasing.md`, `docs/testing.md`, `AGENTS.md`, `docs/changes/features/README.md`, este README | — | 1 |
| 2 | A skill `release-notes`, chamada pela `commit-push` | `feature/plugin-changelogs-2-release-notes-skill` | `main` | 2.1–2.4 | M, N, O | ~170 (skill ~130, commit-push ~5, manifestos e READMEs ~35) | `plugins/git-workflow/skills/release-notes/SKILL.md`, `plugins/git-workflow/skills/commit-push/SKILL.md`, `plugins/git-workflow/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `plugins/git-workflow/README.md`, `README.md` | — | 1 |
| 3 | Histórico de versões do knowledge-base, com as suas 15 releases | `feature/plugin-changelogs-3-knowledge-base` | `main` | 3.1 | H, K (knowledge-base) | ~220 de texto | `plugins/knowledge-base/CHANGELOG.md`, `plugins/knowledge-base/README.md` | PRs 1 e 2 | 2 |
| 4 | Histórico de versões do study e do reports, com as suas 14 releases | `feature/plugin-changelogs-4-study-reports` | `main` | 4.1 | I, K (study, reports) | ~220 de texto | `plugins/study/CHANGELOG.md`, `plugins/reports/CHANGELOG.md`, os dois READMEs | PRs 1 e 2 | 2 |
| 5 | Histórico de versões do dev-tools, do git-workflow e do project-docs, com as suas 19 releases | `feature/plugin-changelogs-5-dev-git-docs` | `main` | 5.1 | J, K (dev-tools, git-workflow, project-docs) | ~260 de texto | os três CHANGELOGs e os três READMEs | PRs 1 e 2 | 2 |
| 6 (fecho) | O CHANGELOG passa a ser obrigatório em todos os plugins | `feature/plugin-changelogs-6-close` | `main` | 6.1–6.3 | L | ~45 | `scripts/lint_skills.py`, `scripts/test_lint_skills.py`, `docs/releasing.md`, `docs/changes/features/README.md` | PRs 3, 4 e 5 | 3 |

- **PRs 1 e 2:** correm em paralelo, porque não partilham ficheiros. O PR 1 é construído neste checkout; o PR 2 num worktree em `../syntraq-worktrees/feature-plugin-changelogs-2-release-notes-skill`.
- **PR 1:** fica perto do teto de ~400 linhas. O lint e o script partilham o parser e só se testam juntos.
- **PRs 3 a 5:** dependem do PR 2 porque seguem a skill, e do PR 1 porque o `--base` do CI tem de isentar o `CHANGELOG.md`. Cada um só mexe nos ficheiros dos seus plugins, por isso correm em paralelo. Nenhum sobe versões.

**Ordem dos commits:**

- **PR 1:** o lint e os seus testes (1.1 e 1.2), depois o script e os seus testes (1.3 e 1.4), depois os workflows (1.5), e por fim a documentação e o registo (1.6 e RESULT).
- **PR 2:**
  1. a skill (2.1);
  2. a `commit-push` (2.2);
  3. os manifestos e os READMEs (2.3);
  4. `chore(release): bump git-workflow to 1.8.0` (2.4);
  5. o RESULT.
- **PRs 3 a 5:** um commit por plugin (o CHANGELOG e o link no README), depois o RESULT.
- **PR 6:** o lint e os testes, depois o `docs/releasing.md` e o fecho do registo.

## 7. Fora de âmbito

- Notas de versão em inglês, e uma release "Latest" do repositório inteiro.
- Versões que só existiram em branches (por exemplo dev-tools 1.1.0 a 1.2.1): nunca chegaram à `main`.
- O script para subir as versões em vários manifestos ao mesmo tempo, que pertence ao suporte multi-harness (passo 7 do roadmap).
- Testes de comportamento da `release-notes` (`claude plugin eval`), que são o passo 5 do roadmap.
