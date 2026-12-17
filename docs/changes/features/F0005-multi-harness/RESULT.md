# F0005 — RESULT

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| PR | 1 de 1, branch `feature/multi-harness` (de `main`) |
| Estado | implementada, por commitar (nenhum commit, push ou PR feito pelo implementador); os 6 commits `chore(release)` (minor de cada plugin) ficam por fazer |
| Build / gate | `python scripts/sync_manifests.py --check`, `python scripts/lint_skills.py`, `claude plugin validate .`, `claude plugin validate ./plugins/<plugin>` e `agy plugin validate ./plugins/<plugin> --strict` (6 plugins). Linha de base na `main` (`d5be922`), segundo a spec: testes do lint (70), `release_plugins` (8), `run_evals` (19), `session_timeline` (26) e o lint passam sem avisos; `claude plugin validate .` passa. Não voltei a correr a linha de base na `main`: corri os mesmos testes depois das alterações e os números batem |
| Testes | `test_sync_manifests.py` 30 OK (todos novos: 23 das fases 2 e 6 e 7 da revisão, ronda 1); `test_lint_skills.py` 70 OK; `test_release_plugins.py` 8 OK; `test_run_evals.py` 19 OK; `test_session_timeline.py` 26 OK |
| Commits | nenhum (por pedido); a divisão em 8 commits mais os bumps está na spec §6 |

## 1. O que ficou fechado

- **A** — `scripts/sync_manifests.py` novo (fases 1 e 6): manifestos, plugin nativo do Hermes, catálogos e a secção *Other harnesses*; `--check` só compara.
- **B** — `scripts/test_sync_manifests.py` novo, 30 testes (17 da fase 2, 6 da fase 6 e 7 da revisão, ronda 1).
- **C** — 26 ficheiros gerados: `plugin.json`, `.cursor-plugin/plugin.json`, `.hermes-plugin/plugin.yaml` e `.hermes-plugin/__init__.py` em cada um dos 6 plugins, mais `.agents/plugins/marketplace.json` e `.cursor-plugin/marketplace.json`.
- **D** — `.githooks/pre-commit` (corre o `--check` antes do lint) e `.github/workflows/lint.yml` (passos `Manifest sync tests` e `Manifests in sync`).
- **E** — documentação: *Instalação* e *Outros agentes*, árvore e créditos do `README.md` da raiz, a linha de instalação dos 6 READMEs de plugin, `AGENTS.md`, `docs/testing.md`, `docs/releasing.md`.
- **F** — a secção *Other harnesses* no fim dos 39 `SKILL.md`, gerada.
- **G** — este RESULT e a linha da F0005 no índice.

## 2. Pontos que precisam de decisão

- **As versões dos 6 plugins não foram subidas.** Por instrução, os `chore(release)` (dev-tools 1.7.0, git-workflow 1.9.0, knowledge-base 2.5.0, project-docs 1.1.0, reports 1.3.0, study 1.4.0) e as secções dos CHANGELOGs são feitos pelo agente principal. Consequência: até lá, `python scripts/lint_skills.py --base origin/main` falha no CI com "changed but its version is still"; e, depois de cada bump, é preciso correr `python scripts/sync_manifests.py` e juntar os manifestos gerados ao mesmo commit, senão o `--check` do hook e o `test_repo_is_in_sync` falham.
- **O `--check` do hook corre antes do lint.** Consequência: um commit com um manifesto do Claude alterado e os gerados por atualizar é recusado com `out of date: …` e a indicação de correr o script; não há aviso mais cedo.

## 3. Desvios do plano aprovado

- **Ordem das fases 3 e 7:** o `sync_manifests.py` já tinha a secção (fase 6) quando corri o script pela primeira vez, por isso os ficheiros das fases 3 e 7 saíram numa só corrida. Os commits 3 e 7 da spec separam-se por caminho (`git add` dos 26 ficheiros gerados, depois dos 39 `SKILL.md`); o `test_repo_is_in_sync` só passa com os dois.
- **Fase 8 feita junto com a 5:** as frases da fase 8 em `AGENTS.md` e `docs/testing.md` estão já na mesma linha que as da fase 5, escritas de uma vez.
- **Alinhamento das árvores:** na árvore do `README.md` da raiz, a linha `.agents/plugins/marketplace.json` leva 2 espaços (não 3) antes do `#`, para o comentário ficar na mesma coluna das vizinhas.
- **Fins de linha:** os ficheiros de texto existentes que alterei mantêm o fim de linha (os `.md` e o `lint.yml` em CRLF, o hook em LF). Os ficheiros gerados e os `SKILL.md` ficam em LF por especificação; o `git diff` mostra só as 16 linhas acrescentadas em cada `SKILL.md` (o git normaliza), por isso nada se reescreve.

## 4. Ainda não verificado

- Passo 9 de "Como testar", `python scripts/run_evals.py --skill commit-push --runs 1`: não corrido, custa dinheiro; é do agente principal. Prova que a secção *Other harnesses* não muda o comportamento no Claude Code.
- `python scripts/lint_skills.py --base origin/main`: só tem sentido depois dos commits e dos `chore(release)`.
- O hook de pre-commit não foi corrido (não se commitou); só corri o `--check` à mão.
- Não há Codex, Cursor nem Hermes nesta máquina: o catálogo do Codex (incluindo `category`), o `.cursor-plugin/` (local e catálogo), a instalação `hermes plugins install …/plugins/<plugin>` e os nomes das ferramentas da tabela não foram experimentados nos agentes; só o `test_hermes_init_registers_skills` (com um `ctx` falso) e o `agy plugin validate --strict` (Antigravity) os exercitam.
- O CI (`lint.yml`) não foi visto a correr.

## 5. Como correr a verificação

- `python scripts/test_sync_manifests.py` → `Ran 30 tests`, OK, saída 0.
- `python scripts/test_lint_skills.py` (70), `test_release_plugins.py` (8), `test_run_evals.py` (19), `test_session_timeline.py` (26) → todos OK.
- `python scripts/sync_manifests.py --check` → `OK: manifests in sync.`, saída 0.
- `python scripts/lint_skills.py` → `OK: no problems found.`, saída 0.
- `claude plugin validate .` e `claude plugin validate ./plugins/<plugin>` (6) → `Validation passed`, saída 0.
- `agy plugin validate ./plugins/<plugin> --strict` (6) → `[ok]`, saída 0; skills processadas: dev-tools 6, git-workflow 6, knowledge-base 7, project-docs 3, reports 6, study 11 (39).
- "Como testar" 1 a 2: testes OK (hoje 30, ver a revisão); `--check` em sincronia.
- "Como testar" 3: com a `version` de `project-docs` mudada para 1.0.2, `--check` saiu com 1 e listou `plugins/project-docs/plugin.json`, `plugins/project-docs/.cursor-plugin/plugin.json` e `plugins/project-docs/.hermes-plugin/plugin.yaml` (o `.hermes-plugin/plugin.yaml` também leva a versão, a spec só nomeava os dois primeiros); mudança desfeita com `git checkout`.
- "Como testar" 4 e 5: ver acima (`[ok]` e `Validation passed`).
- "Como testar" 6: os dois catálogos têm os 6 plugins com as versões e descrições do Claude (confirmado pelo `--check` e pelos testes; não abri os ficheiros um a um).
- "Como testar" 7: `plugins/git-workflow/skills/commit-push/SKILL.md` acaba na secção entre os marcadores (verificado pelo `--check` e `test_notes_*`).
- "Como testar" 8: apagada a linha `| Ask with …` do bloco de `commit-push` → `--check` saiu com 1 e listou só esse ficheiro; o script sem `--check` escreveu 1 ficheiro e o `SKILL.md` ficou igual à cópia (`cmp`).
- "Como testar" 9: ver §4.

## 6. Inventário de alterações

Novos:

- `scripts/sync_manifests.py`, `scripts/test_sync_manifests.py`
- `plugins/<plugin>/plugin.json`, `plugins/<plugin>/.cursor-plugin/plugin.json`, `plugins/<plugin>/.hermes-plugin/plugin.yaml`, `plugins/<plugin>/.hermes-plugin/__init__.py` (6 plugins)
- `.agents/plugins/marketplace.json`, `.cursor-plugin/marketplace.json`
- `docs/changes/features/F0005-multi-harness/RESULT.md`

Alterados:

- 39 × `plugins/<plugin>/skills/<skill>/SKILL.md` — secção *Other harnesses* no fim (16 linhas)
- `.githooks/pre-commit`, `.github/workflows/lint.yml`
- `README.md` (raiz), `AGENTS.md`, `docs/testing.md`, `docs/releasing.md`
- `plugins/<plugin>/README.md` (6) — linha de instalação noutros agentes
- `docs/changes/features/README.md` — linha da F0005

## Revisão, ronda 1

Sete achados menores corrigidos, sem commit, sem alterar a spec, versões nem CHANGELOGs.

1. **`source` fora do repositório** — `source_dir(entry)` (um só sítio para tirar o `./`) recusa um `source` absoluto ou com `..`: `SourceError("<marketplace>: source '<source>' is outside the repository")`; usado em `load_sources` e `expected_files`. Teste `test_source_outside_repo` (`../x`, `/abs/x`, `./plugins/../../x` → saída 2, nada escrito fora da raiz).
2. **`lint.yml`** — bloco `permissions: contents: read` ao nível do ficheiro.
3. **Docs** — `docs/testing.md` (frase do CI e linha do hook) e a árvore do `README.md` (`.githooks/`), nos fins de linha originais.
4. **Helper `read()`** dos testes lê bytes e descodifica UTF-8, para não esconder CRLF.
5. **`test_write_only_changes_stale`** põe um mtime antigo com `os.utime` antes da segunda corrida e confirma que se mantém.
6. **Testes apertados** — `test_check_missing_file` (conjunto de caminhos igual às chaves de `expected_files`), `test_check_reports_stale_and_writes_nothing` (linha `run python scripts/sync_manifests.py` e os três ficheiros inalterados), `test_write_then_check_in_sync` (`10 file(s) written.`), `test_source_errors` com `subTest` e a mensagem completa `sync_manifests: .claude-plugin/marketplace.json: not found`, `test_hermes_init_without_skills` com `assertRaisesRegex`.
7. **Robustez** — `read_json` converte `UnicodeDecodeError` (`not UTF-8`) e `OSError` (`cannot read: …`) em `SourceError`; `plugins` que não seja lista e entrada que não seja objeto dão `SourceError`; um `SKILL.md` que não é UTF-8 dá `<caminho>: not UTF-8`; um ficheiro gerado que não é UTF-8 conta como desatualizado. Testes: `test_plugins_not_a_list`, `test_plugin_entry_not_an_object`, `test_source_json_not_utf8`, `test_source_json_unreadable`, `test_skill_not_utf8`, `test_generated_file_not_utf8_is_stale` (mais o do ponto 1: 7 novos).

Comandos, depois da última alteração (todos com saída 0): `test_sync_manifests.py` → `Ran 30 tests`, OK; `test_lint_skills.py` 70, `test_release_plugins.py` 8, `test_run_evals.py` 19, `test_session_timeline.py` 26, todos OK; `sync_manifests.py --check` → `OK: manifests in sync.`; `lint_skills.py` → `OK: no problems found.`; `claude plugin validate .` e os 6 plugins → `Validation passed`; `agy plugin validate ./plugins/<plugin> --strict` → `[ok]` nos 6 (6, 6, 7, 3, 6 e 11 skills).
