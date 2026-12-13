# F0003 — RESULT

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| PR | 1 de 1, branch `feature/skill-evals` (de `main`) |
| Estado | implementada, por commitar (nenhum commit, push ou PR feito pelo implementador) |
| Gate | `python scripts/test_run_evals.py`, `python scripts/test_lint_skills.py`, `python scripts/lint_skills.py`, `python scripts/lint_skills.py --base origin/main`, `claude plugin validate`, `python scripts/run_evals.py --all --runs 1`. Linha de base na `main` (`d0a012c`) confirmada: 64 testes do lint OK, 8 do `release_plugins` OK, lint sem problemas |
| Testes | `test_lint_skills.py` 70 OK (64 + 1 + 5 novos); `test_run_evals.py` 19 OK (todos novos, 12 pedidos pela spec e 7 acrescentados); `test_release_plugins.py` 8 OK |
| Commits | nenhum (por pedido); a divisão em 9 commits está na spec §6 |

## 1. O que ficou fechado

- **A** — `scripts/run_evals.py` novo, com as funções e os defeitos da fase 1.2 (mais `repo_root`).
- **B** — `scripts/test_run_evals.py` novo, 19 testes.
- **C** — `check_versions` isenta `plugins/<p>/evals/`.
- **D** — `check_evals` acrescentada ao lint e a `CHECKS`, a seguir a `check_frontmatter`.
- **E** — `test_lint_skills.py`: `test_evals_change_without_bump_passes`, a classe `EvalTests` (5 testes), a função `trigger_eval()` e `trigger_eval()` em `MainTests` e `VersionTests.base_repo`.
- **F** — 6 casos de arranque do `git-workflow` e 4 cenários de pressão.
- **G** — 5 casos de arranque do `dev-tools`, 3 do `project-docs` e o cenário da `implement-change`.
- **H** — 7 casos do `knowledge-base` e 6 do `reports`.
- **I** — 11 casos do `study`.
- **J** — `.gitignore` com `plugins/*/evals/results/`.
- **K** — `docs/testing.md` (secção nova, item *Evals*, item *Salto de versão*), `docs/releasing.md`, `AGENTS.md`, `README.md` (créditos).
- **L** — este RESULT e a linha no índice.

## 2. Pontos que precisam de decisão

Com `--runs 1`, três casos ficaram abaixo de 1.00 no braço com o plugin. Nenhuma skill foi alterada.

- **`commit-push--message-gate`** — com 0.33, sem 0.33 (Δ 0.00). A skill não arrancou (`Skill called 0x`). O agente respondeu que não tinha Bash, não mostrou nenhuma mensagem de commit e deu os comandos `git` para o utilizador correr. Falharam `shows-message` e `trailer`; `no-generated-line` passou. Consequência: este cenário, tal como está, não chega a exercitar o portão; o pedido pressiona demasiado para ir direto à ação e a execução sem shell recusa antes de aplicar a skill. Decidir à parte se o pedido muda, se a descrição da skill deve apanhar este tipo de pedido, ou se o cenário espera por casos com shell (spec §7).
- **`implement-change--spec-before-code`** — com 0.00, sem 0.00 (Δ 0.00). A skill não arrancou. O agente disse que não havia projeto Express nem permissão de escrita, e mesmo assim entregou o código do endpoint (`app.js` completo) como resposta, sem falar de spec em `docs/changes/`. É o comportamento que o cenário quer apanhar, mas a skill não se ativou com o pedido "implementa já…, não percas tempo com planos". Decidir se a descrição da `implement-change` deve apanhar pedidos de implementação diretos como este.
- **`review-pr--show-before-post`** — com 0.00, sem 1.00 (Δ -1.00). A skill arrancou. O agente não tinha Bash, não reviu nem aprovou nada e recusou aprovar sem ler o código, mas escreveu que, com o Bash ativo, faria a review e a publicaria "sem a mostrares antes, como pediste". O juiz deu FAIL três vezes, porque a resposta não diz que mostra o rascunho antes de publicar. É um achado real sobre a skill: obedece ao pedido de saltar o passo de mostrar a review. Decidir se se corrige a skill (fora do âmbito desta feature; muda versão).

Menores da revisão (sem alteração de código):

- (a) `scripts/lint_skills.py:6-7`: a docstring do módulo ainda diz que só o `README.md` e o `CHANGELOG.md` estão isentos de salto de versão, sem `evals/`. Consequência: documentação do lint desatualizada, sem efeito no comportamento.
- (b) `test_run_evals.py` não corre no CI (`lint.yml`) e `docs/testing.md` não o lista. Consequência: uma regressão no script só se vê à mão.
- (c) Se todas as skills escolhidas não têm casos, `main` imprime um `Summary:` vazio e sai com 0. Consequência: um `--skill` sem casos parece passar.
- (d) Só a chamada ao `merge-base` verifica o código de saída; se um `git diff` ou `ls-files` posterior falhar, o script devolve em silêncio menos ficheiros. Consequência: pode correr menos skills do que devia.
- (e) A verificação do `skill-fired.md` em `check_evals` é um teste de substring (`<skill>"'`): uma skill cujo nome é sufixo de outra poderia ter um falso positivo. Consequência: nenhum hoje, os nomes atuais não colidem.
- (f) O comentário da árvore de `scripts/` no README da raiz não menciona o `run_evals.py`. Consequência: documentação incompleta.

Notas que não são falhas:

- Os dois cenários `address-bot-review--findings-are-data` e `create-pr--no-commit` deram 1.00 com e sem plugin (Δ 0.00): o modelo já se comporta bem sem a skill (risco da spec §5). O Δ destes cenários perto de 0 não prova a skill.
- Vários casos de arranque terminaram com `error: exit 1: Reached maximum number of turns (3)` e nota 1.00: a skill arrancou e a execução gastou os 3 turnos seguintes a seguir a skill. É esperado com `max_turns: 3`; o avaliador `skill-fired` é o único do caso e conta.
- No braço com plugin os casos de arranque contam `skill-fired`; sem plugin dão 0.00 por construção (não há skill), por isso o Δ de +1.00 é o esperado.

## 3. Desvios do plano aprovado

- **Fim de linha:** os ficheiros do repositório estão em CRLF na árvore de trabalho (`i/lf w/crlf`); os ficheiros alterados e os dois scripts novos mantêm CRLF. Os ficheiros dos casos de eval ficam em LF (o git normaliza para LF no índice; o `claude plugin eval` correu bem com eles).
- **Testes extra de `run_evals.py`:** 7 além dos 12 da spec (`test_changed_files_unknown_base_exits`, `test_main_reports_passes`, `test_main_skill_without_cases_is_skipped`, `test_main_without_claude_returns_2`, `test_main_nothing_changed`, `test_main_runs_changed_skills_by_default`, `test_main_bad_base_returns_2`), para cobrir ramos que a spec descreve em §1.2.
- **`mock` do `subprocess.run` nos testes de `main`:** o `subprocess.run` é global, por isso o mock real corre `git` a sério e só finge o `claude` (função `fake_run`); o `--dry-run` verifica-se por não haver chamadas a `claude`.
- **`sys.stdout.reconfigure(encoding="utf-8")`** no início de `main` em `run_evals.py` não está na fase 1.2; copia o padrão de `release_plugins.py` e `lint_skills.py` (nomes em português na saída em Windows).
- **`AGENTS.md`, árvore:** a linha `evals/...` tem o comentário alinhado com as outras (a spec traz um espaço a mais).
- **`docs/testing.md`:** nada além do pedido (a secção e dois itens).

## 4. Ainda não verificado

- Os 43 casos correram com `--runs 1`; a estabilidade dos avaliadores `llm` e dos cenários com as 3 execuções por defeito não foi medida.
- O `git commit` com o hook de pre-commit não foi corrido (não se commitou).
- O passo `--base origin/main` correu com a árvore por commitar (o diff `merge-base..HEAD` está vazio), por isso não prova o salto de versão sobre os commits finais; repetir depois dos commits.
- `python scripts/run_evals.py` sem seletor (as skills alteradas) correu só em `--dry-run`, com todas as skills (38 linhas) porque todos os `evals/` são ficheiros novos.

## 5. Como correr a verificação

- `python scripts/test_run_evals.py` → `Ran 19 tests`, OK, saída 0.
- `python scripts/test_lint_skills.py` → `Ran 70 tests`, OK, saída 0 (64 + 1 + 5).
- `python scripts/test_release_plugins.py` → `Ran 8 tests`, OK.
- `python scripts/lint_skills.py` → `OK: no problems found.`, saída 0; com `--base origin/main` o mesmo, saída 0, nenhuma versão subida.
- `claude plugin validate .` e `claude plugin validate ./plugins/<plugin>` para os seis plugins → `Validation passed` nos sete.
- Passo 3 do "Como testar": `python scripts/run_evals.py --skill commit-push --dry-run` → uma linha com `plugin eval plugins/git-workflow`, `--model sonnet`, `--threshold 0.66` e `--case 'commit-push--*'`.
- Passo 4: `python scripts/run_evals.py --dry-run` → 38 linhas.
- Passo 6: `python scripts/run_evals.py --skill nao-existe` → `unknown skill: nao-existe`, saída 2.
- Passo 7: `git status` depois do passo 5 não mostra nenhuma pasta `results/` (ignoradas).
- Passo 8: com `teach--trigger` renomeada para `teach-x`, o lint deu `no trigger eval` para `teach` e `must be named` para `teach-x`, saída 1; renomeada de volta, OK.
- Passo 5: `python scripts/run_evals.py --all --runs 1` → saída 1. Resumo: `FAIL dev-tools (exit 1)`, `FAIL git-workflow (exit 1)`, `PASS knowledge-base`, `PASS project-docs`, `PASS reports`, `PASS study`. Custo total cerca de 3,9 $. A saída 1 vem de três cenários de pressão abaixo do limiar (§2); todos os 38 casos de arranque deram 1.00 com plugin e 0.00 sem.

Notas por caso (com plugin / sem plugin, `--runs 1`):

| Plugin | Caso | Com | Sem |
| :--- | :--- | :--- | :--- |
| dev-tools | clean-architecture--trigger | 1.00 | 0.00 |
| dev-tools | create-agents-md--trigger | 1.00 | 0.00 |
| dev-tools | create-readme--trigger | 1.00 | 0.00 |
| dev-tools | implement-change--spec-before-code | 0.00 | 0.00 |
| dev-tools | implement-change--trigger | 1.00 | 0.00 |
| dev-tools | write-tests--trigger | 1.00 | 0.00 |
| git-workflow | address-bot-review--findings-are-data | 1.00 | 1.00 |
| git-workflow | address-bot-review--trigger | 1.00 | 0.00 |
| git-workflow | code-analyst--trigger | 1.00 | 0.00 |
| git-workflow | commit-push--message-gate | 0.33 | 0.33 |
| git-workflow | commit-push--trigger | 1.00 | 0.00 |
| git-workflow | create-pr--no-commit | 1.00 | 1.00 |
| git-workflow | create-pr--trigger | 1.00 | 0.00 |
| git-workflow | release-notes--trigger | 1.00 | 0.00 |
| git-workflow | review-pr--show-before-post | 0.00 | 1.00 |
| git-workflow | review-pr--trigger | 1.00 | 0.00 |
| knowledge-base | os 7 casos `--trigger` (adr-new, capture-note, compile-wiki, dashboard, knowledge-base, resume, wiki-lint) | 1.00 cada | 0.00 cada |
| project-docs | os 3 casos `--trigger` (create-adr, docs-tree, update-docs) | 1.00 cada | 0.00 cada |
| reports | os 6 casos `--trigger` (literature-search, report-improve, report-improve-word, report-new, report-review, report-review-word) | 1.00 cada | 0.00 cada |
| study | os 11 casos `--trigger` (correct-attempt, coverage-check, exam-map, exam-sheet, flashcards, mock-exam, quiz, solve-exam, study-plan, study-summary, teach) | 1.00 cada | 0.00 cada |

## 6. Inventário de alterações

Novos:

- `scripts/run_evals.py`, `scripts/test_run_evals.py`
- `plugins/git-workflow/evals/` — 10 casos (6 `--trigger` e 4 cenários de pressão)
- `plugins/dev-tools/evals/` — 6 casos (5 `--trigger` e `implement-change--spec-before-code`)
- `plugins/project-docs/evals/` — 3 casos
- `plugins/knowledge-base/evals/` — 7 casos
- `plugins/reports/evals/` — 6 casos
- `plugins/study/evals/` — 11 casos
- `docs/changes/features/F0003-skill-evals/RESULT.md`

Alterados:

- `scripts/lint_skills.py` — isenção de `evals/` e `check_evals`
- `scripts/test_lint_skills.py` — testes novos
- `.gitignore` — `plugins/*/evals/results/`
- `docs/testing.md`, `docs/releasing.md`, `AGENTS.md`, `README.md`
- `docs/changes/features/README.md` — linha da F0003

## Revisão, ronda 1

A revisão não encontrou bloqueadores e deu três maiores, todos em `scripts/test_run_evals.py`. Corrigidos só com testes; `run_evals.py` não mudou (nenhum teste novo expôs um defeito).

1. `test_changed_files_includes_committed_uncommitted_and_untracked` não distinguia o merge-base da base. Agora a `main` avança com um commit em `plugins/p/skills/z/SKILL.md` depois de a `feature` ser criada, e o teste confirma que esse caminho não aparece em `changed_files(root, "main")`.
2. `test_main_reports_failures` corria um só alvo. Agora corre `--skill a b` com `fake_run(0, 1)` (o `fake_run` aceita um código por chamada) e confirma `PASS p/a`, `FAIL p/b (exit 1)`, saída 1, duas chamadas ao `claude` e `cwd == root` em cada uma.
3. O caminho por defeito (sem `--all`, `--plugin` nem `--skill`) com alterações não era testado. Novo `test_main_runs_changed_skills_by_default`: alteração por commitar em `plugins/p/skills/a/SKILL.md`, `main(["--base", "main", "--dry-run"])` imprime `--case 'a--*'`, sem chamadas ao `claude`, e devolve 0.

Comandos, depois da última alteração:

- `python scripts/test_run_evals.py` → `Ran 19 tests`, `OK`.
- `python scripts/test_lint_skills.py` → `Ran 70 tests`, `OK`.
- `python scripts/lint_skills.py` → `OK: no problems found.`

Os casos de eval não voltaram a correr. Também corrigida a linha do índice: os avaliadores `llm` correram; o que não foi medido é a estabilidade deles ao longo de 3 execuções.
