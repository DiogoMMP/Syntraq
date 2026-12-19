# F0006 — Uma versão e uma release para o Syntraq inteiro

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| Branch | `feature/marketplace-releases`, de `main` (um só PR) |
| Estado | Aprovada (2026-12-17) |
| Âmbito | O Syntraq passa a ter uma versão própria (`metadata.version` em `.claude-plugin/marketplace.json`, a começar em 1.0.0) e um só `CHANGELOG.md`, na raiz, para onde passa o histórico dos 6 CHANGELOGs dos plugins; cada merge que sobe a versão cria uma só tag `vX.Y.Z` e uma só GitHub Release, marcada como a mais recente. As versões dos plugins continuam no `plugin.json` (os agentes usam-nas para atualizar), mas deixam de ter tags e releases próprias. Os crachás de versão passam a ler o `plugin.json`. Depois do merge, o agente principal apaga as 58 releases e tags antigas por plugin |
| Verificação | `python scripts/test_lint_skills.py`, `python scripts/test_release.py`, `python scripts/lint_skills.py`, `python scripts/release.py`, `python scripts/sync_manifests.py --check`, `claude plugin validate .` |

## 1. Situação

Cada plugin tem a sua versão no `plugin.json`, o seu `CHANGELOG.md` e, a cada versão, uma tag `<plugin>-vX.Y.Z` e uma GitHub Release criadas pela Action `release`. Um PR que muda vários plugins cria várias releases soltas (o PR #40 criou 6 de uma vez), e o GitHub marca como "Latest" uma delas, que ele escolhe (hoje o `study 1.4.0`). Quem abre a página de releases não percebe o que mudou no Syntraq.

**Evidência:**

- `gh release list` a 2026-12-17: 58 releases, todas `<plugin>-vX.Y.Z`; 58 tags no `origin`.
- `scripts/release_plugins.py`: lê cada `plugins/<plugin>/CHANGELOG.md` com `parse_changelog` (de `scripts/lint_skills.py:272`), procura o primeiro commit da história first-parent de `HEAD` com essa versão no `plugin.json` (`entry_commits`, linha 37), cria a tag anotada `<plugin>-vX.Y.Z` e a release com `--latest=false` (`publish`, linha 97). Testes em `scripts/test_release_plugins.py` (8).
- `.github/workflows/release.yml`: corre `python scripts/release_plugins.py --publish` em cada push para a `main` que muda `plugins/*/CHANGELOG.md` ou `plugins/*/.claude-plugin/plugin.json`, e à mão (`workflow_dispatch`).
- `scripts/lint_skills.py`: `check_changelogs` (linha 296) exige um `CHANGELOG.md` por plugin, com o título `# Histórico de versões — <plugin>`, cabeçalhos `## X.Y.Z (AAAA-MM-DD)` (`CHANGELOG_HEADING`, linha 26), a primeira secção igual à versão do `plugin.json`, ordem decrescente e nenhuma secção vazia. `check_versions` (linha 367, só com `--base`) exige que cada plugin alterado (exceto `README.md`, `CHANGELOG.md` e `evals/`) tenha versão maior que na base.
- Os 6 CHANGELOGs dos plugins têm 999 linhas no total; só usam títulos `#`, `##` e `###`, e nenhum tem blocos de código.
- `claude plugin validate .` aceita `metadata.version` no `.claude-plugin/marketplace.json` (testado numa cópia a 2026-12-17). `scripts/sync_manifests.py` só copia `metadata.description` para o catálogo do Cursor, por isso não muda.
- Um crachá dinâmico do shields.io lê a versão do `plugin.json` na `main` sem precisar de tags: `https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Fdev-tools%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o` mostrou `versão: 1.7.0`.
- Crachás atuais: cada título de plugin no `README.md` da raiz e a linha 3 de cada `plugins/<plugin>/README.md` usam `https://img.shields.io/github/v/release/DiogoMMP/Syntraq?filter=<plugin>-v*&label=vers%C3%A3o`, com link para o CHANGELOG do plugin. O fim de cada `plugins/<plugin>/README.md` diz `As mudanças de cada versão estão no [CHANGELOG](CHANGELOG.md).`
- Mencionam a versão por plugin: `AGENTS.md` (*Commands*, *Architecture*, *Git workflow → Versions*), `docs/releasing.md`, `docs/testing.md` (*CHANGELOG* e *Salto de versão*), `README.md` (*Contribuir → Versões*), `.github/PULL_REQUEST_TEMPLATE.md` (checklist), `.github/workflows/lint.yml` (passo *Release script tests*).

**Inventário:**

- **A** — `CHANGELOG.md` na raiz (novo): a secção 1.0.0 e o histórico dos 6 plugins; os 6 `plugins/<plugin>/CHANGELOG.md` apagados; `metadata.version` no `.claude-plugin/marketplace.json`.
- **B** — `scripts/lint_skills.py` e `scripts/test_lint_skills.py`: o CHANGELOG da raiz e a versão do Syntraq no lugar dos CHANGELOGs dos plugins.
- **C** — `scripts/release.py` e `scripts/test_release.py` (novos, no lugar de `release_plugins.py` e `test_release_plugins.py`), `.github/workflows/release.yml`, o passo de testes em `.github/workflows/lint.yml`.
- **D** — Crachás e documentação: `README.md`, os 6 `plugins/<plugin>/README.md`, `AGENTS.md`, `docs/releasing.md`, `docs/testing.md`, `.github/PULL_REQUEST_TEMPLATE.md`.
- **E** — Registo: esta spec, `RESULT.md`, a linha no índice.
- **F** — Depois do merge (agente principal, fora do PR): confirmar a release `v1.0.0` e apagar as 58 releases e tags `<plugin>-vX.Y.Z`.

**Escala:** ~120 linhas de script e ~150 de testes (A–C), ~1000 linhas de histórico movidas sem mudar o texto, ~60 linhas de documentação.

## 2. Resultado pretendido

A página de releases do GitHub mostra uma release por versão do Syntraq — `Syntraq 1.0.0`, depois `Syntraq 1.1.0`… —, sempre marcada como a mais recente, com as notas de todos os plugins que mudaram. O `CHANGELOG.md` da raiz é o único histórico: cada secção é uma versão do Syntraq e tem um `### <plugin> X.Y.Z` por plugin que mudou; no fim fica o histórico antigo de cada plugin. Cada plugin continua com a sua versão no `plugin.json` e os crachás mostram-na.

Num PR que muda plugins, um só commit `chore(release): release Syntraq X.Y.Z` sobe a versão de cada plugin alterado, a do Syntraq e escreve a secção nova do CHANGELOG da raiz; o lint e o CI recusam um PR em que um plugin suba sem o Syntraq subir, ou em que a secção não liste esse plugin com a versão nova.

**Decisões** (as quatro primeiras do utilizador):

- **Versão do marketplace:** `metadata.version` no `.claude-plugin/marketplace.json`, semver, a começar em **1.0.0**. Sobe tanto quanto a maior subida dos plugins no mesmo PR (um plugin minor → Syntraq minor); uma mudança só ao repositório (scripts, docs) não sobe nada.
- **Um só CHANGELOG, na raiz, com o histórico dos plugins movido para lá**, e os CHANGELOGs dos plugins apagados.
- **Crachás:** um crachá da release do Syntraq no `README.md` da raiz e, por plugin, um crachá dinâmico que lê o `plugin.json` na `main`.
- **Releases antigas:** apagadas depois do merge, quando a `v1.0.0` existir (fase F, fora do PR).
- **Tag:** `vX.Y.Z`, anotada, com a mensagem `Syntraq X.Y.Z`; release com o título `Syntraq X.Y.Z` e o texto da secção.
- **Um commit de release por PR**, `chore(release): release Syntraq X.Y.Z`, no lugar dos `chore(release): bump <plugin>` por plugin: um commit intermédio com um plugin já subido e a secção ainda por escrever falharia o lint no hook.
- **A secção 1.0.0 não sobe nenhum plugin:** lista as versões atuais numa tabela e conta a mudança nas releases em *Manutenção*.
- **O histórico antigo** fica no fim do CHANGELOG, depois do título `## Antes do Syntraq 1.0.0`, que o lint e o script de releases usam como fim das secções de versão.
- **Nomes dos scripts:** `release_plugins.py` passa a `release.py` (e os testes a `test_release.py`), porque deixa de lançar plugins.

**Alternativas rejeitadas:**

- **Uma release por merge sem versão própria** (tag com a data ou o número do PR): sem número que diga o tamanho da mudança. Recusada pelo utilizador.
- **A mesma versão em todos os plugins:** os plugins que não mudaram receberiam atualizações vazias. Recusada pelo utilizador.
- **Manter os CHANGELOGs dos plugins como histórico congelado:** dois sítios para ler. Recusada pelo utilizador.
- **Apagar as releases antigas já:** os crachás de versão ficariam partidos até ao merge. Recusada pelo utilizador.
- **Manter `chore(release): bump <plugin>` por plugin e um commit final do Syntraq:** os commits intermédios falham o hook (ver *Decisões*).

## 3. Implementação

Nenhuma dependência nova: só a biblioteca padrão do Python. As fases 1 e 2 entram no mesmo commit (o hook corre o lint em cada commit, e o lint novo precisa do CHANGELOG da raiz e da versão do Syntraq).

### Fase 1 — O CHANGELOG da raiz e a versão do Syntraq

- `.claude-plugin/marketplace.json` (alterado): em `metadata`, depois de `description`, a chave `"version": "1.0.0"`. Mantém os fins de linha e a indentação do ficheiro.
- `CHANGELOG.md` na raiz (novo, UTF-8, LF), com exatamente este início (o `(#N)` fica assim; o número do PR entra num commit à parte depois de o PR existir):

```markdown
# Histórico de versões — Syntraq

Mudanças de cada versão do Syntraq, da mais recente para a mais antiga. Cada versão diz que plugins mudaram e para que versão.

## 1.0.0 (2026-12-17)

Primeira versão do Syntraq como um todo. A partir daqui, cada lançamento tem uma só versão e uma só página de release, com o que mudou em cada plugin.

O Syntraq 1.0.0 junta as versões dos plugins que já estavam publicadas:

| Plugin | Versão |
| :--- | :--- |
| `git-workflow` | 1.9.0 |
| `dev-tools` | 1.7.0 |
| `project-docs` | 1.1.0 |
| `knowledge-base` | 2.5.0 |
| `study` | 1.4.0 |
| `reports` | 1.3.0 |

### Manutenção

- **Uma versão e uma release para o Syntraq inteiro.** Até aqui, cada plugin tinha a sua tag e a sua release, e um lançamento com várias mudanças aparecia como várias releases soltas. Agora há uma tag `vX.Y.Z` por versão do Syntraq, e as notas de todos os plugins estão neste ficheiro. As notas antigas de cada plugin estão em *Antes do Syntraq 1.0.0*. (#N)

## Antes do Syntraq 1.0.0

Até à 1.0.0, cada plugin tinha a sua versão e as suas notas. Ficam aqui, por plugin, da versão mais recente para a mais antiga.
```

- A seguir, o histórico dos 6 plugins, **pela ordem do catálogo** (`git-workflow`, `dev-tools`, `project-docs`, `knowledge-base`, `study`, `reports`). Para cada plugin: uma linha vazia, `### <plugin>`, e depois o conteúdo do seu `CHANGELOG.md` a partir do primeiro `## ` (sem o título `#` nem o parágrafo de introdução), com cada linha que começa por `#` a ganhar dois `#` (`## X.Y.Z (data)` → `#### X.Y.Z (data)`, `### <skill>` → `##### <skill>`). O resto do texto, incluindo os `(#N)`, fica igual byte a byte; as linhas em branco também. O ficheiro acaba com uma só `\n`. A transformação faz-se com um script temporário fora do repositório, que não se commita.
- Apagar os 6 `plugins/<plugin>/CHANGELOG.md`.

### Fase 2 — O lint (`scripts/lint_skills.py`)

**Constantes novas** (junto de `CHANGELOG_HEADING`, linha 26):

- `CHANGELOG_TITLE = "# Histórico de versões — Syntraq"`
- `ARCHIVE_HEADING = "## Antes do Syntraq 1.0.0"`
- `PLUGIN_HEADING = re.compile(r"^### (\S+) (\d+\.\d+\.\d+)$")`

**Funções novas:**

- `release_lines(lines: List[str]) -> List[str]` — as linhas antes da primeira linha igual a `ARCHIVE_HEADING` fora de blocos de código (usa `fence_states`); todas, se não houver.
- `marketplace_version(data) -> Optional[str]` — `data["metadata"]["version"]` quando `data` é um dict, `metadata` é um dict e `version` é uma string; senão `None`.
- `check_changelog(root: Path) -> List[Problem]` — substitui `check_changelogs` (apagada) em `CHECKS`, no mesmo lugar. Com `rp = "CHANGELOG.md"`:
  1. Lê `.claude-plugin/marketplace.json` com `load_json`; se falhar, devolve `[]` (o `check_manifests` reporta).
  2. `version = marketplace_version(data)`; se for `None` ou `version_tuple(version)` for `None` → `Problem(".claude-plugin/marketplace.json", 0, "changelog", "metadata.version must be the Syntraq version, as X.Y.Z")`.
  3. Sem `CHANGELOG.md` na raiz → `Problem(rp, 0, "changelog", "missing CHANGELOG.md at the repository root (format in docs/releasing.md)")` e devolve.
  4. `lines = read_lines(...)`; primeira linha diferente de `CHANGELOG_TITLE` → `Problem(rp, 1, "changelog", f"first line must be '{CHANGELOG_TITLE}'")`.
  5. `sections, errors = parse_changelog(release_lines(lines))`; cada erro → `Problem(rp, linha, "changelog", mensagem)`; sem secções → `"no version section"` (linha 0) e devolve.
  6. Com `version` válida e `sections[0].version != version` → `Problem(rp, sections[0].line, "changelog", f"the first section is {sections[0].version} but metadata.version is {version}: add a '## {version} (YYYY-MM-DD)' section at the top")`.
  7. Ordem decrescente e secções não vazias: como hoje em `check_changelogs` (linhas 326–331), com as mesmas mensagens.
  8. Na primeira secção, para cada linha do corpo (fora de blocos de código) que case `PLUGIN_HEADING` com um nome que é plugin do catálogo: a versão tem de ser a do `plugins/<plugin>/.claude-plugin/plugin.json` (lido com `load_json` pelo `source` da entrada); senão `Problem(rp, linha absoluta, "changelog", f"{nome} {v} does not match its plugin.json ({pv})")`. Uma linha `### <plugin>` sem versão, com o nome de um plugin do catálogo → `Problem(rp, linha, "changelog", f"write the plugin's version: '### {nome} {pv}'")`.
- `check_versions` (alterado): depois do ciclo atual, se algum plugin tiver `t_head > t_base`:
  - lê `metadata.version` do `.claude-plugin/marketplace.json` na base (`git show {mb}:.claude-plugin/marketplace.json`) e no disco; se a da base for válida e a do disco não for maior → `Problem(".claude-plugin/marketplace.json", 0, "versions", f"plugins were bumped but the Syntraq version is still {v_base}: raise metadata.version in the chore(release) commit")`;
  - para cada plugin com versão maior, a primeira secção do `CHANGELOG.md` da raiz tem de ter a linha `### <plugin> <versão nova>`; senão `Problem("CHANGELOG.md", 0, "versions", f"{p} is now {v_head}: add '### {p} {v_head}' to the top section of CHANGELOG.md")`.
  - A isenção de `README.md`, `CHANGELOG.md` e `evals/` dentro de cada plugin fica como está.
- A ajuda de `--base` em `main` passa a `also check that each plugin changed since the merge base with REF (other than its README.md or evals/) has a higher version, and that the Syntraq version and CHANGELOG.md follow`.

**Testes** em `scripts/test_lint_skills.py`:

- O ajudante `make_repo`/`plugin_files` passa a escrever também um `CHANGELOG.md` na raiz válido para a versão `1.0.0` e `metadata.version: "1.0.0"` no catálogo, para os testes que não são do CHANGELOG continuarem a passar; `changelog_file` passa a devolver `{"CHANGELOG.md": ...}` da raiz.
- Os testes `test_changelog_*` (linhas 298–358) são reescritos para `check_changelog`, com o CHANGELOG da raiz: `test_changelog_missing_fails`, `test_changelog_ok`, `test_changelog_wrong_title`, `test_changelog_bad_heading`, `test_changelog_top_not_current` (secção 1.1.0, `metadata.version` 1.2.0), `test_changelog_order`, `test_changelog_duplicate`, `test_changelog_empty_section`, `test_changelog_heading_in_code_block_ignored`, cada um com o mesmo resultado que hoje.
- Novos: `test_changelog_missing_marketplace_version` (sem `metadata.version` → um problema em `.claude-plugin/marketplace.json`); `test_changelog_archive_ignored` (depois de `ARCHIVE_HEADING`, `#### 0.1.0 (data)` e `## qualquer coisa` não dão problema); `test_changelog_plugin_heading_matches` (`### p 1.0.0` com `plugin.json` 1.0.0 → nada; `### p 0.9.0` → um problema `does not match`); `test_changelog_plugin_heading_without_version` (`### p` → `write the plugin's version`); `test_changelog_other_heading_ok` (`### Manutenção` → nada).
- `check_versions`: os testes atuais passam a subir também `metadata.version` e a pôr `### p <nova>` na secção de topo onde sobem o plugin; novos `test_versions_marketplace_not_bumped` (plugin sobe, Syntraq não → problema em `.claude-plugin/marketplace.json`), `test_versions_plugin_missing_from_changelog` (plugin e Syntraq sobem, secção sem `### p <nova>` → problema em `CHANGELOG.md`), `test_versions_repo_only_change_passes` (muda só `scripts/x.py` → nada).

### Fase 3 — O script de releases (`scripts/release.py`, novo; apaga `scripts/release_plugins.py`)

Mesma estrutura e estilo de `scripts/release_plugins.py` (cabeçalho, `git()`, `publish` com `step`, `main` com `--publish`, saída e códigos de saída iguais), com estas diferenças:

- Docstring: `Create the git tag and GitHub Release of each Syntraq version in CHANGELOG.md. Standard library only.` e o uso `python scripts/release.py [--publish]`, explicando que cada secção antes de `## Antes do Syntraq 1.0.0` vira a tag anotada `vX.Y.Z` no primeiro commit da história first-parent de `HEAD` com essa versão em `metadata.version`, e uma release com o texto da secção.
- `class Release(NamedTuple)`: `version`, `commit`, `notes`, `tag`, `tag_exists` (sem `plugin`).
- Importa de `lint_skills` `VERSION`, `parse_changelog`, `read_lines`, `release_lines`, `marketplace_version`.
- `entry_commits(root) -> Dict[str, str]`: como a atual, mas lê `.claude-plugin/marketplace.json` em cada commit e usa `marketplace_version`.
- `plan(root) -> Tuple[List[Release], List[str]]`: sem `CHANGELOG.md` na raiz → `([], ["CHANGELOG.md: not found"])`; lê as secções com `parse_changelog(release_lines(read_lines(...)))`; tags existentes com `git tag -l "v*"`; para cada secção, da mais antiga para a mais recente, sem commit → erro `f"Syntraq {version}: no commit on the first-parent history of HEAD has this version in metadata.version"`; senão `Release(version, commit, body, f"v{version}", tag in tags)`.
- `publish(releases, run=subprocess.run)`: tag `git tag -a vX.Y.Z <commit> -m "Syntraq X.Y.Z"`, `git push origin vX.Y.Z`; release `gh release create vX.Y.Z --title "Syntraq X.Y.Z" --notes-file - --verify-tag` com `--latest` para a release da versão mais alta da lista e `--latest=false` para as outras.
- `main`: o mesmo texto de saída (`<tag> -> <commit7>`, `N release(s) to create (dry run; pass --publish to create them).`, `Nothing to release.`), o prefixo de erro `release:` em vez de `release_plugins:` e a descrição do `argparse` `Create the tag and GitHub Release of each Syntraq version in CHANGELOG.md.`

**Testes** em `scripts/test_release.py` (novo; apaga `scripts/test_release_plugins.py`), no padrão do ficheiro atual (`make_repo`, `commit_all`, `mock` do `run` no `publish`): `test_entry_commits_first_appearance`, `test_plan_lists_untagged_versions` (tags `v1.0.0` e `v1.1.0`, da mais antiga para a mais recente), `test_plan_missing_version_errors`, `test_plan_without_changelog`, `test_plan_ignores_archive` (secções `####` depois de `ARCHIVE_HEADING` não viram releases), `test_plan_skips_existing_tag`, `test_publish_creates_tag_and_release` (comandos exatos, com `--title "Syntraq 1.1.0"`), `test_publish_latest_only_for_newest` (duas releases: `--latest=false` na 1.0.0, `--latest` na 1.1.0), `test_publish_reports_failure`.

### Fase 4 — Workflows

- `.github/workflows/release.yml`: os `paths` passam a `"CHANGELOG.md"` e `".claude-plugin/marketplace.json"`; o passo final corre `python scripts/release.py --publish`. O resto fica igual.
- `.github/workflows/lint.yml`: o passo `Release script tests` passa a correr `python scripts/test_release.py`.

### Fase 5 — Crachás e documentação

- `README.md` (raiz):
  - No muro de crachás, logo depois do crachá do Hermes: `[![Syntraq](https://img.shields.io/github/v/release/DiogoMMP/Syntraq?filter=v*&label=Syntraq)](CHANGELOG.md)`.
  - Em cada título de plugin, o crachá `[![versão](…?filter=<plugin>-v*…)](plugins/<plugin>/CHANGELOG.md)` passa a `[![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2F<plugin>%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](CHANGELOG.md)`.
  - Na árvore, depois da linha de `AGENTS.md`: `├── CHANGELOG.md                      # as versões do Syntraq e, no fim, o histórico antigo de cada plugin`, alinhado com as vizinhas.
  - *Contribuir → Versões* passa a: `- **Versões** — o Syntraq tem a sua, em \`metadata.version\` no \`.claude-plugin/marketplace.json\`, e cada plugin a sua, no \`plugins/<plugin>/.claude-plugin/plugin.json\`. Num PR que muda plugins, um só commit \`chore(release): release Syntraq X.Y.Z\` sobe os plugins alterados e o Syntraq e escreve a secção nova do \`CHANGELOG.md\` (\`commit-push\` trata disso). O merge cria a tag \`vX.Y.Z\` e a release.`
- Os 6 `plugins/<plugin>/README.md`: na linha 3, o mesmo crachá dinâmico do plugin, com o link `../../CHANGELOG.md`; a linha `As mudanças de cada versão estão no [CHANGELOG](CHANGELOG.md).` passa a `As mudanças de cada versão estão no [CHANGELOG do Syntraq](../../CHANGELOG.md), em \`### <plugin> X.Y.Z\`.` (com o nome do plugin).
- `AGENTS.md`:
  - *Commands*: as duas linhas de `release_plugins.py` passam a `- \`python scripts/release.py\` — show the tag and release the release workflow would create for each Syntraq version in CHANGELOG.md (\`--publish\` creates them; CI does it on main)` e `- \`python scripts/test_release.py\` — its tests`; a linha do `--base` passa a `… — also check that every changed plugin has a bumped version and that the Syntraq version and CHANGELOG.md follow (CI runs it on PRs; the hook does not)`.
  - *CI*: `.github/workflows/release.yml creates the tags and releases on every push to main that changes a CHANGELOG or a plugin.json` passa a `.github/workflows/release.yml creates the Syntraq tag and release on every push to main that changes CHANGELOG.md or .claude-plugin/marketplace.json`.
  - *Architecture*: a linha `CHANGELOG.md   # the plugin's versions…` dentro de `plugins/<plugin>/` sai; na raiz, depois de `.claude-plugin/marketplace.json`, `CHANGELOG.md                        # the Syntraq versions, newest first, then the old per-plugin history (Portuguese)`; o comentário de `.claude-plugin/marketplace.json` passa a `# the catalogue: one entry per plugin, with its description; metadata.version is the Syntraq version`.
  - *Git workflow → Versions* passa a: `- **Versions:** the Syntraq marketplace has its own semver in \`metadata.version\` of \`.claude-plugin/marketplace.json\`, and each plugin keeps its own in \`plugins/<plugin>/.claude-plugin/plugin.json\` (clients use it to update). A PR that changes plugins has one \`chore(release): release Syntraq X.Y.Z\` commit before the PR that bumps every changed plugin and the Syntraq version (by the largest plugin bump) and adds the \`## X.Y.Z (YYYY-MM-DD)\` section, with a \`### <plugin> A.B.C\` per changed plugin, at the top of the root \`CHANGELOG.md\` (format in \`docs/releasing.md\`). Patch: fixes and tuning. Minor: a new skill, behaviour or supported harness. Major: a change that makes users act differently — a skill renamed or removed, a changed record layout, a newly required config.`
- `docs/releasing.md`: substituir todo o ficheiro por:

````markdown
# Versões e lançamentos

O Syntraq tem uma versão, em `metadata.version` no `.claude-plugin/marketplace.json`, e cada plugin tem a sua, em `plugins/<plugin>/.claude-plugin/plugin.json`. Os agentes usam a versão de cada plugin para saber se há atualização; a do Syntraq dá nome a cada lançamento. Ambas seguem [semver](https://semver.org/lang/pt-BR/):

| Sobe | Quando | Exemplo |
| :--- | :--- | :--- |
| **Patch** (1.3.4 → 1.3.5) | Correções e afinações que não mudam a forma de usar o plugin | uma regra corrigida, um modelo por defeito |
| **Minor** (1.4.0 → 1.5.0) | Uma skill nova, um comportamento novo, uma IA nova suportada | a `review-pr` |
| **Major** (1.7.0 → 2.0.0) | Uma mudança que obriga quem usa a fazer algo diferente | uma skill renomeada ou removida, um formato de registos alterado, uma configuração nova obrigatória |

O Syntraq sobe tanto quanto a maior subida dos plugins do mesmo PR: um plugin minor e outro patch dão um Syntraq minor. Uma mudança só ao repositório (scripts, documentação, CI) não sobe nenhuma versão.

## Como se lança

1. O trabalho vive numa `feature/<slug>`, `fix/<slug>` ou `docs/<slug>`.
2. Antes do PR, um só commit `chore(release): release Syntraq X.Y.Z` sobe a versão de cada plugin alterado (só esses), a do Syntraq, e escreve a secção nova no topo do `CHANGELOG.md` da raiz, no formato abaixo. A `commit-push` escreve-a com a skill `release-notes`. Depois de subir as versões, `python scripts/sync_manifests.py` atualiza os manifestos dos outros agentes, que entram no mesmo commit. O CI recusa um PR que mude um plugin sem subir a sua versão (exceto o `README.md` e a pasta `evals/` do plugin), que suba um plugin sem subir o Syntraq, ou cuja secção nova não liste esse plugin com a versão nova; à mão, `python scripts/lint_skills.py --base origin/main`.
3. O PR entra na `main` com merge commit. A `main` é o que se instala: quem já tem o marketplace recebe as versões novas com `/plugin marketplace update syntraq`.
4. Depois do merge, a Action `release` cria a tag `vX.Y.Z` e a GitHub Release `Syntraq X.Y.Z`, marcada como a mais recente, com o texto da secção. Se falhar, corre-se outra vez em *Actions → release → Run workflow*, e só cria o que falta. À mão, `python scripts/release.py` mostra o que seria criado.

## O CHANGELOG

O `CHANGELOG.md` da raiz, em português de Portugal, tem uma secção por versão do Syntraq, da mais recente para a mais antiga. Termos técnicos, nomes de skills, comandos e caminhos ficam como estão.

```markdown
# Histórico de versões — Syntraq

Mudanças de cada versão do Syntraq, da mais recente para a mais antiga. Cada versão diz que plugins mudaram e para que versão.

## X.Y.Z (AAAA-MM-DD)

<parágrafo de abertura: o que esta versão faz por quem usa, a maior mudança primeiro>

### <plugin> A.B.C

- **<frase que diz o que funciona agora>.** <o que estava mal ou faltava, e porquê>. (#N)

### Manutenção

- **<mudança no repositório que quem usa nota>.** <porquê>. (#N)
```

- O título é `# Histórico de versões — Syntraq`, com travessão.
- O cabeçalho de versão é exatamente `## X.Y.Z (AAAA-MM-DD)`, com a versão do Syntraq e a data do commit da `main` onde entrou.
- Um `### <plugin> A.B.C` por plugin que mudou, com a versão nova do plugin, pela ordem do catálogo. Dentro de um plugin, quando a versão mexe em duas ou mais skills, um `#### <skill>` por skill; quando mexe numa só, os pontos vêm logo a seguir. Scripts, referências partilhadas e manifestos vão em `### Manutenção`, no fim.
- `(#N)` é o número do PR; sem PR, o ponto termina sem parênteses.
- Voz ativa e concreta, para quem usa ("A skill pergunta agora…"), sem descrever internals.
- Uma skill nova tem um ponto com o que ela faz.
- O histórico de antes do Syntraq 1.0.0, quando cada plugin tinha as suas notas, fica no fim, depois de `## Antes do Syntraq 1.0.0`; não se acrescenta nada lá.
- O lint verifica o título, os cabeçalhos, que a primeira secção é a versão do Syntraq, que cada `### <plugin> A.B.C` dessa secção é a versão do `plugin.json`, a ordem decrescente e que nenhuma secção está vazia. Corrigir o texto de uma versão antiga não é uma versão nova.
````

- `docs/testing.md`:
  - O ponto **CHANGELOG** passa a: `- **CHANGELOG** — o mesmo lint verifica o \`CHANGELOG.md\` da raiz: o título, os cabeçalhos \`## X.Y.Z (AAAA-MM-DD)\`, a primeira secção igual a \`metadata.version\` do \`.claude-plugin/marketplace.json\`, cada \`### <plugin> A.B.C\` dessa secção igual ao \`plugin.json\`, a ordem decrescente e nenhuma secção vazia. O histórico depois de \`## Antes do Syntraq 1.0.0\` não é verificado.`
  - O ponto **Salto de versão** passa a: `- **Salto de versão** — \`python scripts/lint_skills.py --base origin/main\` exige que cada plugin alterado desde a base (exceto o \`README.md\` e a pasta \`evals/\` do plugin) tenha uma versão maior, que o Syntraq suba quando algum plugin sobe, e que a secção de topo do \`CHANGELOG.md\` liste cada plugin subido com a versão nova. O CI corre-o nos PRs; o hook não.`
  - A frase do CI (linha 3) fica igual.
- `.github/PULL_REQUEST_TEMPLATE.md`: `**Plugins afetados:** <!-- ex.: git-workflow 1.7.0 → 1.8.0 -->` passa a `**Versões:** <!-- ex.: Syntraq 1.0.0 → 1.1.0 (git-workflow 1.9.0 → 1.10.0) -->`; o ponto da checklist `A versão de cada plugin alterado subiu num commit \`chore(release)\` à parte (patch, minor ou major, conforme o \`AGENTS.md\`)` passa a `A versão de cada plugin alterado e a do Syntraq subiram no commit \`chore(release): release Syntraq X.Y.Z\`, com a secção nova no \`CHANGELOG.md\` da raiz (patch, minor ou major, conforme o \`AGENTS.md\`)`.

### Fase 6 — Registo

`RESULT.md` nesta pasta e a linha da F0006 no índice `docs/changes/features/README.md`, no formato das linhas da F0001–F0005 (estado `implementada`, data, branch `feature/marketplace-releases`, *Em aberto* com o resumo do RESULT §2, incluindo que a fase F — confirmar a `v1.0.0` e apagar as releases antigas — fica para depois do merge).

## 4. Verificação

Linha de base em `main` (`a07e899`): `test_lint_skills` 70, `test_release_plugins` 8, `test_run_evals` 19, `test_session_timeline` 26, `test_sync_manifests` 30; `lint_skills.py`, `sync_manifests.py --check` e `claude plugin validate .` passam.

Passa quando:

- `python scripts/test_lint_skills.py` e `python scripts/test_release.py` passam (com os testes da fase 2 e da fase 3), e os outros três ficheiros de testes continuam a passar;
- `python scripts/lint_skills.py` dá `OK: no problems found.` e `python scripts/lint_skills.py --base origin/main` também (nenhum plugin sobe neste PR);
- `python scripts/release.py` mostra `v1.0.0 -> <commit>` e `1 release(s) to create (dry run; pass --publish to create them).` (antes do merge, o commit é o da branch; depois do merge, a Action usa o da `main`);
- `python scripts/sync_manifests.py --check` e `claude plugin validate .` passam;
- o `CHANGELOG.md` da raiz tem as 999 linhas de histórico dos plugins, sem perder nenhum `(#N)` nem nenhuma versão (contar os `#### ` por plugin = os `## ` de cada CHANGELOG apagado).

**Como testar (o PR):**

1. `python scripts/test_release.py` e `python scripts/test_lint_skills.py` → OK.
2. `python scripts/release.py` → `v1.0.0 -> …` e uma release por criar.
3. Muda `metadata.version` para `1.0.1` sem mexer no CHANGELOG e corre `python scripts/lint_skills.py` → `the first section is 1.0.0 but metadata.version is 1.0.1`; desfaz.
4. Muda a versão do `plugins/study/.claude-plugin/plugin.json` para `1.5.0`, commita numa branch de teste e corre `python scripts/lint_skills.py --base origin/main` → os dois problemas novos (`metadata.version` e `### study 1.5.0`); descarta a branch.
5. Abre o `CHANGELOG.md` → a secção 1.0.0 e, depois de *Antes do Syntraq 1.0.0*, os 6 plugins com as suas versões.
6. Abre o `README.md` no GitHub da branch → o crachá `Syntraq` (sem release ainda: `no releases`) e o crachá de versão de cada plugin a ler o `plugin.json`.

## 5. Riscos

- **Perder texto ao mover o histórico.** A transformação só mexe nos `#` do início das linhas. Validação: contagem de `####` por plugin igual às secções dos CHANGELOGs apagados, e `git diff --stat` com o mesmo número de linhas de texto (menos os títulos e introduções).
- **A Action cria a release no commit errado ou duas vezes.** `entry_commits` usa o primeiro commit first-parent com a versão, como hoje, e `publish` salta tags e releases que já existem. Validação: `test_entry_commits_first_appearance`, `test_plan_skips_existing_tag`.
- **A `v1.0.0` não fica como "Latest"** por haver releases antigas mais recentes. `--latest` força-a. Validação: `test_publish_latest_only_for_newest`; depois do merge, `gh release view --json isLatest`… (fase F).
- **O filtro `v*` do crachá apanha tags antigas.** As antigas começam pelo nome do plugin (`dev-tools-v…`), não por `v`. Validação: o crachá no README depois da `v1.0.0`.
- **O crachá dinâmico depende do `raw.githubusercontent.com`**, que tem cache de alguns minutos. Mostra a versão da `main` com algum atraso, nunca uma errada.
- **Apagar as releases antigas parte links externos.** Decidido pelo utilizador; feito só depois de a `v1.0.0` existir.
- **`check_versions` falha nos PRs antigos ainda abertos.** Não há nenhum aberto (`gh pr list`).

## 6. Plano de entrega — PRs

| PR | Funcionalidade | Branch | Base | Fases | Inventário | Linhas revisíveis | Ficheiros | Depende de | Onda |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Uma versão, um CHANGELOG e uma release para o Syntraq inteiro | `feature/marketplace-releases` | `main` | 1–6 | A–E | ~330 (scripts ~120, testes ~150, documentação ~60); ~1000 linhas de histórico movidas à parte | ~24 (CHANGELOG novo e 6 apagados, catálogo, 2 scripts e 2 apagados, 2 testes, 2 workflows, README, 6 READMEs de plugin, AGENTS, releasing, testing, template de PR, 3 registos) | — | 1 |

Ordem dos commits:

1. `feat(release): keep one CHANGELOG and one version for the marketplace` — fases 1 e 2 (o CHANGELOG da raiz, os CHANGELOGs dos plugins apagados, `metadata.version`, o lint e os seus testes).
2. `feat(release): release the marketplace as one version` — fases 3 e 4.
3. `docs: show the Syntraq release and read plugin versions from plugin.json` — fase 5.
4. `docs(release): record F0006` — fase 6.
5. Depois de abrir o PR: `chore(release): link the 1.0.0 notes to #N` — fora do implementador.

Nenhum plugin sobe de versão neste PR: só mudam os seus `README.md` e `CHANGELOG.md`, isentos.

## 7. Fora de âmbito

- **Fase F, depois do merge (agente principal):** confirmar a release `v1.0.0` como "Latest" e apagar as 58 releases e tags `<plugin>-vX.Y.Z` com `gh release delete <tag> --cleanup-tag --yes`, uma a uma, listando-as antes.
- **As skills `commit-push` e `release-notes`** já seguem as regras do repositório (`AGENTS.md`, `docs/releasing.md`); não mudam.
- **Os registos antigos** (`docs/changes/`) que falam dos CHANGELOGs por plugin descrevem o que foi feito na altura; não se reescrevem.
- **Propagar a versão do Syntraq aos catálogos gerados** (Codex, Cursor): os seus formatos não têm um campo de versão confirmado.
