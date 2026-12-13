# F0002 — Resultado do PR 4 (CHANGELOGs do study e do reports)

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| PR | 4 de 6, branch `feature/plugin-changelogs-4-study-reports` (de `main`, HEAD `93b2bb8`) |
| Estado | Implementado, por commitar (sem commit, push nem PR, como pedido) |
| Gate | `python scripts/lint_skills.py` OK; `python scripts/lint_skills.py --base origin/main` OK; `python scripts/release_plugins.py` lista as 14 tags, exit 0; `python scripts/test_lint_skills.py` 62 testes OK; `python scripts/test_release_plugins.py` 8 testes OK |
| Linha de base | A do spec (§4, `fcd811e`): 52 testes do lint e lint OK. Não corri o gate antes de mexer; a linha de base desta branch é o que o spec indica, e hoje (HEAD `93b2bb8`, com os PRs 1 e 2) os testes do lint são 62 |
| Commits | Nenhum (proibido) |

## 1. O que foi fechado

- **I (study e reports):** `plugins/study/CHANGELOG.md` (11 versões) e `plugins/reports/CHANGELOG.md` (3 versões).
- **K (study e reports):** secção `## Versões` com a linha `As mudanças de cada versão estão no [CHANGELOG](CHANGELOG.md).` no fim dos dois READMEs.

## 2. Pontos a decidir

- **Primeiras versões:** as versões 1.0.1 do study e 1.1.0 do reports são as primeiras na `main`, e o texto diz "primeira versão publicada". O intervalo da 1.0.1 do study inclui trabalho de versões 0.2.0 a 1.0.0 (só em branch); descrevi o que o plugin fazia ao chegar à `main`, uma entrada por skill. Consequência: o histórico das versões intermédias desaparece, por decisão do spec.
- **Pontos de uma versão que mexe em várias skills:** na study 1.3.0 e na reports 1.1.1 e 1.2.0 usei uma secção `###` por skill, mesmo que cada uma tenha um ponto. Consequência: textos com repetição parcial, mas fiéis ao formato do spec.
- **Texto técnico residual:** nomes de ficheiros e comandos que o leitor vê (`raw/`, `.apkg`, `tex_changes.py`, `layout: sheet`, "retraction: not verifiable") ficaram, porque são o que a pessoa escreve ou vê. A revisão deve confirmar se aceita estes.

## 3. Desvios do plano aprovado

- Nenhum no conteúdo pedido.
- Duas escolhas de forma dentro do que o spec permite: (a) a regra do dashboard "uma correção explícita do utilizador prevalece" (study 1.3.0), que vive em `references/dashboard.md` e vale para todas as skills, foi para `### Manutenção` por ser uma referência partilhada; (b) as secções de Manutenção só existem onde havia scripts, referências ou descrições mudados (study 1.0.1, 1.2.0, 1.3.0; reports 1.1.0).
- Datas e commits de entrada confirmados com `git show -s --format=%cs` e `git show <commit>:plugins/<plugin>/.claude-plugin/plugin.json`: coincidem com a evidência do spec em todas as 14 versões (study 1.0.1 `84be4b9` 2026-10-17, 1.0.2 `868233a` 10-18, 1.1.0 `bcebf6c` 10-23, 1.1.1 `0d8e85c` 11-11, 1.2.0 `2f7be51` 11-11, 1.3.0 `d94814e` 11-12, 1.3.1 `d92083c` 11-12, 1.3.2 `7b9e7e8` 11-12, 1.3.3 `66fcb9f` 11-12, 1.3.4 `597cdff` 11-19, 1.3.5 `ff4931d` 12-12; reports 1.1.0 `0d8e85c` 11-11, 1.1.1 `05c2083` 11-12, 1.2.0 `3df80d8` 12-01).

## 4. Ainda não verificado

- Depois do merge: a Action `release` criar as 14 tags e releases; confirmar com `gh release list` e `git ls-remote --tags origin` (passo 4 do "Como testar" do spec). Não corre aqui.
- `claude plugin validate` não foi corrido: a Fase 4.1 só acrescenta ficheiros de texto e não toca em manifestos, e o spec não o pede para este PR.
- Revisão humana de legibilidade (passo 3): fica para o PR.

## 5. Como correr a verificação

Comandos, todos em `C:\Users\diogo\CodeLab\syntraq-worktrees\feature-plugin-changelogs-4-study-reports`, depois da última alteração:

- `python scripts/lint_skills.py` -> `OK: no problems found.`, exit 0. Prova o título, os cabeçalhos, a primeira secção igual ao `plugin.json`, a ordem e as quebras de linha.
- `python scripts/lint_skills.py --base origin/main` -> OK, exit 0. Prova que só CHANGELOG e README mudaram, sem versão nova.
- `python scripts/release_plugins.py` -> exit 0, 14 linhas e `14 release(s) to create (dry run; pass --publish to create them).` Linhas: study-v1.0.1 -> 84be4b9, study-v1.0.2 -> 868233a, study-v1.1.0 -> bcebf6c, study-v1.1.1 -> 0d8e85c, study-v1.2.0 -> 2f7be51, study-v1.3.0 -> d94814e, study-v1.3.1 -> d92083c, study-v1.3.2 -> 7b9e7e8, study-v1.3.3 -> 66fcb9f, study-v1.3.4 -> 597cdff, study-v1.3.5 -> ff4931d, reports-v1.1.0 -> 0d8e85c, reports-v1.1.1 -> 05c2083, reports-v1.2.0 -> 3df80d8. Coincide com a evidência do spec e sem erros.
- `python scripts/test_lint_skills.py` -> `Ran 62 tests ... OK`. `python scripts/test_release_plugins.py` -> `Ran 8 tests ... OK`.

"Como testar" do spec (PR 3, 4 e 5): passo 1 (lint) e 2 (14 tags com os commits da evidência, sem erros) passados como acima. Passo 3 (ler o texto): feito por mim contra o `git log` de cada intervalo; a revisão humana fica por fazer. Passo 4: ver §4.

Intervalos: `git log <anterior>..<este> -- plugins/<plugin>` (primeira versão: `git log <este> -- plugins/<plugin>`); commits `chore(release)` saltados. Para o reports, os intervalos usam só as entradas do reports (`0d8e85c`, `05c2083`, `3df80d8`).

### Mapa ponto -> commits

**study 1.3.5 (#24)**
- coverage-check corre com o Sonnet por defeito -> 634752b

**study 1.3.4 (#20)**
- entregas não são exames; nota 9,5 não vale em áreas sem exames -> 7fcd453

**study 1.3.3 (#14)**
- exam-map só regista outra nota de aprovação se as regras a indicarem; mínimo só no exame à parte -> 595244f

**study 1.3.2 (#13)**
- exam-map escreve uma linha por ficheiro de raw/ com o caminho -> e164a18

**study 1.3.1 (#12)**
- descrições do exam-sheet e do study-summary dentro do limite -> 6c4a885

**study 1.3.0 (#10)**
- exam-map regista datas, escala e regras de aprovação -> cc126cc
- correct-attempt atualiza o dashboard -> cc126cc
- quiz atualiza o dashboard -> cc126cc
- study-plan envia as datas e junta o plano às definições -> cc126cc; fusão das datas (só substitui as suas) -> aaaaf48
- Manutenção: correção explícita do utilizador prevalece -> aaaaf48

**study 1.2.0 (#9)**
- teach, exam-sheet, coverage-check -> 125e795
- study-summary sem fontes e a acabar com coverage-check -> 125e795
- Manutenção: layout sheet do gerador; regra partilhada da pasta de estudo -> 125e795

**study 1.1.1 (#6)**
- descrição do study-plan abaixo de 950 caracteres -> 03d98f7

**study 1.1.0 (#4)**
- resumo só com matéria; mapeamento à parte; só docx e pdf; sem pandoc só o mapeamento -> 6aafbc8
- gráficos e diagramas Mermaid, recorte de figuras, tabelas centradas -> c176ebf
- resumo só publicado depois de bom render; limite de 120 s no diagrama -> 9158044
- plano: escolha de destino, Notion, caixas, modo de atualização -> 5a5403c; leitura do Notion só com conector (não escrito) -> 9158044

**study 1.0.2 (#3)**
- correct-attempt só markdown, sem duplicar originais -> 69d1fc3; callouts do Obsidian -> 3f1da87
- study-summary vai buscar a raw/, caixa de nota, tabelas pequenas inteiras -> 17df80f; secções em páginas novas, sem cortes -> 5d2b666
- study-plan pergunta como estudas, exames antigos primeiro, só markdown -> 3f84d01

**study 1.0.1 (#1)**
- exam-map -> 63ea8ed; imagem vence texto -> ecb8a9d; letras nos ids -> 6b2417d
- study-summary -> 7ca0187 (pergunta antes do pandoc); Word/PDF mais leves -> b555ee5, ecb8a9d
- mock-exam -> 4be0211
- solve-exam -> a429069
- correct-attempt -> 7d190cf; estado "(1 tentativa)" -> ecb8a9d; vários originais -> 6b2417d
- registo de progresso, quiz (dois pontos) -> 94690ed
- flashcards -> fad79e8; chaves do cloze -> ecb8a9d; imagens com o mesmo nome -> 6b2417d
- study-plan -> dab7084; eventos atualizados e texto simples -> 6b2417d, ecb8a9d
- Manutenção: markdown sem quebras -> cb542f7; README -> 06d46ae; estado do índice -> 6b2417d

**reports 1.2.0 (#23)**
- literature-search -> 99b54b6; janela de cinco anos e preprint aceite -> b781b29, bf5286a; retirados e fontes sem DOI -> b781b29, bf5286a; README e Chrome -> b781b29
- report-improve só com as suas referências (regra 7.1) -> 99b54b6
- report-improve-word mesma regra, referências anexadas e prefixos -> 99b54b6, b781b29

**reports 1.1.1 (#15)**
- report-review-word prefixos [Claude ...] e nome do autor -> 84e4d19, fc87abf
- report-improve-word mesmo prefixo, sem afirmar que definiu o autor -> 84e4d19, fc87abf

**reports 1.1.0 (#6)**
- report-review (dois primeiros pontos) -> 74b74b1; verificações extra, rejeição só desta revisão, citações e tempos verbais -> 7c09718, d1bc51a, 1049193, b006ac4
- LaTeX no PDF e ficheiro .md à parte -> b006ac4
- report-new -> 7c09718, b006ac4
- report-improve -> 7c09718, b006ac4
- report-improve-word (dentro do Word, parar e indicar a outra) -> 7c09718
- report-review-word -> 7c09718
- Manutenção: sync_word_skill.py -> 7c09718, b006ac4; descrições abaixo de 1024 -> 03d98f7

## 6. Inventário de alterações

- `plugins/study/CHANGELOG.md` — novo, 11 versões.
- `plugins/reports/CHANGELOG.md` — novo, 3 versões.
- `plugins/study/README.md` — alterado, secção `## Versões` no fim.
- `plugins/reports/README.md` — alterado, secção `## Versões` no fim.
- `docs/changes/features/F0002-plugin-changelogs-releases/RESULT-PR4.md` — novo, este ficheiro.
