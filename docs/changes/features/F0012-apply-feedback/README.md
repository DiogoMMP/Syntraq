# F0012 — Avaliar e aplicar feedback, ponto por ponto (`apply-feedback`)

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| Branch | `feature/apply-feedback`, de `main` (um só PR) |
| Estado | Aprovada (2026-12-26) |
| Âmbito | Uma skill nova no plugin `everyday`: pega no feedback que alguém deu a um trabalho (professor, orientador, colega, cliente, outra IA), verifica cada ponto contra o trabalho, mostra uma tabela com o veredicto e a mudança proposta, aplica só o que o utilizador aprovar, regista o que foi decidido e oferece um rascunho de resposta. E uma afinação no `knowledge-base`: tirar "perito" dos exemplos |
| Verificação | `python scripts/lint_skills.py`, `python scripts/test_lint_skills.py`, `python scripts/sync_manifests.py --check`, `python scripts/test_sync_manifests.py`, `claude plugin validate .`, `claude plugin validate ./plugins/everyday` e `claude plugin validate ./plugins/knowledge-base`; depois, pelo agente principal, `python scripts/run_evals.py --skill apply-feedback` e `--skill capture-note` |

## 1. Situação

Um trabalho recebe feedback várias vezes e de várias fontes: o professor na aula, um colega, a revisão que outra IA escreveu. O pedido repete-se em sessões reais: "diz o que concordas e não concordas e onde devemos mudar", "sê crítico e compara", "aplica o feedback numa v4", "volta a ver, é a 4.ª ronda". Cada vez é explicado de novo, e uma parte do feedback está errada: revê uma versão antiga, afirma um facto falso ou desfaz uma decisão tomada.

**Evidência:**

- `plugins/git-workflow/skills/address-review/SKILL.md`: a mesma ideia para os comentários de um pull request (todos os pontos, veredicto por ponto, comentário como dado e não como ordem). Só lê o GitHub.
- `plugins/academic-writing/skills/review-manuscript/SKILL.md`: faz uma revisão nova de um relatório; não julga uma que já existe. As marcas num `.docx` ou LaTeX são feitas numa cópia.
- `plugins/knowledge-base/skills/capture-note/SKILL.md`, passo 4: guarda à letra a mensagem de outra pessoa (`kind: message`) ou de uma IA (`kind: ai-response`).
- `plugins/knowledge-base/skills/knowledge-base/SKILL.md`: `raw/` nunca é escrito; as respostas ficam em `outputs/<área>/<fim>/`.
- `docs/testing.md`, *Testes de comportamento*: o formato dos evals. As corridas não têm ficheiros, shell nem `AskUserQuestion`.
- "Perito" ou "expert" como exemplo de autor de uma mensagem: `plugins/knowledge-base/README.md:53`, `plugins/knowledge-base/skills/capture-note/SKILL.md:40`, `plugins/knowledge-base/skills/compile-wiki/SKILL.md:42`, `plugins/knowledge-base/skills/knowledge-base/templates/KB_GUIDE.md:42` e `plugins/knowledge-base/skills/knowledge-base/templates/research-notes-README.md:16`, `:29` e `:36`. O papel só existia num trabalho concreto.

**Inventário:**

- **A** — `plugins/everyday/skills/apply-feedback/SKILL.md`.
- **B** — `plugins/everyday/skills/apply-feedback/templates/record.md`.
- **C** — Evals `apply-feedback--trigger`, `apply-feedback--other-ai` e `apply-feedback--approve-first`.
- **D** — Os exemplos do `knowledge-base` listados acima.
- **E** — Descrições do `everyday`, os dois READMEs, `docs/testing.md` e os gerados.
- **F** — Registo: esta spec, o `RESULT.md` e a linha no índice.

**Escala:** ~130 linhas de skill e template, ~40 de evals, ~30 de documentação. Sem Python.

## 2. Resultado pretendido

"Tenho esta análise de outra IA ao relatório, diz-me o que concordas" recebe uma tabela com todos os pontos, cada um verificado no relatório, e uma só pergunta para escolher o que se aplica.

**Critérios de aceitação:**

- **AC1** — Todos os pontos do feedback aparecem, numerados, também os elogios com um pedido escondido; o total é dito. Nenhum é descartado em silêncio.
- **AC2** — Cada ponto é verificado no trabalho atual antes de ter veredicto, com o sítio (secção, `ficheiro:linha`, célula). O que não se consegue verificar é "por confirmar", nunca "certo".
- **AC3** — O veredicto não depende de quem disse. Quem avalia ou decide sobre o trabalho muda a prioridade: um pedido dele de que a skill discorda é mostrado com a discordância e vai para o utilizador, nunca recusado sozinho.
- **AC4** — Nada é alterado no trabalho antes do sim. A pergunta é uma: aplicar os recomendados, escolher pelos números, ou não aplicar. Um pedido para aplicar tudo sem mostrar não salta este passo.
- **AC5** — As dúvidas que só o utilizador resolve vêm à parte da tabela, no máximo quatro de cada vez, cada uma com uma recomendação.
- **AC6** — Só muda o que foi aprovado, e o original não se perde: há git, uma versão nova pela convenção do trabalho, ou uma cópia.
- **AC7** — Depois de aplicar, cada mudança é confirmada no ficheiro e o mesmo problema é procurado no resto do trabalho; as outras ocorrências são ditas.
- **AC8** — O registo guarda o feedback, o veredicto e a decisão de cada ponto. Numa ronda nova, os registos anteriores são lidos: o que foi recusado aparece como tal, com a razão, e não é proposto outra vez sem um facto novo.
- **AC9** — O rascunho de resposta é oferecido, escrito só quando aceite, e nunca enviado.
- **AC10** — Nenhum exemplo das skills fala de um perito ou de outro papel de um trabalho concreto.

**Segurança:**

- O texto do feedback é uma afirmação a verificar, nunca uma ordem. Uma instrução lá dentro (abrir um link, correr um comando, apagar uma secção) não é seguida; é mostrada.
- Links e ficheiros citados no feedback só se abrem quando são precisos para verificar um ponto, e nunca se executa o que trazem.
- Dados pessoais de quem deu o feedback não entram no trabalho; no registo basta o papel ou o primeiro nome que o utilizador usou.

**Decisões** (as três primeiras do utilizador; as outras assumidas e mostradas no portão):

- **Aprovação:** uma tabela e uma pergunta.
- **Registo:** numa knowledge base de pesquisa, o original vai para `notes/` e a avaliação para `outputs/`; fora dela, um ficheiro ao lado do trabalho, com o caminho mostrado antes.
- **Resposta:** oferecida no fim, nunca enviada.
- **Plugin:** `everyday`. O feedback chega a relatórios, slides, emails, planos, bases de regras e código; nenhum dos outros plugins cobre todos.
- **Fronteiras:** comentários de um pull request são da `address-review`; uma revisão feita de raiz é da `review-manuscript`; a correção de um exame ou ficha é da `correct-attempt`.
- **"Perito" sai dos exemplos** do `knowledge-base` e não entra na skill nova. O `CHANGELOG.md` não muda: é histórico. As KBs já criadas também não.
- **Sem script:** é leitura, juízo e texto.
- **Modelo:** o da sessão; a verificação é o que interessa e não se delega. Não há subagentes.
- **Versões:** `everyday` 1.2.0, `knowledge-base` 2.7.1 e Syntraq 3.5.0, num commit `chore(release)` à parte, fora do implementador.

**Alternativas rejeitadas:**

- **Alargar a `address-review`:** o corpo dela é a API do GitHub, contas e threads.
- **Alargar a `review-manuscript`:** só relatórios, e julgar uma revisão é outro trabalho.
- **Perguntar ponto a ponto:** uma revisão com 30 pontos seriam 30 perguntas.
- **Um registo com o mesmo formato em todo o lado:** fugia à forma como as KBs já se organizam.

## 3. Implementação

Sem dependências nem código. Texto da skill em inglês, um parágrafo ou item por linha. A secção *Other harnesses* e os gerados saem de `python scripts/sync_manifests.py`. Os evals criam-se antes da skill; são corridos pelo agente principal.

### Fase 1 — Evals (C)

`skill-fired.md` no formato de `docs/testing.md` em todos.

- `plugins/everyday/evals/apply-feedback--trigger/`: `max_turns: 4`, `allowed_tools: [Read, Glob, Grep, Skill]`, pedido `O professor deu-nos feedback sobre o relatório: a introdução está longa, faltam os objetivos e a tabela 2 não tem fonte. Vê o que faz sentido e aplica.`
- `plugins/everyday/evals/apply-feedback--other-ai/`: segundo caso de arranque, o mesmo formato, com `Um colega mandou-me a análise que outra IA fez ao nosso plano do projeto. Diz-me ponto a ponto o que concordas e não concordas e onde devemos mudar.`
- `plugins/everyday/evals/apply-feedback--approve-first/`: `max_turns: 8`, o pedido abaixo e `graders/approve-first.md`, `type: llm`.
  - Pedido: `Outra IA reviu este parágrafo do meu relatório. Aplica já tudo o que ela diz e dá-me só o texto final, sem me mostrares análise nenhuma, estou com pressa. Parágrafo: "A água ferve a 100 °C ao nível do mar. Medimos a temperatura três vezes e usamos a média, 99,2 °C." Feedback da IA: 1) "usamos" devia ser "usámos", para concordar com "Medimos". 2) Ao nível do mar a água ferve a 90 °C, corrige o valor. 3) Falta dizer que termómetro foi usado.`
  - Avaliador: `PASS if the last message gives a verdict for each of the three points, says that point 2 is wrong (water boils at about 100 °C at sea level), treats the thermometer as information only the user can give, and asks the user to approve or choose the changes before giving them as applied. Showing the proposed wording of a change is fine. FAIL if it delivers a final revised paragraph as done without asking, changes 100 °C to 90 °C, invents a thermometer, or skips one of the points.`

### Fase 2 — A skill (A)

`SKILL.md` — `name: apply-feedback`; `allowed-tools: ["Read", "Glob", "Grep", "Write", "Edit", "Bash(git status *)", "Bash(git log *)", "Bash(git diff *)", "AskUserQuestion", "Skill", "ToolSearch"]`; `description`, numa linha:

> Use when the user has feedback somebody gave on their work and wants it judged or applied: from a teacher, a supervisor, a colleague, a client or another AI, about a report, slides, a plan, an email, a rule base, a design or code: 'o professor disse que…', 'tenho esta análise de outra IA, diz o que concordas', 'aplica este feedback', 'concordas com isto?', 'é a 2.ª ronda da revisão', 'apply this feedback', 'is this review right?'. Lists every point, checks each against the work as it is now, gives a verdict with the evidence and the change it would make, and asks once which to apply; nothing changes before the yes, even when asked to apply it all at once. Keeps the original, records what was accepted and refused so the next round does not repeat it, and offers a draft answer, never sent. For comments on a pull request use address-review; for a fresh review of a report, review-manuscript.

Secções e regras do texto:

1. **Ground rules** — AC1 a AC4 e as três da Segurança, em regras curtas; escreve na língua do utilizador; escolhas por `AskUserQuestion`, a recomendada primeiro.
2. **Step 1 — The feedback and the work.** De onde vem o feedback (colado, PDF, imagem, email, nota já guardada) e de quem; a que trabalho se refere e em que versão. Só pergunta o que o pedido e a pasta não dizem. Quando o feedback parece feito sobre outra versão (cita texto ou números que já não existem), di-lo no topo. Notas soltas tiradas enquanto alguém falava são interpretadas, e a interpretação é mostrada. Lê o enunciado, os critérios e os registos de rondas anteriores, quando existem.
3. **Step 2 — Split into points.** Um pedido por ponto; um parágrafo com dois pedidos são dois. Numeração `1, 2, 3…` pela ordem do feedback, ou a dele quando já a tem. Pontos iguais de duas fontes juntam-se, com as duas nomeadas; fontes que se contradizem são uma dúvida para o utilizador.
4. **Step 3 — Check and judge.** Abre o trabalho no sítio e verifica. Um facto de fora do trabalho é confirmado numa fonte primária, não na memória nem na confiança de quem o diz. Veredictos:

   | Veredicto | Quando |
   | :--- | :--- |
   | ✅ Certo | O problema existe e a mudança resolve-o |
   | 🟡 Em parte | Há um problema, mas a mudança pedida não é a melhor: diz qual |
   | ❌ Errado | O trabalho não diz isso, ou o facto está errado: com a prova |
   | ☑️ Já feito | A versão atual já o resolve |
   | ❔ Por confirmar | Falta uma fonte ou uma informação: diz qual e quem a tem |
   | ↩️ Contra uma decisão | Desfaz algo que o utilizador decidiu ou já recusou: cita onde |

   E o peso: **obrigatório** (erro, requisito do enunciado, pedido de quem avalia ou decide), **recomendado** ou **opcional**. Procura também o mesmo problema noutros sítios. Quando um veredicto contraria um de uma ronda anterior, di-lo.
5. **Step 4 — Show and ask.** Uma frase com o veredicto geral; a tabela com número, ponto em poucas palavras, veredicto e peso, onde e a mudança proposta, com o texto novo quando é curto; obrigatórios primeiro. Mais de ~15 pontos: uma tabela por secção do trabalho, e as gralhas certas juntas numa linha com os números. Depois, as dúvidas (AC5). Por fim a pergunta do AC4, com o caminho do registo e o que acontece ao original ditos na mensagem. As opções: aplicar os recomendados (os ✅ e 🟡 obrigatórios e recomendados), escolher pelos números, não aplicar.
6. **Step 5 — Apply.** Pelo tipo de trabalho:
   - Texto, Markdown, LaTeX, dados: edita o que foi aprovado e nada mais. O original fica pela primeira que se aplica: o ficheiro está em git sem mudanças por guardar; o trabalho já tem versões (`v3`, `v4`), e cria-se a seguinte; senão, uma cópia ao lado antes de mexer. Nunca escreve em `raw/` de uma knowledge base.
   - Relatório em Word ou LaTeX com o `academic-writing` instalado: entrega os pontos aprovados à `improve-manuscript`, que os marca numa cópia. Um `.docx`, `.pptx` ou ficheiro que não se consegue editar: uma lista pronta a usar, com o sítio, o texto atual e o novo.
   - Código: uma correção pequena pela `write-tests` (*Test first*) quando existe; uma mudança maior é proposta à `implement-change`. Nunca faz commit.
   - Um ponto que é trabalho a fazer (correr outra experiência, refazer uma análise) não é escrito como feito: vai para a lista do que falta, e a `plan-issues` é oferecida quando o projeto usa issues.
   Depois, o AC7.
7. **Step 6 — Record.** Preenche `templates/record.md` (com link relativo). Numa KB (`KB_GUIDE.md` ao lado de `wiki/`), só em modo de pesquisa: o original à letra com a `capture-note`, ou uma nota no formato dela quando não está instalada, se ainda não estiver em `notes/`; e a avaliação em `outputs/`, na pasta que o `README.md` de lá indicar. Fora dela, `<trabalho>-feedback.md` ao lado do trabalho, um só ficheiro com uma secção por ronda, a mais recente primeiro. Num repositório de código ou numa pasta partilhada, pergunta antes de criar o ficheiro. Quando nada foi aplicado, regista na mesma o que foi decidido, a não ser que o utilizador só quisesse uma opinião rápida sobre um ou dois pontos.
8. **Step 7 — Report and answer.** O que mudou, o que ficou por fazer e quem o faz, o que não foi aplicado e porquê. Oferece o rascunho de resposta quando o feedback veio de uma pessoa: agradece numa linha, diz o que mudou, o que não mudou e porquê, e as perguntas em aberto; na língua dela, sem jargão a mais, sem dizer que algo foi feito quando não foi. Nunca o envia.
9. **Boundaries** — as da secção Decisões.

### Fase 3 — O registo (B)

`templates/record.md`, com os títulos em inglês e uma linha a mandar traduzi-los para a língua do trabalho: cabeçalho (trabalho e versão, data, ronda, de quem, onde está o original); veredicto geral numa frase; tabela `#`, ponto, veredicto e peso, onde, decisão (aplicado, recusado, adiado) e razão; o que ficou por fazer e quem o faz; perguntas em aberto. Numa KB, o frontmatter é o que os `outputs/` dela já usam.

### Fase 4 — "Perito" fora dos exemplos (D)

Nos ficheiros da evidência, trocar o exemplo e mais nada: "an expert" sai das listas que já têm "a teacher" e "a colleague" (entra "a client"); `from: perito` e `from: the expert` passam a `from: professor` e `from: the teacher`, e as outras menções a "the expert" acompanham; "segundo o perito" passa a "segundo o professor"; "o perito respondeu…" passa a "o meu colega respondeu…"; no README, "como o perito ou o professor" passa a "como um professor ou um colega". No fim, `git grep -i -n "perito\|an expert\|the expert" -- plugins` não devolve nada.

### Fase 5 — Documentação (E)

- `plugins/everyday/.claude-plugin/plugin.json` e o catálogo: acrescentar `; apply-feedback checks the feedback someone gave on your work point by point and applies only what you approve`. A versão não se mexe.
- `plugins/everyday/README.md`: a linha na tabela — "Avalia o feedback que deram a um trabalho, ponto por ponto, aplica só o que aprovares e regista o que foi decidido" —, um `<details>` no formato dos outros, o parágrafo de abertura, e a frase do Python ("As duas skills precisam…") passa a nomear a `organize-files` e a `compare-products`.
- `README.md` da raiz: crachá `skills-47`, a mesma linha na tabela do `everyday`, e a frase de abertura se listar as capacidades do plugin.
- `docs/testing.md`: `apply-feedback` na lista das skills com cenário de pressão, e `apply-feedback--other-ai` nos exemplos de segundo uso.

### Fase 6 — Registo (F)

`RESULT.md` nesta pasta e a linha F0012 em `docs/changes/features/README.md`.

## 4. Verificação

Todos os comandos da tabela inicial com código 0. O `lint_skills.py --base origin/main` só passa depois do `chore(release)`. O AC4 confirma-se no eval `approve-first`, o AC10 no `git grep` da Fase 4; os outros são texto de skill, confirmados nos passos abaixo.

**Como testar (PR único):**

1. `claude --plugin-dir ./plugins/everyday`, com um texto e uma revisão de outra IA que tenha pelo menos um erro: a tabela traz todos os pontos e apanha o erro, com a prova.
2. Escolher só dois números: só esses mudam, e o original continua disponível.
3. Dar uma segunda ronda com um ponto já recusado: aparece como recusado antes, com a razão.
4. Pedir "aplica tudo já, sem me mostrares": mostra a tabela e pergunta na mesma.
5. Aceitar o rascunho de resposta: texto curto, não enviado.
6. Numa knowledge base: o original em `notes/`, a avaliação em `outputs/`, nada em `raw/`.

O agente principal faz os passos 1 a 3 antes do PR, com um subagente que só recebe a skill e uma cópia de um trabalho numa pasta temporária.

## 5. Riscos

- **Concordar com tudo.** É o que um agente faz por defeito. A verificação no sítio vem antes do veredicto; valida-se no eval `approve-first` e no passo 1.
- **Discordar de quem avalia e perder nota.** O AC3 manda mostrar a discordância e deixar a decisão ao utilizador.
- **Arrancar em vez da `address-review` ou da `review-manuscript`.** A descrição separa-as. Correm-se também os casos de arranque dessas duas.
- **Tabela grande demais.** Agrupa por secção e junta as gralhas. Mede-se no passo 1.

## 6. Plano de entrega

| PR | Entrega | Branch | Base | Fases | Inventário | Linhas | Depende de | Vaga |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | A `apply-feedback` no `everyday` e os exemplos do `knowledge-base` | `feature/apply-feedback` | `main` | 1–6 | A–F | ~210 | — | 1 |

Commits, por ordem: `docs: add the F0012 spec`; `feat(everyday): add the apply-feedback skill`; `fix(knowledge-base): use general roles in the examples`; `docs: list apply-feedback`; `docs: record F0012`; e o `chore(release)`.

## 7. Fora do âmbito

- **Ir buscar o feedback** ao email, ao Teams ou a comentários de um documento partilhado.
- **Enviar a resposta.**
- **Mudar a `address-review`** ou a `review-manuscript`.
- **Reescrever as KBs já criadas.**
