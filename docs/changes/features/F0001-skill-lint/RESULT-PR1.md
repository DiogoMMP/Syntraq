# F0001 — RESULT do PR 1 — Lint, testes, hook e documentação

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| PR | 1 de 2 · `feature/skill-lint` (base `main`) |
| Estado | Implementado (as fases 1.1 a 1.4 do §6) |
| Build | Não há build. Linha de base (`da0d90e`): `claude plugin validate .` passa, o sync das skills `-word` passa, não havia testes |
| Testes | 46 novos (`scripts/test_lint_skills.py`), todos a passar |
| Cobertura | Sem gate de cobertura |
| Commits | Nenhum: o trabalho fica por commitar, como pedido |

## 1. O que ficou fechado

Numeração do inventário do README.

- **A** — `check_manifests`: JSON do marketplace e dos `plugin.json`, `name` igual ao da entrada, versão `MAJOR.MINOR.PATCH`, pastas de `plugins/` fora do marketplace.
- **B** — `check_frontmatter`: frontmatter presente, `name` (igual à pasta) e `description`.
- **C** — `check_descriptions`: uma linha, sem `>`/`|`, até 1024 caracteres sem as aspas que a envolvem.
- **D** — `check_links`: links relativos, fora de código; nas skills só os que apontam para `references/`, `templates/`, `scripts/` ou `assets/`.
- **E** — `check_hard_wraps`: duas linhas de prosa seguidas, com vedações (incluindo aninhadas), frontmatter e templates fora.
- **F** — `check_word_sync`: corre `sync_word_skill.py --check`.
- **H** — Os 46 testes do lint.
- **I** — `.githooks/pre-commit`.
- **K (parcial)** — `docs/testing.md`, `AGENTS.md`, `README.md` (*Contribuir* e a árvore *Estrutura do repositório*) e a linha do F0001 no índice. O resto do K (CI) é do PR 2.

Fora do PR 1, como o §6 manda: G (versões, `--base`) e J (Action).

## 2. Pontos que precisam de decisão

- **Bit de execução do hook.** O `git update-index --chmod=+x` exige o ficheiro em stage, e o PR 1 não faz stage. Consequência (mantém-se após a ronda de revisão 1): se o commit for feito com `git add .githooks/pre-commit` sem mais, o ficheiro entra com modo 100644 e, em Linux e macOS, o git ignora o hook sem aviso (no Windows corre na mesma). No commit do hook, usar `git add --chmod=+x .githooks/pre-commit` e confirmar com `git ls-files -s .githooks/pre-commit` (tem de dizer `100755`).

## 3. Desvios do plano aprovado

- O docstring de topo do script diz `Usage: python scripts/lint_skills.py`, sem `[--base REF]`, que o §3 (Fase 1.1) pede. A opção só existe a partir do PR 2 (Fase 2.1); documentar uma opção que ainda não existe enganaria quem lê. O PR 2 acrescenta-a ao docstring e ao `argparse`.
- Por isso o `main` do PR 1 cria um `argparse` sem argumentos (só dá `--help` e recusa opções desconhecidas), em vez de aceitar `--base` sem o usar.
- Anotações de tipo com `typing` (`List`, `Optional`, `Tuple`) em vez de `list[...]` e `X | None`: o §2 pede Python 3.9 ou mais recente, e `X | None` só corre em 3.10+.
- Revisão 1, para além do texto do spec:
  - `.gitattributes` novo, com `.githooks/* text eol=lf`: com `core.autocrlf=true` um clone em Windows traria o hook com CRLF e o `sh` falharia.
  - `md_files` faz uma só chamada `git -c core.quotepath=off ls-files --cached --others --exclude-standard "*.md"`: o git escapava caminhos não-ASCII (`"docs/\303\251/x.md"`) e os ficheiros eram descartados em silêncio.
  - `read_lines` lê com `utf-8-sig` (um BOM escondia o frontmatter) e parte só por `\n`/`\r\n` (o `splitlines` partia também em U+2028, U+0085 e form feed, dando falsos positivos e números de linha errados).
  - `split_frontmatter` aceita espaços no fim das linhas `---`.
  - `main` devolve 2 e escreve `lint_skills: cannot list files with git: <erro>` no stderr quando o git falha (fora de um repositório, ou sem git).
  - Simplificação: `skill_docs` junta num só sítio a leitura de cada `SKILL.md` e do seu frontmatter para as verificações B e C (cada verificação ainda o lê uma vez, ou seja, duas leituras por ficheiro, sem custo que se note com 37 skills); `md_files` e `md_docs` (cache por raiz, limpa no início de cada `main`) leem cada `.md` uma só vez para os links e as quebras de linha; um só `unquote_scalar` para `name` e `description`; `find_field` devolve já a linha do ficheiro (1-based). Nomes das verificações e mensagens não mudaram.
  - Documentação: a secção *CI* do `AGENTS.md` e a frase de abertura do `docs/testing.md` deixam de dizer que não há testes (só dizem que não há CI); o `README.md` ganha `.githooks/` e `scripts/` na árvore da estrutura.
  - Nos testes, `make_repo` escreve os ficheiros em bytes (sem a tradução de `\n` para `\r\n` do Windows), para os testes de CRLF serem fiéis.
- `rel()` resolve os dois caminhos antes de os relativizar, para as mensagens saírem certas também em pastas temporárias com atalhos (`~1`) no Windows.

## 4. Ainda não verificado

- **O `git commit` real a ser recusado pelo hook.** O passo 3 de "Como testar" fala em tentar `git commit`; como o PR não faz commits, corri o hook como o git o corre (`git -c core.hooksPath=.githooks hook run pre-commit`) com um `description: >` num `SKILL.md`: recusou, saiu com 1 e imprimiu `[descriptions] block description`. Falta ver a recusa num `git commit` a sério, depois de `git config core.hooksPath .githooks`, e a execução do hook em Linux ou macOS (só corri no Windows). A alteração foi desfeita (`git checkout --`).
- **O hook com o atalho `python3` da Microsoft Store.** Nesta máquina `python3` não foi exercitado como atalho falso; o ramo `python` do `sh` não foi forçado.
- **`claude plugin validate ./plugins/<plugin>`** não foi corrido por plugin: o PR não altera nenhum plugin; só o do marketplace (`.`).

## 5. Como correr a verificação

Na raiz do repositório:

- `python scripts/test_lint_skills.py` — os 46 testes do lint.
- `python scripts/lint_skills.py` — o lint em todo o repositório; tem de dar `OK: no problems found.`.
- `python plugins/reports/scripts/sync_word_skill.py --check` — o sync das skills `-word` (também corrido pelo lint).
- `claude plugin validate .` — o manifesto do marketplace.

"Como testar" do PR 1, com o que vi nesta branch:

1. `python scripts/test_lint_skills.py` — `Ran 46 tests`, `OK`, exit 0 (o spec dizia cerca de 25; a revisão 1 acrescentou os que faltavam às mutações).
2. `python scripts/lint_skills.py` — `OK: no problems found.`, exit 0.
3. Hook com um `description: >` — ver §4: recusado pelo `hook run`, não por um `git commit`.
4. `claude plugin validate .` — `Validation passed`, exit 0.

## 6. Inventário de alterações

- `scripts/lint_skills.py` — novo. O lint, com as verificações A a F.
- `scripts/test_lint_skills.py` — novo. 46 testes `unittest`.
- `.gitattributes` — novo. `.githooks/*` com `eol=lf`.
- `.githooks/pre-commit` — novo. Hook `sh` que corre o lint; precisa de `git add --chmod=+x` (§2).
- `docs/testing.md` — alterado. Lint, testes e hook no topo das verificações; o script de descrições em bloco sai.
- `AGENTS.md` — alterado. *Commands*, *CI*, *Architecture* e a frase das descrições em *Conventions*.
- `README.md` — alterado. *Contribuir*, item *Validação*, e a árvore da estrutura.
- `docs/changes/features/README.md` — alterado. Linha do F0001, "em curso (1 de 2 PRs)".
- `docs/changes/features/F0001-skill-lint/RESULT-PR1.md` — novo. Este ficheiro.
