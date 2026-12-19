# F0006 — RESULT

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| PR | 1 de 1, branch `feature/marketplace-releases` (de `main`) |
| Estado | implementada, por commitar (nenhum commit, push ou PR feito pelo implementador); a fase F (depois do merge) fica para o agente principal |
| Build / gate | `python scripts/lint_skills.py`, `python scripts/lint_skills.py --base origin/main`, `python scripts/release.py`, `python scripts/sync_manifests.py --check`, `claude plugin validate .`. Linha de base em `main` (`a07e899`), segundo a spec: `test_lint_skills` 70, `test_release_plugins` 8, `test_run_evals` 19, `test_session_timeline` 26, `test_sync_manifests` 30; lint, `--check` e `validate` passam. Não vi a linha de base a correr: parti dos números da spec |
| Testes | `test_lint_skills.py` 78 OK (8 novos: 5 do CHANGELOG e 3 do salto de versão; os 10 `test_changelog_*` antigos foram reescritos); `test_release.py` 11 OK (todos novos, no lugar dos 8 de `test_release_plugins.py`); `test_run_evals.py` 19, `test_session_timeline.py` 26 e `test_sync_manifests.py` 30 OK, inalterados |
| Commits | nenhum (por pedido); a divisão em 4 commits está na spec §6 |

## 1. O que ficou fechado

- **A** — `CHANGELOG.md` na raiz (novo): a secção 1.0.0 e o histórico dos 6 plugins depois de `## Antes do Syntraq 1.0.0`; os 6 `plugins/<plugin>/CHANGELOG.md` apagados; `metadata.version` `1.0.0` no `.claude-plugin/marketplace.json`.
- **B** — `scripts/lint_skills.py` (`check_changelog`, `release_lines`, `marketplace_version`, `check_versions` alargado) e `scripts/test_lint_skills.py`.
- **C** — `scripts/release.py` e `scripts/test_release.py` novos, `release_plugins.py` e `test_release_plugins.py` apagados; `release.yml` (paths e comando) e o passo de testes do `lint.yml`.
- **D** — crachás e documentação: `README.md`, os 6 `plugins/<plugin>/README.md`, `AGENTS.md`, `docs/releasing.md`, `docs/testing.md`, `.github/PULL_REQUEST_TEMPLATE.md`.
- **E** — este RESULT e a linha da F0006 no índice.
- **F** — não feita (é depois do merge, do agente principal).

## 2. Pontos que precisam de decisão

- **A spec diz 999 linhas de histórico, mas os 6 CHANGELOGs têm 831 linhas** (`wc -l`: 133, 178, 234, 29, 77, 180). O `CHANGELOG.md` novo tem 845 linhas, das quais 831 menos os 6 títulos e introduções (o resto é o cabeçalho e a secção 1.0.0). Nada se perdeu (ver §5), por isso tratei o 999 como um erro de contagem da spec. Consequência: nenhuma, mas a frase de §4 «999 linhas» não se pode confirmar à letra.
- **Linha em branco entre `### <plugin>` e o primeiro `#### X.Y.Z` do histórico.** A spec diz «uma linha vazia, `### <plugin>`, e depois o conteúdo», que li à letra: não há linha em branco a seguir ao `### <plugin>`. Renderiza bem. Consequência: se se preferir a linha em branco depois do título (como no resto do ficheiro), é uma linha por plugin no `CHANGELOG.md` e nada mais muda.
- **`AGENTS.md`, secção *CI*** (ronda 1: passou a «except for its README and evals/»). A exceção do `CHANGELOG.md` dentro de cada plugin voltou ao código na ronda 2 (ver *Review round 2*), por isso o `AGENTS.md` e a documentação dizem «README e evals/» e o código também isenta o `CHANGELOG.md`, só para que apagar os CHANGELOGs dos plugins neste PR não conte como mudança. Consequência: nenhuma para quem usa; a frase dos documentos descreve a regra geral.
- **A secção 1.0.0 não passa pelo `check_versions`** (nenhum plugin sobe neste PR), por isso o `### <plugin> A.B.C` só é exigido do PR seguinte em diante. É o que a spec quer.

## 3. Desvios do plano aprovado

- **`docs/testing.md`, o ponto *Tags e releases*** também falava de `release_plugins.py` e `test_release_plugins.py`, e a spec não o lista. Mudei-o só nos nomes dos scripts e na ideia (uma tag e uma release por versão do Syntraq), porque deixá-lo apontava para um script apagado.
- **Um ajudante a mais, `top_section_lines(lines)`** em `lint_skills.py`: devolve as linhas (com o número de linha) da primeira secção, fora de blocos de código. É usado pelo passo 8 de `check_changelog` e por `check_versions`; a spec descrevia a mesma lógica nos dois sítios sem a nomear.
- **`check_changelog`, passo 8:** só compara a versão com o `plugin.json` quando este tem uma versão válida (se não tiver, o `check_manifests` reporta). A spec não cobria esse caso.
- **`publish` em `release.py`:** a release mais recente é calculada com `max` sobre a versão em inteiros, sem importar `version_tuple`, para manter a lista de imports da spec.
- **Testes de `release.py`:** 11 em vez dos 9 nomeados na spec; mantive `test_publish_existing_release_skipped` e `test_main_dry_run` do ficheiro antigo.
- **Fins de linha:** os ficheiros existentes mantêm o seu (os `.md`, os scripts e `lint.yml` em CRLF, `release.yml` em LF); `scripts/release.py` e `scripts/test_release.py` novos em CRLF, como os scripts que substituem; `CHANGELOG.md` em LF, por especificação. Com `core.autocrlf=true` o git avisa («LF will be replaced by CRLF») nos ficheiros em LF; é ruído da configuração.
- **Passo 4 de «Como testar»** (commit numa branch de teste): não feito, por instrução; ver §4 e §5.
- **Aprovados pelo utilizador na revisão (ronda 1), para além da spec:** (a) [revertido na ronda 2: a isenção do `CHANGELOG.md` dentro de cada plugin continua em `check_versions`, como diz a spec] o `AGENTS.md` (*CI*) passa a «except for its README and evals/»; (b) um plugin novo (sem `plugin.json` na base, com versão válida no disco) conta como subido, por isso exige a subida do Syntraq e o `### <plugin> <versão>` na secção de topo; (c) `top_section_lines` só começa numa linha `## X.Y.Z (AAAA-MM-DD)` válida, para um primeiro cabeçalho malformado não gerar erros em cascata; (d) `entry_commits` limita o `rev-list` ao `.claude-plugin/marketplace.json`: o commit de merge que traz a versão continua a aparecer (coberto por `test_entry_commits_merge_commit`), por isso não foi preciso manter o histórico completo.

## 4. Ainda não verificado

- **Passo 4 de «Como testar»** (`plugin.json` do `study` a 1.5.0, `--base origin/main` → os dois problemas novos): não corrido sem commit nem branch. Cobertura equivalente: `test_versions_marketplace_not_bumped` e `test_versions_plugin_missing_from_changelog`, que montam um repositório temporário com a base e a cabeça e esperam exatamente esses dois problemas. Falta correr o passo à mão, numa branch de teste.
- **`python scripts/release.py` na branch:** sem commit, o repositório real mostra `Syntraq 1.0.0: no commit on the first-parent history of HEAD has this version in metadata.version` (esperado: a versão ainda só existe no disco). Corri-o num clone local temporário fora do repositório, com os ficheiros novos commitados lá, e deu `v1.0.0 -> e8966af` e `1 release(s) to create (dry run; …)`. Falta vê-lo no repositório real depois do commit 1.
- **`python scripts/lint_skills.py --base origin/main`** deu OK enquanto não havia commits, mas isso não provava nada: o `--base` lê commits, e com a branch igual à `main` o diff é vazio. Só com os 4 commits falhou (6 × «changed but its version is still»), o que levou à ronda 2.
- **Crachás no GitHub** (passo 6): precisam da branch no GitHub; o crachá `Syntraq` mostra `no releases` até haver a `v1.0.0`. Não vi nenhum renderizado.
- **A Action `release`** e o passo novo do `lint.yml` não foram vistos a correr. Precisam do PR e do merge.
- **O `(#N)` da secção 1.0.0** fica por trocar pelo número do PR (commit 5 da spec, fora do implementador).
- **Fase F** (confirmar `v1.0.0` como *Latest* e apagar as 58 releases e tags antigas): do agente principal, depois do merge.

## 5. Como correr a verificação

- (números da implementação inicial; os finais estão em *Review round 1*) `python scripts/test_lint_skills.py` → `Ran 78 tests`, OK, saída 0.
- `python scripts/test_release.py` → `Ran 11 tests`, OK, saída 0.
- `python scripts/test_run_evals.py` (19), `test_session_timeline.py` (26) e `test_sync_manifests.py` (30) → OK, saída 0.
- `python scripts/lint_skills.py` → `OK: no problems found.`, saída 0. Antes de editar os READMEs e a documentação (fase 5) dava 18 `[links] broken link` para os CHANGELOGs apagados, como esperado.
- `python scripts/lint_skills.py --base origin/main` → `OK: no problems found.`, saída 0.
- `python scripts/sync_manifests.py --check` → `OK: manifests in sync.`, saída 0.
- `claude plugin validate .` → `Validation passed`, saída 0.
- Texto do histórico preservado: 58 `#### ` no `CHANGELOG.md` = 12 + 10 + 3 + 17 + 12 + 4 `## ` dos 6 CHANGELOGs apagados; 207 `(#N)` = 206 dos antigos + o da secção 1.0.0; e todas as linhas não vazias dos 6 CHANGELOGs antigos (a partir do primeiro `## `, com os `#` do início a ganhar mais dois) existem no novo (0 em falta; comparado com `git show HEAD:…`).
- «Como testar» 1: os dois testes → OK. 2: ver §4 (no clone temporário, `v1.0.0 -> e8966af`). 3: com `metadata.version` a `1.0.1` o lint deu `CHANGELOG.md:5: [changelog] the first section is 1.0.0 but metadata.version is 1.0.1: add a '## 1.0.1 (YYYY-MM-DD)' section at the top`; desfeito, o lint voltou a `OK`. 4: ver §4. 5: `CHANGELOG.md` aberto: secção 1.0.0 e, depois de `## Antes do Syntraq 1.0.0`, os 6 plugins pela ordem do catálogo, cada um com o seu `### <plugin>` e os `#### X.Y.Z`. 6: ver §4.

## 6. Inventário de alterações

- `.claude-plugin/marketplace.json` — alterado: `metadata.version` `1.0.0`.
- `CHANGELOG.md` — novo: histórico do Syntraq e, no fim, o dos 6 plugins.
- `plugins/{git-workflow,dev-tools,project-docs,knowledge-base,study,reports}/CHANGELOG.md` — apagados (6).
- `scripts/lint_skills.py` — alterado: `check_changelog`, `release_lines`, `marketplace_version`, `top_section_lines`, constantes novas, `check_versions` e a ajuda de `--base`; `check_changelogs` apagada.
- `scripts/test_lint_skills.py` — alterado: ajudantes, `ChangelogTests` reescritos e 5 novos, 3 testes de versões novos.
- `scripts/release.py` — novo (no lugar de `scripts/release_plugins.py`, apagado).
- `scripts/test_release.py` — novo (no lugar de `scripts/test_release_plugins.py`, apagado).
- `.github/workflows/release.yml` — alterado: `paths` e comando.
- `.github/workflows/lint.yml` — alterado: passo `Release script tests`.
- `README.md` — alterado: crachá `Syntraq`, crachás de versão dos 6 plugins, árvore, *Versões*.
- `plugins/<plugin>/README.md` (6) — alterados: crachá na linha 3 e a frase final do CHANGELOG.
- `AGENTS.md` — alterado: *Commands*, *CI*, *Architecture*, *Versions*.
- `docs/releasing.md` — substituído por inteiro (texto da spec).
- `docs/testing.md` — alterado: *CHANGELOG*, *Salto de versão* e *Tags e releases*.
- `.github/PULL_REQUEST_TEMPLATE.md` — alterado: *Versões* e o ponto da checklist.
- `docs/changes/features/F0006-marketplace-releases/RESULT.md` — novo (este ficheiro).
- `docs/changes/features/README.md` — alterado: a linha da F0006.

## Review round 1

Corrigidos os 7 pontos da revisão, na working tree, sem commits.

1. `AGENTS.md` (*CI*) passa a «except for its README and evals/». A parte de `check_versions` deixar de isentar `CHANGELOG.md`, e o teste `test_versions_plugin_changelog_not_exempt`, foram um erro da instrução e revertidos na ronda 2.
2. `test_plan_ignores_archive` tem agora uma secção `## 0.9.0 (2025-12-01)` com corpo dentro do arquivo. Prova: com `release_lines()` retirado de `plan()`, `python scripts/test_release.py` → `FAIL: test_plan_ignores_archive`, `Ran 20 tests`, `FAILED (failures=1)`; restaurado → `Ran 20 tests`, OK.
3. Plugin novo conta como subido em `check_versions`. `test_versions_new_plugin_passes` foi substituído por `test_versions_new_plugin_requires_syntraq_bump` (sem subida: os dois problemas; com `metadata.version` 1.0.1 e `### q 1.0.0`: nada).
4. `top_section_lines` só começa em `CHANGELOG_HEADING`. Teste: `test_changelog_malformed_top_heading_does_not_cascade`.
5. Novos em `test_release.py`: `test_publish_latest_for_newest_in_any_order`, `test_publish_existing_tag_missing_release`, `test_publish_missing_tag_existing_release`, `test_publish_release_failure_is_reported`, `test_main_publish_errors_exit_1`, `test_main_nothing_to_release`, `test_entry_commits_skips_invalid_and_versionless`, `test_entry_commits_revert_keeps_first_appearance` e, a mais, `test_entry_commits_merge_commit`.
6. `release.py`: `git(..., check=False)` usado no `rev-list` (limitado ao manifesto) e no `tag -l`; `newest` usa `version_tuple`. `check_changelog` calcula `version_tuple(version)` uma vez (`valid_version`).
7. Novos em `test_lint_skills.py`: `test_versions_base_without_syntraq_version`, `test_versions_head_syntraq_version_missing`, `test_versions_plugin_only_in_older_section`, `test_changelog_older_section_plugin_heading_ignored`.

Gate depois da última alteração (todos saída 0): `python scripts/test_lint_skills.py` Ran 83 OK; `test_release.py` Ran 20 OK; `test_run_evals.py` Ran 19 OK; `test_session_timeline.py` Ran 26 OK; `test_sync_manifests.py` Ran 30 OK; `python scripts/lint_skills.py` e `--base origin/main` → `OK: no problems found.`; `python scripts/sync_manifests.py --check` → `OK: manifests in sync.`; `claude plugin validate .` → `Validation passed`.

Contagens finais: `test_lint_skills` 83 (13 novos face à linha de base de 70), `test_release` 20.

## Review round 2

O `--base origin/main` dava 6 problemas («<plugin> changed but its version is still X») depois dos 4 commits: este PR apaga `plugins/*/CHANGELOG.md`, e uma remoção conta como mudança. A afirmação anterior de que o `--base` passava neste PR só valia sem commits (o `--base` compara commits). A isenção do `CHANGELOG.md` dentro de cada plugin nunca devia ter saído.

1. `scripts/lint_skills.py`, `check_versions`: `parts[2] not in ("README.md", "CHANGELOG.md")` outra vez, com um comentário a dizer que os CHANGELOGs dos plugins foram removidos na 1.0.0 e apagar um não é uma mudança de plugin.
2. `test_versions_plugin_changelog_not_exempt` substituído por `test_versions_plugin_changelog_removed_passes` (a base tem `plugins/p/CHANGELOG.md`, a cabeça apaga-o, a versão do plugin não muda → `[]`). Sem a isenção: `FAIL: test_versions_plugin_changelog_removed_passes`, `Ran 83 tests`, `FAILED (failures=1)`. Com ela: `Ran 83 tests`, OK.
3. `AGENTS.md` e documentação ficam como estão (dizem «README e evals/»).

Gate depois da última alteração (todos saída 0): `test_lint_skills.py` Ran 83 OK; `test_release.py` Ran 20 OK; `test_run_evals.py` Ran 19 OK; `test_session_timeline.py` Ran 26 OK; `test_sync_manifests.py` Ran 30 OK; `python scripts/lint_skills.py` → `OK: no problems found.`; `python scripts/lint_skills.py --base origin/main` (com os 4 commits na branch e o script da working tree) → `OK: no problems found.`, saída 0; `python scripts/sync_manifests.py --check` → `OK: manifests in sync.`; `claude plugin validate .` → `Validation passed`.
