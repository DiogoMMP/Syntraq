# F0002 — RESULT do PR 5

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature (CHANGELOGs) |
| PR | 5 de 6, branch `feature/plugin-changelogs-5-dev-git-docs` (base `93b2bb8`, a `main` com os PRs 1 e 2) |
| Estado | Implementado no disco, sem commit (a pedido) |
| Gate (com linha de base) | Linha de base: antes das alterações não havia CHANGELOGs, `python scripts/lint_skills.py` dava OK (a spec regista 52 testes em `fcd811e`; depois do PR 1 são 62). Depois: `python scripts/lint_skills.py` OK (exit 0); `python scripts/lint_skills.py --base origin/main` OK (exit 0); `python scripts/release_plugins.py` lista 19 tags e sai com 0; `python scripts/test_lint_skills.py` 62 testes OK; `claude plugin validate` passa nos três plugins e no marketplace |
| Commits | Nenhum (proibido neste trabalho) |

## 1. O que foi fechado

- **J** — CHANGELOGs do dev-tools (7 versões), do git-workflow (10, com a 1.8.0) e do project-docs (2).
- **K** — Secção `## Versões` com o link para o CHANGELOG nos READMEs dos três plugins.

## 2. Pontos que precisam de decisão

- **Pontos sem `###` na primeira versão.** A 1.0.0 do dev-tools e do git-workflow tem um ponto "Atenção" (as skills passam a levar o nome do plugin à frente) e um ponto por skill, sem `###`, porque a spec manda "um ponto por skill" na primeira versão. Consequência: se se preferir `###` por skill, é só reformatar, sem efeito no lint nem nas releases.
- **Pontos de documentação que só descrevem READMEs.** Na git-workflow 1.2.1 incluí "Uma issue é referenciada sempre que existe" (commit `5a2b91d`, que só alinhou os READMEs com o que as skills já faziam). Consequência: se o revisor achar que é afirmar demais sobre a skill, retira-se esse ponto sem outro efeito.
- **Commits intermédios de versões que nunca chegaram à `main`** (por exemplo `a5fa4a4` na git-workflow 1.1.0) foram agrupados na versão seguinte que chegou à `main`, como a spec manda. O leitor vê, por isso, a 1.2.1 com mudanças que o `git log` atribui a 1.1.0 e 1.1.1.

## 3. Desvios do plano aprovado

- Nenhum desvio de substância.
- Commits de outros plugins dentro dos intervalos (por exemplo `1486aab`, que mexe no dev-tools e no git-workflow) foram lidos só pela parte de cada plugin (`git show -- plugins/<plugin>`).
- Omitidos de propósito (não dão ponto): commits `chore(release)`, e `3b297e0` aparece só como o ponto de créditos do dev-tools 1.2.2.

## 4. Ainda não verificado

- A criação das 19 tags e releases pela Action `release`, que só corre depois do merge do PR.
- A revisão humana das amostras do texto (passo 3 do "Como testar" dos PRs 3 a 5): feita aqui só por mim, ao escrever.

## 5. Como correr a verificação

Comandos, todos na raiz do worktree:

- `python scripts/lint_skills.py` → `OK: no problems found.` (exit 0). Prova que os três CHANGELOGs passam a verificação `changelog` (título, cabeçalhos, primeira secção = versão do `plugin.json`, ordem, secções não vazias) e a das quebras de linha.
- `python scripts/lint_skills.py --base origin/main` → OK. Prova que um PR só com CHANGELOG e README não exige subir versões.
- `python scripts/release_plugins.py` → 19 linhas, exit 0, sem erros:
  - git-workflow: 1.0.0 `eaee721`, 1.2.1 `b9115c0`, 1.2.2 `868233a`, 1.3.0 `f647444`, 1.4.0 `b8501b6`, 1.5.0 `d94814e`, 1.5.1 `66fcb9f`, 1.6.0 `90a5f1e`, 1.7.0 `ff4931d`, 1.8.0 `93b2bb8`;
  - dev-tools: 1.0.0 `eaee721`, 1.2.2 `b9115c0`, 1.2.3 `0d8e85c`, 1.3.0 `f647444`, 1.3.1 `57bf6cd`, 1.4.0 `b964457`, 1.5.0 `ff4931d`;
  - project-docs: 1.0.0 `b41c934`, 1.0.1 `da0d90e`.
  - Batem com a evidência de §1 mais a `93b2bb8`.
- `python scripts/test_lint_skills.py` → `Ran 62 tests ... OK`.
- `claude plugin validate .` e `claude plugin validate ./plugins/{dev-tools,git-workflow,project-docs}` → `Validation passed` em todos.
- Datas e versões de cada entrada confirmadas com `git show -s --format=%cs <commit>` e `git show <commit>:plugins/<plugin>/.claude-plugin/plugin.json` para os 19 commits: todas iguais à spec. A 1.8.0 confirmada com `git log --first-parent --oneline origin/main -- plugins/git-workflow/.claude-plugin/plugin.json` (`93b2bb8`, 2026-12-13).

**"Como testar" PR 3, 4 e 5:**

1. `python scripts/lint_skills.py` → OK (visto).
2. `python scripts/release_plugins.py` → 19 tags com os commits da evidência (visto, lista acima).
3. Ler o CHANGELOG → feito ao escrever; não há revisor independente aqui.
4. Depois do merge → não executável (§4).

### Mapa ponto → commits

Intervalo de cada versão = `git log --no-merges <anterior>..<entrada> -- plugins/<plugin>`. Os commits `chore(release)` ficam de fora.

**dev-tools**

- **1.5.0** (`b964457..ff4931d`)
  - Revisão de cada PR com a `code-analyst`: `053c718`.
  - Estado final DONE/…/BLOCKED, sem lançar agentes: `053c718`.
  - Prova exigida (corrida nova, teste que falha sem a correção): `053c718`.
  - Causa de um bug antes de planear: `053c718`.
  - Duas ou três abordagens: `053c718`.
  - Escolha do modelo dos agentes: `4317a67`.
  - Revisão só do que o agente alterou, com registo prévio de cada ficheiro: `923fbf2`, `981262b`.
  - Sem `code-analyst`, revisor novo só de leitura; mesmo revisor nas rondas: `923fbf2`, `981262b`.
  - Prova repetida quando uma ronda muda o teste ou a correção: `981262b`.
  - `create-agents-md`, secção "How to work with me" e modelos: `4317a67`.
  - `create-agents-md`, linha dos modelos em qualquer pasta de registos: `981262b`.
  - `write-tests`, mesmas regras de prova: `053c718`.
- **1.4.0** (`57bf6cd..b964457`)
  - PRs pequenos de uma funcionalidade, PRs independentes em paralelo, `RESULT-PR<n>.md`, especificação explícita, vaga seguinte: `36e65f8`.
  - Índice aponta para a pasta certa: `b24ea5b` (F1).
  - PRs entregues identificados pelos dados do PR e pela base planeada: `b24ea5b` (F2, F3).
  - Pergunta antes de criar branches de uma vaga posterior: `b24ea5b` (F4).
  - Caminho absoluto da especificação com o PR 1 aberto: `b24ea5b` (F5).
  - `create-agents-md`, "Asking the user": `36d2f9c`.
- **1.3.1** (`f647444..57bf6cd`)
  - Usa as pastas de registos que o projeto já tem; padrões de branches e issues: `d120568`.
  - O agente delegado recebe a pasta certa: `b507dd5`.
- **1.3.0** (`0d8e85c..f647444`)
  - Pergunta se aceitas a especificação e delega: `0d719a8`.
  - Verificação mais fiável (parágrafo de delegação, `RESULT.md`/índice, README e árvore): `1486aab`.
- **1.2.3** (`b9115c0..0d8e85c`)
  - Descrições dentro do limite do claude.ai: `03d98f7`.
- **1.2.2** (`eaee721..b9115c0`)
  - `create-agents-md` (escreve/atualiza, `/init`, entrevista, fluxo de git, linhas essenciais, `@AGENTS.md`): `1a1259f`.
  - Não fica `CLAUDE.md` por aprovar; regista o formato de commits do repositório: `7169a64`.
  - `create-readme`, banner: `ef973c1`.
  - `implement-change`, créditos: `3b297e0`.
  - Markdown sem quebras: `a513353`.
  - README por plugin: `05db1fa`.
- **1.0.0** (`eaee721`)
  - Atenção (nomes com o plugin à frente) e um ponto por skill: `eaee721`, mais o `SKILL.md` de cada skill nesse commit.

**git-workflow**

- **1.8.0** (`ff4931d..93b2bb8`)
  - `release-notes`, descrição geral: `9cefc1b`.
  - Encontra a versão anterior em qualquer formato: `badf269` (F1).
  - Lê as alterações pendentes e marca "ainda sem commit": `badf269` (F2).
  - `commit-push` chama a `release-notes`: `8e8620f`.
  - Aparece nas listas do plugin e do marketplace: `92900a4`.
- **1.7.0** (`90a5f1e..ff4931d`)
  - `review-pr` (conta, rascunho, cumprimento, tipo de revisão, segunda revisão, tratamento do texto): `98528fe`.
  - `review-pr`, regras de COMMENT, histórico, veredicto, versão do PR antes de publicar: `40eb063`.
  - `review-pr`, problemas de revisões anteriores: `e588454`.
  - `code-analyst`, refutador, modelos, filtragem, contexto, linha citada, cobertura, profundidade, commit base: `1599f43`.
  - `code-analyst`, pasta indicada e ficheiros novos: `0601f34`.
  - `code-analyst`, modo "por guardar", segurança com dependências, testes no commit revisto, refutador: `40eb063`, `e588454`.
  - `address-bot-review`, ceticismo, veredictos novos, ordem de correção, sem concordância de cortesia: `0601f34`.
  - `address-bot-review`, regras escritas, interfaces públicas, sem testes, comentário só no corpo: `40eb063`.
  - `commit-push` nunca diz que os testes passam sem os correr: `0601f34`.
  - Descrições listam a `review-pr`: `394b10c`.
- **1.6.0** (`66fcb9f..90a5f1e`)
  - Formato de commits do repositório, chaves de issues: `20cdb42`.
  - Pergunta uma vez por uma chave desconhecida; descrição abaixo de 1024; READMEs: `3e62581`.
  - `create-pr` descobre onde estão os registos, `Closes`/`Testing:` só para issues do GitHub: `20cdb42`.
  - Registos condicionais; título no estilo do repositório: `3e62581`.
- **1.5.1** (`d94814e..66fcb9f`)
  - Pergunta que verificações fizeste: `eb8844e`.
- **1.5.0** (`b8501b6..d94814e`)
  - Espera pelas respostas do bot: `5d858ce`.
  - Conta de GitHub certa, confirmação antes de publicar: `d21250b`.
- **1.4.0** (`f647444..b8501b6`)
  - Os quatro pontos da `address-bot-review`: `3824582`.
- **1.3.0** (`868233a..f647444`)
  - `code-analyst` nova: `2aae163`.
  - Respeita o PR/branch/caminho, base verificada, diferença pequena, sem limite, repetidos: `1486aab`.
  - `create-pr` liga issues conforme o destino: `2aae163`.
  - Só as issues que o PR resolve, repetir análise quando a base muda, fluxo de Testing: `1486aab`.
- **1.2.2** (`b9115c0..868233a`)
  - Vai direta ao modelo por defeito: `7d3b84d`.
- **1.2.1** (`eaee721..b9115c0`)
  - Modelo de PR por defeito: `a5fa4a4`.
  - Sem `develop`, aponta para a branch principal e os pontos ficam N/A: `58a6892` (alvo), `a528147` (N/A).
  - Trailers em linhas separadas; versão só do pacote que mudou: `a528147`.
  - Prefixos como branches; `AGENTS.md`/`CLAUDE.md` com prioridade: `58a6892`.
  - Issue referenciada sempre que existe: `5a2b91d`.
  - Markdown sem quebras: `a513353`.
  - README por plugin: `05db1fa`.
- **1.0.0** (`eaee721`)
  - Atenção e um ponto por skill: `eaee721`, mais o `SKILL.md` de cada skill nesse commit.

**project-docs**

- **1.0.1** (`b41c934..da0d90e`)
  - Descrição da `docs-tree` abaixo de 1024: `d95666e`.
- **1.0.0** (`b41c934`)
  - `docs-tree`, `update-docs`, `create-adr` (o plugin e as três skills): `915a861`.
  - `docs-tree` (ilustração sem prefixos, nunca sobrescreve, espera aprovação, registo fora do repositório), `update-docs` (conta trabalho por guardar, sem contradição), `create-adr` (padrão de nomes, estados, índice, ignora KB): `10cdef2`.

## 6. Inventário de alterações

- `plugins/dev-tools/CHANGELOG.md` — novo, 7 versões.
- `plugins/git-workflow/CHANGELOG.md` — novo, 10 versões.
- `plugins/project-docs/CHANGELOG.md` — novo, 2 versões.
- `plugins/dev-tools/README.md` — alterado: secção `## Versões` no fim.
- `plugins/git-workflow/README.md` — alterado: secção `## Versões` no fim.
- `plugins/project-docs/README.md` — alterado: secção `## Versões` no fim.
- `docs/changes/features/F0002-plugin-changelogs-releases/RESULT-PR5.md` — novo, este ficheiro.
