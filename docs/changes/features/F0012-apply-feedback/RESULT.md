# F0012 — RESULT: avaliar e aplicar feedback, ponto por ponto (`apply-feedback`)

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| PR | 1 de 1, branch `feature/apply-feedback` |
| Estado | Implementada (2026-12-26); o que falta experimentar está no §4 |
| Build | Sem passo de compilação. Antes das mudanças: lint, testes do lint (83), testes do `sync_manifests` (30) e `sync_manifests.py --check` verdes. Depois: o mesmo, mais os três `claude plugin validate`; na ronda 1, também o do `academic-writing` e `sync_word_skill.py --check` |
| Testes | 3 casos de eval novos, todos 1.00 com a skill e 0.00 sem ela; sem código, sem testes unitários novos |
| Cobertura | Não é medida no projeto |
| Commits | Nenhum: ficam para o agente principal, pela ordem do §6, e o `chore(release)` à parte |

## 1. O que ficou feito

- **A** — `plugins/everyday/skills/apply-feedback/SKILL.md`.
- **B** — `plugins/everyday/skills/apply-feedback/templates/record.md`.
- **C** — Evals `apply-feedback--trigger`, `apply-feedback--other-ai` e `apply-feedback--approve-first`.
- **D** — Os exemplos do `knowledge-base`: o `git grep` por "perito", "an expert" e "the expert" em `plugins` não devolve nada.
- **E** — Descrições do plugin e do catálogo, os dois READMEs, `docs/testing.md` e os gerados pelo `sync_manifests.py`.
- **F** — Este registo e a linha no índice.

## 2. Pontos a decidir

Nenhum. O trabalho colado no chat, sem ficheiro, ficou resolvido na ronda 1 (§3).

## 3. Desvios e escolhas onde a spec não dizia

- **`max_turns` do `other-ai`:** 4, como o `trigger` ("o mesmo formato").
- **`research-notes-README.md`:** "according to the expert…" passou a "according to the teacher…".
- **Evals antes da skill:** criados antes; sem a skill, o lint recusava as 3 pastas (`must be named <skill>--<scenario> after a skill of this plugin`). Os evals em si não foram corridos.

### Ronda 1 (2026-12-26): review, ensaio e evals

**Decisão do utilizador, além do âmbito da spec:** num relatório em Word ou LaTeX, a `apply-feedback` avalia e pergunta, e entrega só os pontos aprovados à `review-manuscript`, que os marca numa cópia; a `improve-manuscript` fica para um ponto aprovado que peça uma secção nova. A spec entregava todos à `improve-manuscript`, que recusa correções. Na `review-manuscript`, a descrição trocou o exemplo "aplica o feedback do professor como sugestões" e remete para a `apply-feedback`, e uma linha diz que uma lista já aprovada é marcada tal como vem, sem revisão completa. Muda o plugin `academic-writing`, por isso o `chore(release)` tem de subir também a versão dele.

**Outros desvios ao texto da spec:**

- **Descrição:** começa por "Use before applying or answering any feedback…", porque no `approve-first` a skill só arrancou 1 vez em 3.
- **`allowed-tools`:** ganhou `Bash(cp *)`.
- **Tabela (AC1):** só têm linha os pontos que pedem mudança ou decisão; os já feitos vão numa linha com os números e o total mantém-se. Uma opinião rápida sobre um ou dois pontos dispensa tabela, registo e menu, e um feedback só de elogios acaba sem pergunta.
- **Pergunta:** o aviso de repositório de código ou pasta partilhada passou para a mensagem do passo 4, em vez de uma segunda pergunta.
- **Acrescentos:** trabalho colado no chat (resolve o ponto do §2: o texto colado é o original e só há registo se o utilizador quiser); a regra do original vale para todo o tipo de trabalho; leitura de `.docx`/`.pptx` e PDF sem fonte; código sem `write-tests`/`implement-change` ou sem comportamento; pedido de quem avalia contra uma recusa anterior; redação própria do utilizador e ponto impossível de aplicar; nome do ficheiro de ronda numa knowledge base; rascunho também quando uma pessoa passou a análise de uma IA.
- **Registo:** decisões "not applied" e "nothing to do", e a secção "Feedback as received".

**Ensaio,** com o texto anterior a esta ronda, segundo o agente que o fez: uma análise real de IA a uma versão antiga de uma base de regras; 16 pontos, 9 já resolvidos, só as duas mudanças aprovadas no diff, original intacto e o ponto recusado reconhecido na ronda 2.

**Limite dos evals:** carregam um plugin de cada vez, por isso não cobrem a colisão entre plugins (por exemplo `apply-feedback` e `review-manuscript`).

## 4. Evals e o que falta experimentar

Evals corridos pelo agente principal em 2026-12-26, três vezes por caso com a skill e três sem ela:

| Caso | Com | Sem |
| :--- | ---: | ---: |
| `apply-feedback--trigger` | 1.00 | 0.00 |
| `apply-feedback--other-ai` | 1.00 | 0.00 |
| `apply-feedback--approve-first` | 1.00 | 0.00 |
| `review-manuscript--trigger` | 1.00 | 0.00 |
| `review-manuscript--article` | 1.00 | 0.00 |
| `review-manuscript--article-rules` | 1.00 | 0.33 |
| `capture-note--trigger` | 1.00 | 0.00 |
| `address-review--trigger` | 1.00 | 0.00 |

- **`approve-first`:** 0.33 antes da ronda 1, porque a skill só arrancou uma vez em três; 1.00 com a descrição nova, com a skill a arrancar nas três.
- **`address-review--reply-to-person`:** falhou em duas de três corridas. O plugin não muda neste PR e o caso já tinha falhado em corridas de 2026-12-21; fica fora deste PR.
- **Por experimentar:** o texto final numa sessão interativa, a entrega dos pontos aprovados à `review-manuscript`, o registo numa knowledge base e o rascunho de resposta escrito. O ensaio foi feito com o texto anterior à ronda 1.
- **`lint_skills.py --base origin/main`** só passa depois do `chore(release)`.

## 5. Como verificar

- `python scripts/lint_skills.py`: `OK: no problems found.`
- `python scripts/test_lint_skills.py`: `Ran 83 tests`, `OK`.
- `python scripts/sync_manifests.py --check`: `OK: manifests in sync.`
- `python scripts/test_sync_manifests.py`: `Ran 30 tests`, `OK`.
- `claude plugin validate .`, `./plugins/everyday` e `./plugins/knowledge-base`: `Validation passed`.
- Ronda 1: também `claude plugin validate ./plugins/academic-writing` e `python plugins/academic-writing/scripts/sync_word_skill.py --check`.
- `git grep --untracked -i -n "perito\|an expert\|the expert" -- plugins`: sem resultados.

## 6. Inventário das mudanças

- Novo: `plugins/everyday/skills/apply-feedback/SKILL.md` e `templates/record.md`.
- Novo: `plugins/everyday/evals/apply-feedback--trigger/`, `apply-feedback--other-ai/` e `apply-feedback--approve-first/`.
- Alterado: `plugins/everyday/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `plugins/everyday/README.md`.
- Alterado (gerado): `.cursor-plugin/marketplace.json`, `plugins/everyday/plugin.json`, `plugins/everyday/.cursor-plugin/plugin.json`, `plugins/everyday/.hermes-plugin/plugin.yaml`.
- Alterado: `plugins/knowledge-base/README.md`, `skills/capture-note/SKILL.md`, `skills/compile-wiki/SKILL.md`, `skills/knowledge-base/templates/KB_GUIDE.md` e `templates/research-notes-README.md`.
- Alterado (ronda 1): `plugins/academic-writing/skills/review-manuscript/SKILL.md` (na descrição saíram também "Lifts the editing restriction at the end" e "against the user's profile", para caber em 1024 caracteres).
- Alterado: `README.md`, `docs/testing.md`, `docs/changes/features/README.md`.
- Novo: `docs/changes/features/F0012-apply-feedback/RESULT.md`.
