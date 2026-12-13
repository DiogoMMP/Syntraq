# RESULT — F0002, PR 3: CHANGELOG do knowledge-base

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature (PR 3 de 6 de F0002, fase 3.1) |
| Branch | `feature/plugin-changelogs-3-knowledge-base` (de `main`) |
| Estado | Implementado, por commitar (sem commit, push nem PR, como pedido) |
| Gate | `python scripts/lint_skills.py` → `OK: no problems found.` (código 0); `python scripts/release_plugins.py` → 15 tags `knowledge-base-v…`, código 0; `python scripts/test_lint_skills.py` → 62 testes OK. Linha de base: o spec indica 52 testes OK em `fcd811e`; a `main` atual (depois dos PRs 1 e 2) tem 62, e o lint estava OK antes de eu mexer (não corri a linha de base à parte: não havia CHANGELOGs) |
| Commits | Nenhum (proibido). Plano: um commit com o CHANGELOG e o link no README, depois o RESULT |

## 1. O que foi fechado

- **H** — `plugins/knowledge-base/CHANGELOG.md` com as 15 versões da evidência de §1, no formato de §2, datas e commits de entrada confirmados com `git show -s --format=%cs` e `git show <commit>:…/plugin.json`.
- **K (knowledge-base)** — secção `## Versões` no fim de `plugins/knowledge-base/README.md`, com a linha prescrita.

## 2. Pontos que precisam de decisão

- **Versões sem PR têm pontos sem `(#N)`.** As versões 1.0.0 a 2.0.0 entraram na `main` por commits diretos (não há `Merge pull request #N`), por isso os pontos não levam número. Consequência: nada a fazer; só a 2.1.3 em diante têm `(#N)`.
- **Frase "Atenção" na 1.0.0 e na 2.0.0.** A 1.0.0 (`refactor!`, BREAKING CHANGE nas skills passarem a ter o prefixo do plugin) e a 2.0.0 (BREAKING CHANGE de `notes/` e `outputs/`) levam um parágrafo "**Atenção:**", como manda o Step 4 da skill. O exemplo `/knowledge-base:compile-wiki` na 1.0.0 é a aplicação ao knowledge-base do exemplo do commit (`/git-workflow:commit-push`, antes `/ai-skills:<skill>`). Consequência: se o revisor achar que é extrapolar, basta cortar o exemplo.
- **Alguns pontos citam termos que o leitor vê** (`raw/`, `wiki/`, `sources.md`, `no_exams`, `pass_rules`, `@AGENTS.md`, `kb:start`/`kb:end`): são nomes de pastas, ficheiros ou campos que quem usa a KB vê ou escreve. Consequência: a revisão de jargão deve avaliar se são aceitáveis.
- **Secções `###` por skill.** Usei o nome da skill afetada (`dashboard`, `compile-wiki`, `wiki-lint`, `knowledge-base`, `adr-new`, `resume`, `capture-note`) quando uma versão mexe em duas ou mais; o `dashboard` agrupa o `dashboard.py`, a página e os documentos de dados dessa skill. As versões que mexem só numa skill (1.1.0, 1.3.0, 2.3.2, 2.4.0, 2.4.1, 2.4.2) não levam `###`. Consequência: nenhuma; é o que §2 manda.

## 3. Desvios do plano aprovado

- **2.1.4: README.** Os commits `05db1fa` e `5a2b91d` mexem só no README do plugin; ficaram num ponto em `### Manutenção`, que o spec reserva a "scripts, referências partilhadas e manifestos". Estendi-o à documentação do plugin.
- **Linha de base dos testes:** 62 e não 52 (o spec foi escrito antes dos PRs 1 e 2).
- **Fim de linha do README:** o ficheiro de trabalho estava em CRLF (`core.autocrlf=true`, índice em LF); acrescentei a secção em CRLF para não ficar misto. Git normaliza para LF.

## 4. Ainda não verificado

- **Depois do merge:** a Action `release` cria as 15 tags e releases; confirmar com `gh release list` e `git ls-remote --tags origin`. Inclui o primeiro teste real do `GITHUB_TOKEN` com `contents: write` (risco do spec §5).
- `claude plugin validate .` e `claude plugin validate ./plugins/knowledge-base`: não corridos (o spec não os pede para este PR, que não mexe em manifestos; AGENTS.md pede-os antes de commitar). Convém correr antes do commit.
- `python scripts/lint_skills.py --base origin/main`: não corrido (sem rede para atualizar `origin/main`, e o CHANGELOG/README estão isentos de versão).
- Revisão humana do texto (passo 3 do "Como testar" é uma leitura por pessoa).

## 5. Como correr a verificação

Comandos (todos na raiz do repositório, depois da última alteração):

- `python scripts/lint_skills.py` → `OK: no problems found.`, código 0. Prova: título, cabeçalhos, primeira secção 2.4.2 igual ao `plugin.json`, ordem decrescente, nenhuma secção vazia, links do README, e sem quebras de linha a meio de parágrafos.
- `python scripts/release_plugins.py` → código 0, sem erros, e as linhas (versão → commit de entrada): 1.0.0→`eaee721`, 1.1.0→`7b72276`, 1.2.0→`089b6f5`, 1.3.0→`7e67c24`, 2.0.0→`e8dce47`, 2.1.3→`84be4b9`, 2.1.4→`f038243`, 2.2.0→`2f7be51`, 2.3.0→`d94814e`, 2.3.1→`7b9e7e8`, 2.3.2→`66fcb9f`, 2.3.3→`2a11e51`, 2.4.0→`597cdff`, 2.4.1→`7078775`, 2.4.2→`3df80d8`; fim: `15 release(s) to create (dry run; pass --publish to create them).` Bate com a evidência de §1.
- `python scripts/test_lint_skills.py` → `Ran 62 tests … OK`.

"Como testar" do PR 3: passos 1 e 2 correram (acima). Passo 3 (leitura): releio o texto contra o `git log` do intervalo de cada versão (mapa abaixo). Passo 4 só depois do merge (§4).

Intervalos usados: `git log --format='%h %s' <anterior>..<este> -- plugins/knowledge-base`, sem `chore(release)`. A 1.0.0 usou `eaee721`; o diff de `eaee721` mostra 6 skills (`adr-new`, `capture-note`, `compile-wiki`, `knowledge-base`, `resume`, `wiki-lint`), lidas das descrições em `SKILL.md` nesse commit.

**Mapa ponto → commits, por versão** (resumo do título de cada ponto → commits)

- **1.0.0:** parágrafo e Atenção → `eaee721`; um ponto por skill (knowledge-base, compile-wiki, capture-note, adr-new, resume, wiki-lint) → `eaee721` (frontmatter e corpo de cada `SKILL.md` nesse commit).
- **1.1.0:** AGENTS.md escrito pela skill → `a148ed9`; nunca substitui um existente, marcadores e `@AGENTS.md` → `a148ed9`.
- **1.2.0:** outputs por área → `b246d00`; linha na tabela por output → `b246d00`; estrutura não fixa → `b246d00`; wiki-lint assinala → `b246d00`.
- **1.3.0:** regra "Writing markdown" e modelos sem quebras → `7e1b036`.
- **2.0.0:** Atenção, caixa de entrada, tipos de nota novos, outputs por finalidade, outputs ligam à wiki, `raw/` sem regras, sem git, modelos na língua da KB, compile-wiki, wiki-lint → `7964fe7`; resume → `7964fe7` (diff de `skills/resume/SKILL.md`).
- **2.1.3:** estados dos outputs e pastas indexadas como um todo → `d484a4b`; texto com ar de link em código, caminhos do `sources.md`, "não verificadas" → `a4215a5`; adr-new na língua da KB → `a4215a5`; artigo novo na área do `raw/` → `a4215a5`; markdown sem quebras → `cb542f7`; material de estudo contém a matéria, pasta por âmbito sem data → `e34dc2e`.
- **2.1.4:** código no `raw/` como referência → `391f38d`; Manutenção (README próprio e `raw/` só no modo research) → `05db1fa`, `5a2b91d`. `c1c72a1` (merge de `main` sem conteúdo próprio) não gerou ponto.
- **2.2.0:** reorganização do `raw/` no compile-wiki, pastas de finalidade sem nomes fixos, wiki-lint de áreas → `a0164cb`.
- **2.3.0:** dashboard (primeiro ponto, conta a partir dos ficheiros, mantém-se atualizado, Chrome/Edge + capturas) → `bf55982`; partes de estudo escondidas → `63d9fc4`; pastas ligadas, escrita atómica, "hoje", palavras inteiras, regras de aprovação, UC arquivadas → `aaaaf48`, `c87990c`; hora ao minuto no `sources.md` → `db740cb`.
- **2.3.1:** uma linha por ficheiro (compile-wiki, modelo `sources.md`, wiki-lint) → `0a70c8d`, `e164a18`; padrões dentro da pasta da linha → `359f9b7`; mapa de ritmo, cartões, marca de verificação → `f10729d`.
- **2.3.2:** nota de aprovação 9,5, "Regras" → `6e68955`.
- **2.3.3:** wiki-lint renomeada vs removida → `e10f9ae`; cartão com as notas dentro e fontes sem ficheiro contadas → `d3f5e18`.
- **2.4.0:** entregas, próximo evento, 14 dias, `no_exams` → `2b9175a`; documentação e capturas → `a7b559f`, `de6acfd`.
- **2.4.1:** grupo "Arquivo" e linhas de material → `bac3468`; documentação do grupo → `b896654`.
- **2.4.2:** erros sempre visíveis, aviso de contagem desatualizada, junção do `raw/` → `5a0f41b`; pasta não guardada → `05587fb`.

## 6. Inventário de alterações

- `plugins/knowledge-base/CHANGELOG.md` — novo; 15 secções, 2.4.2 a 1.0.0.
- `plugins/knowledge-base/README.md` — alterado; secção `## Versões` com o link para o CHANGELOG no fim.
- `docs/changes/features/F0002-plugin-changelogs-releases/RESULT-PR3.md` — novo; este ficheiro.
