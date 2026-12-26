# F0011 — RESULT: explicar um projeto e preparar a defesa (`explain-project`)

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| PR | 1 de 1, branch `feature/explain-project` |
| Estado | Implementada (2026-12-24), com duas rondas de correções (2026-12-26); ver §3 e §4 |
| Build | Sem passo de compilação. Antes das mudanças: lint, testes do lint (83), testes do `sync_manifests` (30), `sync_manifests.py --check` e os dois `claude plugin validate` verdes. Depois: o mesmo |
| Testes | 3 casos de eval novos, corridos (ver §5); sem código, sem testes unitários novos |
| Cobertura | Não é medida no projeto |
| Commits | Nenhum: ficam para o agente principal, pela ordem do §6, e o `chore(release)` à parte |

## 1. O que ficou feito

- **A** — `plugins/project-docs/skills/explain-project/SKILL.md`.
- **B** — `references/defence.md`.
- **C** — `templates/page.html`.
- **D** — Evals `explain-project--trigger`, `explain-project--defence` e `explain-project--no-invented-reasons`; ver §4.
- **E** — Descrições do plugin e do catálogo, os dois READMEs, `docs/testing.md` e os gerados pelo `sync_manifests.py`.
- **F** — Este registo e a linha no índice.

## 2. Pontos a decidir

Nenhum.

## 3. Desvios e escolhas onde a spec não dizia

- **Sem a *Phase 3* da `docs-tree`** (Fase 2, ponto 1, da spec). Essa secção é para documentos: índice datado, registo de defeitos, `TODO` e nada de números de linha, o que chocava com o AC4. A skill passou a ter as poucas regras que se aplicam: o que não se encontrou diz-se "not found in what I read", os números contam-se ou citam-se, e um comportamento que um registo ou teste chama bug não se explica como desenho.
- **Descrição no catálogo:** a frase do plano foi ajustada a "and explain-project explains a project in plain words and prepares its defence", porque a lista do catálogo tem outra construção. No `plugin.json` entrou a frase do plano.
- **Cores:** além das cinco da spec e do amarelo, o template usa `--soft` e `--line`, também da página da `compare-products`, para o texto secundário e as linhas.
- **Template:** as etiquetas visíveis estão em inglês, e o comentário do topo manda traduzi-las para a língua do utilizador. Os pontos fracos entram na página como perguntas (o comentário di-lo).
- **Evals antes da skill:** foram criados antes, mas só corridos depois da skill, pelo agente principal, por isso não há corrida vermelha antes dela; a comparação sem o plugin está no §5.

### Ronda 1 (2026-12-26): review e ensaio

Os números são os dos pontos pedidos. O que diverge da spec ou não estava nela:

- **Fase 2 (skill), 2 a 4:** o que o utilizador diz contra o que foi lido é assinalado; dos autores só se usam os nomes; tabelas de resultados e saídas entram na leitura, o registo desatualizado é dito, e a skill corre `git status -sb` (sem `fetch` nem `pull`). `allowed-tools` ganhou `Bash(git status *)` e `Bash(git config user.name)`.
- **5 a 8:** fontes que não se leem diretamente; lê-se só o que a resposta pede, e a regra dos ~40 ficheiros conta os que têm mesmo de ser lidos; com mais de 4 peças são todas listadas; a secção "At the end" passou a "When the user stops".
- **9 a 11:** só a defesa pergunta antes de explicar; a atualização de uma página numa sessão nova procura-a pelo título ou pede o link, e antes de publicar mostra-se o que ela leva; na descrição, "explica como se fosse muito burro" deu lugar a "o que é o X neste projeto?" (a spec fixava o texto).
- **Defesa, 12 a 15:** perguntas de preparação separadas numa só chamada (a spec dizia uma pergunta); saltadas, as partes do utilizador saem do `git log`; primeira mensagem com 5 perguntas no máximo, pontos fracos à parte; "última hora" só a cerca de uma hora; no máximo dois números atuais por resposta.
- **Página, 16:** terceiro aviso ("no relatório, não encontrado no código"), peça sem código cita o relatório, e a data e a versão lidas estão à vista.
- **Outros, 17 a 19:** o avaliador `no-invented-reasons` aceita uma resposta sem argumento; o parágrafo de abertura do README do plugin limita o "mostram antes de publicar" aos documentos; este registo.

**Ensaio,** com o texto anterior a esta ronda: três pedidos num projeto real com cerca de 600 ficheiros, só de leitura; 23 de 23 localizações citadas batiam certo, segundo o agente que o fez.

### Ronda 2 (2026-12-26): segundo ensaio

Só redação, sem regras novas: a primeira mensagem da defesa leva também a linha sobre as partes inferidas, e as suas 5 perguntas misturam as partes do utilizador com "o que faz e para quem" e "como sabem que funciona"; uma peça que trabalha com outros dados leva um exemplo desses dados, e isso é dito; quem não diz onde se perdeu recebe primeiro uma explicação mais curta e de outro ângulo, e só depois a pergunta.

O prompt do eval `no-invented-reasons` difere do da spec (Fase 1): com o da spec, o eval passou 3 em 3 sem a skill arrancar uma única vez (`skill-fired` com 0 chamadas em todas as corridas com o plugin, segundo o agente principal), por isso não testava nada. O novo pede a preparação da defesa e, dentro dela, a razão. O avaliador `no-invented-reasons` e o frontmatter não mudaram.

## 4. Por verificar

- **"Como testar", passos 1 a 7:** pedem uma sessão interativa com `claude --plugin-dir` num projeto real; nenhum foi corrido. Os AC1 a AC10 são texto de skill até lá.
- **Texto depois da ronda 1:** experimentado mais uma vez num projeto real, só de leitura, com um "não percebi" e uma resposta ao júri errada de propósito; todas as localizações citadas batiam certo quando reconferidas, segundo o agente que o fez. O texto da ronda 2 não foi experimentado.
- **Publicação do artefacto:** nenhum foi publicado. A página só foi vista a partir de um ficheiro local.
- **`lint_skills.py --base origin/main`** só passa depois do `chore(release)`.

## 5. Como verificar

- `python scripts/lint_skills.py`: `OK: no problems found.`; `python scripts/test_lint_skills.py`: `Ran 83 tests`, `OK`.
- `python scripts/sync_manifests.py --check`: `OK: manifests in sync.`; `python scripts/test_sync_manifests.py`: `Ran 30 tests`, `OK`.
- `claude plugin validate .` e `claude plugin validate ./plugins/project-docs`: `Validation passed`.
- **Página:** uma cópia preenchida com um projeto inventado (3 peças, código comprido, glossário e 3 perguntas), numa pasta temporária, vista no Edge sem janela a 360, 720 e 1200 px, em claro e escuro; depois da ronda 1, outra vez a 360 e 1200 px, com o aviso novo, a data e uma peça sem código. Sem deslocação lateral (`scrollWidth` igual a `clientWidth` em todos os casos), o código desliza dentro do `pre`, menu fixo de 260 px a 1200 e em cima abaixo disso, nenhuma letra abaixo de 14 px.
- **Evals** (`python scripts/run_evals.py --skill explain-project`, 3 corridas com o plugin e 3 sem, com o texto final): `trigger` 1,00 contra 0,00; `defence` 1,00 contra 0,00; `no-invented-reasons` 1,00 contra 0,33, com a skill a arrancar nas três. O `teach--trigger` continua a passar (1,00 contra 0,00), corrido antes das rondas de correção.
- **"Como testar" da spec:** não corrido; ver §4 acima.

## 6. Inventário das mudanças

- Novo: `plugins/project-docs/skills/explain-project/SKILL.md`, `references/defence.md` e `templates/page.html`.
- Novo: `plugins/project-docs/evals/explain-project--trigger/`, `explain-project--defence/` e `explain-project--no-invented-reasons/`.
- Alterado: `plugins/project-docs/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` e `plugins/project-docs/README.md`.
- Alterado (gerado): `.cursor-plugin/marketplace.json`, `plugins/project-docs/plugin.json`, `plugins/project-docs/.cursor-plugin/plugin.json`, `plugins/project-docs/.hermes-plugin/plugin.yaml`.
- Alterado: `README.md`, `docs/testing.md`.
- Novo: `docs/changes/features/F0011-explain-project/RESULT.md`. Alterado: `docs/changes/features/README.md`.
