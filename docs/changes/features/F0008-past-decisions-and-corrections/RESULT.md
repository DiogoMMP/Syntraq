# F0008 — Resultado

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| PR | 1 de 1, `feature/past-decisions-and-corrections` |
| Estado | implementada (fases 1 a 7); por verificar o que está em §4 |
| Build | não há build. Linha de base antes da mudança: lint sem problemas, manifestos em sincronia, `test_session_timeline.py` 26, `test_check_links.py` 29 e `test_lint_skills.py` 83 passam |
| Testes | `test_session_timeline.py`: 64 passam (38 novos); `test_check_links.py`: 45 passam (16 novos); `test_lint_skills.py`: 83 passam |
| Commits | nenhum; ficam para o agente principal |

## 1. O que foi fechado

- **A** — `session_timeline.py`: subcomando `prompts` (`typed_prompts`, `redact`, `normalise`, `local_time`, `separate_days`, `sessions_folder`) e os testes `PromptsTests`.
- **B** — `create-agents-md`: passo 4 novo, passos renumerados para 5 a 10, *Update mode*, `description` e *Credits*.
- **C** — `code-analyst`: ponto 9 *Recorded decisions*, brief de *Conventions*, refutador, secção *Decisões a ter em conta* e créditos; ponto correspondente na `review-pr`.
- **D** — `check_links.py`: achado `gone` (`note_entries`, `repo_root`, `outside`) e os testes `NoteFiles`.
- **E** — `capture-note`, `adr-new`, `compile-wiki`, `wiki-lint` e `notes-README.md`.
- **F** — README da raiz e dos três plugins, `docs/testing.md` e `AGENTS.md`.
- **G** — Este ficheiro e a linha no índice.

## 2. Pontos que precisam de decisão

- O filtro de `prompts` e `find` só apanha formas conhecidas. Em prosa só apanha um caso: um nome da lista (com os mesmos sufixos, como `DB_PASSWORD`), seguido de `é`, `e'`, `is`, `era` ou `was`, `:` opcional, e um valor de uma só palavra ou entre aspas numa linha, com 6 ou mais caracteres e pelo menos um algarismo (as aspas e a pontuação das pontas não contam). Continuam a passar: em prosa, um segredo sem algarismos ou com menos de 6 caracteres, outro verbo ou nenhum (`a password ficou V`, `a password V`), palavras entre o nome e o verbo (`a password do servidor é V`) e as palavras seguintes de um segredo com espaços sem aspas; e ainda `mysql -pV`, `curl -u utilizador:V`, `--pass V`, nomes fora da lista (`key=`, `auth=`, `credential=`), `Authorization: V` sem esquema, um `Bearer V` ou `Basic V` solto sem nenhum algarismo, as palavras seguintes de um valor sem aspas com espaços, um valor a seguir a dois marcadores de lista, a password de um URL com `/`, um valor a seguir a um número de lista na mesma linha (`password: 1. V`), o que passa dos 4000 caracteres de um valor entre aspas ou de uma linha com uma aspa por fechar, as linhas seguintes à de uma aspa por fechar e prefixos que não estão na lista. Um segredo destes num pedido entra na conversa, mas só depois do sim do utilizador.
- Exceção da lista de palavras: um valor sem aspas que seja uma palavra comum (`PLAIN_WORDS`, em português e inglês, como «nunca», «usa», «never», «null») ou um marcador de lista solto fica no texto, para uma regra não perder a primeira palavra. Uma password que fosse uma dessas palavras passava. Uma regra cuja primeira palavra não está na lista continua a perdê-la (`password: guarda-a no cofre`); a `create-agents-md` manda não adivinhar o `[redacted]`.
- Um texto feito de propósito com dezenas de milhares de `-eyJ` sem pontos demora no padrão de JWT da spec: medi até cerca de 8 s em 100 000 caracteres (3 s só com ASCII, mais com um carácter como `“` no texto). Não afeta pedidos normais.
- Formas raras que ficam declaradas como limite: uma aspa por fechar ainda emparelha com uma aspa de uma linha seguinte quando a seguir a essa não vem uma letra, a mesma aspa ou uma crase depois de `"` (o resto depois dela passa); os pares ‘…’ e «…» por fechar podem apagar também a linha seguinte; um valor entre aspas com texto colado à aspa de fecho leva o resto da linha; um valor com várias linhas dentro de aspas exteriores deixa passar as linhas seguintes quando a aspa exterior não vem seguida de um espaço, de `,`, `;`, `)`, `]`, `}` ou do fim do texto (`curl -d 'password="a\nV"'|jq`), ou quando as aspas exteriores são crases; a seguir a um nome entre aspas (`"password:" obrigatório`), a primeira palavra fora da lista é apagada; em prosa, o que tiver 6 ou mais caracteres e um algarismo é apagado mesmo não sendo segredo: `the token is sha256-based`, nomes de algoritmos (`PBKDF2`), nomes de variáveis de ambiente (`API_KEY_V2`), caminhos (`src/v2/auth.py`) e frases inteiras entre aspas com um algarismo.

## 3. Desvios do plano aprovado

- Extraí `session_files(projects, limit)` de `find_sessions`, para `typed_prompts` usar a mesma ordem sem repetir o código.
- `create-agents-md`, passo 4: a spec mandava correr `find --limit 1` antes da pergunta, o que mostrava o primeiro pedido da sessão mais recente sem limpar e contradizia o AC8. Agora pergunta primeiro e só depois corre `prompts`; a pergunta promete apenas «formas conhecidas» de segredos e emails. O `find` passou a limpar o `first_prompt` antes de o cortar.
- Filtro de segredos: os dois últimos padrões da spec deixavam passar formas comuns e eram quadráticos; foram substituídos por uma lista mais larga, com quantificadores limitados (AC4).
- `code-analyst`: a spec mandava procurar com `HEAD` nas alterações por commitar, e num run incremental a base é o último commit revisto; nos dois casos uma decisão da própria branch contava como em vigor, contra o AC9. As decisões procuram-se sempre em `origin/<base>` real, e a `review-pr` passa também essa branch.
- `PASTED` deixou de apanhar o bloco inteiro e passou a apanhar só a abertura; `strip_pasted` fecha o bloco pelo id.
- `check_links.py`: retirei o `note_articles`, que a spec mantinha para os testes atuais; nenhum teste o chama.
- A frase «Leave `files:` out…» da `adr-new` passou, mais curta, do fim do modelo para o ponto *Files* do passo 3; retirei a última frase do ponto *Decisões a ter em conta* da `code-analyst`; a spec pedia as duas onde estavam.
- Fora do inventário: `diagnose-session` (são cinco subcomandos) e os *Credits* da `capture-note`, `adr-new` e `compile-wiki`, como o `AGENTS.md` pede.
- O texto das skills e da documentação partiu do da spec; as rondas de review reescreveram partes dele (passo 4 da `create-agents-md`, ponto 9 e refutador da `code-analyst`, `gone` na `wiki-lint`, `adr-new`).
- Fora da spec, a pedido do utilizador (ronda 4): a `code-analyst` passava caminhos e nomes de branch da alteração em análise para comandos com aspas duplas ou sem aspas, o que corria um `$(…)` escrito no nome; é um problema anterior à F0008. Agora vão entre aspas simples, e um nome com uma aspa (também as curvas, que o PowerShell lê como aspas) não entra em nenhum comando. Na `review-pr` mudou o único comando com um nome vindo do PR, o `git fetch origin '<baseRefName>'`.

## 4. Não verificado

- `python scripts/lint_skills.py --base origin/main`: só passa depois do `chore(release)`, como a spec diz.
- «Como testar», passos 1 e 2 sobre as sessões reais do utilizador: não li sessões reais; corri os mesmos comandos sobre sessões temporárias (§5).
- «Como testar», passos 3 e 4 (`claude --plugin-dir` com a `create-agents-md` e a `code-analyst`): precisam de uma sessão interativa. O texto das fases 2, 3 e 5 não tem testes automáticos.

## 5. Como correr a verificação

Corridos ao mesmo tempo, todos com código de saída 0:

- `python scripts/test_session_timeline.py` — 64 testes, OK.
- `python scripts/test_check_links.py` — 45 testes, OK.
- `python scripts/test_lint_skills.py` — 83 testes, OK.
- `python scripts/lint_skills.py` — «OK: no problems found.»
- `python scripts/sync_manifests.py --check` — «OK: manifests in sync.»
- `claude plugin validate .`, `./plugins/dev-tools`, `./plugins/git-workflow` e `./plugins/knowledge-base` — «Validation passed» nos quatro.
- `python scripts/run_evals.py --skill …`, corrido pelo agente principal nas oito skills alteradas (`create-agents-md`, `diagnose-session`, `code-analyst`, `review-pr`, `adr-new`, `capture-note`, `compile-wiki`, `wiki-lint`) — todas passam, com 1.00 em cada caso. Três foram repetidas porque o limite de uso cortou a primeira corrida; a `code-analyst` e a `review-pr` foram repetidas sobre o texto final, depois das rondas 4 e 5. Só a `review-pr` tem casos além da ativação da skill, por isso o comportamento novo não fica coberto por evals.

Vermelho antes do código:

- `test_session_timeline.py`, com o subparser `prompts` e stubs que lançam `NotImplementedError`: 38 corridos, 19 erros (os 12 testes novos, contando os 8 subcasos de `test_prompts_redacts_secrets`), todos pelo stub.
- `test_check_links.py`, com um stub de `repo_root`: 37 corridos, 6 falhas em 4 testes (`missing_file`, `one_line_list`, `paths_outside` com 3 subcasos, `git_worktree`), todas por faltar o achado `gone`.

Os outros 4 testes de `NoteFiles` passavam antes do código, por serem negativos ou de regressão. Provados partindo o `check_links.py` e repondo uma cópia idêntica: sem a condição do modo, falha `test_research_kb_is_skipped`; com todas as entradas dadas como `gone`, falham `test_existing_files_are_fine` e `test_articles_still_checked`; com a KB como raiz quando não há repositório, falha `test_outside_a_git_repository_is_skipped`; sem o achado `broken`, falha `test_articles_still_checked`. Depois de repor, 37 passam.

«Como testar o PR», com duas sessões e uma KB temporárias, apagadas no fim:

- Passo 1: `prompts --projects <tmp> --limit 5` → `projects: …`, uma linha por pedido e `2 prompts in 2 sessions`.
- Passo 2: com `--match "usa sempre o pnpm"` e uma frase inventada → as duas linhas, `not found: isto foi mesmo inventado` e `2 prompts on 2 separate days`.
- Passo 5: `check_links.py <kb>` com `files: src/nada.ts` → `notes/n.md:4: [gone] src/nada.ts`.

## Review round 1

- **Majors** — (1) a `create-agents-md` pergunta antes de correr o que lê sessões e o `find` limpa o `first_prompt`; (2) filtro de segredos alargado e sem os padrões quadráticos; (3) as citações vão para a linha de comandos só com letras, algarismos e espaços; (4) termos, pastas e caminhos da `code-analyst` entre aspas simples, numa só chamada `git grep`; (5) as decisões procuram-se na base real, e uma decisão alterada pela branch continua em vigor na versão da base.
- **Minors** — 6 a 16 aplicados: refutador, pastas reais e indentação na `code-analyst`; `wiki-lint` (`:(top)`, sem commit pergunta); comentários YAML e caracteres de controlo no `check_links.py`; surrogates e fecho do texto colado no leitor de sessões; `compile-wiki`, `create-agents-md` (0, 1 e 5 candidatos), `diagnose-session`, `adr-new`, créditos, README e testes em falta.
- O ponto de partida do revisor para o filtro foi ajustado: apanha sufixos (`DB_PASSWORD_PROD`), `==`, JSON escapado e a password de um URL com `@`; um `Bearer`/`Basic` solto só é limpo com um algarismo, para «basic configuration» ficar intacto.
- O limite das 8 horas só separa em dois dias quando as horas caem em datas diferentes, como a spec define; o teste usa 20:00 mais 7 h 59 e mais 8 h.

Vermelho antes do código:

- `test_session_timeline.py`: 49 corridos sem o teste de desempenho, 27 falhas (`find` sem limpar, surrogate, texto colado e 24 formas de segredo); o de desempenho, corrido à parte, não acabou em 60 s com os padrões antigos. Depois, a forma «JSON escapado com espaços» falhou sozinha antes de entrar no padrão.
- `test_check_links.py`: 42 corridos, 6 falhas (comentário YAML nas várias formas e caracteres de controlo).

Os testes de fronteira e negativos que já passavam foram provados partindo cada alvo e repondo uma cópia idêntica: `normalise`, `SITTING`, a limpeza da linha `not found:`, `COMMAND_PREFIXES`, o separador obrigatório do padrão, o `--limit`, `outside`, a condição do modo e o `repo_root`; cada quebra fez falhar o teste respetivo.

## Review round 2

- **Majors** — (1) uma palavra comum ou um marcador de lista a seguir a um nome já não é apagada, e a `create-agents-md` diz o que fazer com um `[redacted]`; (2) uma aspa por fechar apaga até ao fim da linha, e entram os pares “…”, ‘…’ e «…»; (3) marcação (`**`, `_`, crase) a seguir ao separador já não protege o valor.
- **Minors** — 4 a 12 aplicados: flags compostas e os esquemas `Token`, `Digest` e `ApiKey`; `strip_pasted` sem o caso quadrático; aspa a meio de um nome (`it's.py`) no `check_links.py`; testes em falta; `core.quotePath=false`, pastas lidas na base e refutador na `code-analyst`; `adr-new`; este registo.
- Vermelho antes do código: `test_session_timeline.py` com 55 corridos e 33 falhas; `test_check_links.py` com 45 corridos e 2 falhas (`it's.py`). Uma asserção nova pedia que a segunda palavra de um valor sem aspas saísse, o que o filtro nunca fez: foi corrigida no teste.
- Os testes que já passavam foram provados partindo cada alvo e repondo uma cópia idêntica: os nomes `palavra-passe`, `passwd`, `passphrase` e `account_key`, o fecho da aspa, o `_` do `normalise`, os ids `x` e `xy`, a etiqueta sem id, o comentário em `articles:`, o `#` dentro de um nome e o `\u202e`.

## Review round 3

- **Major** — (1) uma aspa seguida de uma letra ou de outra aspa já não fecha um valor, por isso uma aspa por fechar apaga até ao fim da linha em vez de emparelhar com uma linha seguinte; o mesmo no JSON escapado, e “…” já não atravessa outra `“`. Os valores com várias linhas e o JSON compacto continuam apagados, exceto, nessa ronda, um valor com várias linhas dentro de aspas exteriores (corrigido na ronda 4).
- **Minors** — (2) um nome entre aspas ou crases já não leva o resto da linha; (3) mais marcadores de lista (`+`, `•`, `>`, `–`, `1.`, `2)`); (4) flags em listas de argumentos (`"--api-key", "V"`), `--private-key`, `--account-key`, `--senha` e `--token Bearer V`; (5) o número do `-eyJ` em §2; (6) a `create-agents-md` diz para citar só um lado de um `[redacted]`; (7) a frase sobre a `adr-new` em §3.
- O filtro não volta a ser alargado: o que sobra está declarado em §2.
- Vermelho antes do código: `test_session_timeline.py` com 59 corridos e 21 falhas. O caso do JSON compacto e o de um segredo a seguir a um nome entre aspas já passavam, e foram provados partindo o código e repondo uma cópia idêntica.

## Review round 4

Pedida pelo utilizador para fechar o que estava em aberto; reabre o filtro, que a ronda 3 tinha dado por fechado.

- Um valor com várias linhas dentro de aspas exteriores volta a ser apagado (com a exceção que a ronda 5 trouxe, declarada em §2). A correção sugerida foi ajustada: tratava `"` a seguir a `'` de forma diferente do inverso, e `curl -d "password='a\nV'"` continuava a passar. O lookahead ficou simétrico.
- Um número curto (`senha: 123`, `password: 42)`) já não conta como marcador de lista; um número de lista só conta no início de uma linha nova.
- Segredos em prosa, pela regra de §2.
- `code-analyst` e `review-pr`: nomes entre aspas simples (§3). Os comandos foram experimentados num repositório temporário, em Bash e PowerShell, com os ficheiros `$(echo x).py` e `a b.py` e a branch `feature/$(id)`: nada foi executado a partir dos nomes. No PowerShell, `’` fecha uma string de aspas simples, por isso a regra também a exclui.
- Vermelho antes do código: `test_session_timeline.py` com 62 corridos e 16 falhas. Os casos negativos, que já passavam, foram provados partindo o código e repondo uma cópia idêntica.

## Review round 5

- **Major** — as listagens da `code-analyst` (`--stat`, `--name-only`, `--numstat`, `--name-status`, `status --short`, `ls-files`) passam a usar `core.quotePath=false`: sem isso, `src/decisão.py` vinha entre aspas e a regra das aspas deixava-o fora da review. Experimentado num repositório temporário: nomes acentuados saem como são, um nome com `"` continua a vir entre aspas, e o `status --short` também põe entre aspas um nome com espaço (a lista de ficheiros novos vem do `ls-files`, que não põe).
- **Minors** — um ficheiro com uma aspa no nome é revisto pelo diff do intervalo inteiro, sem o caminho no comando, e só fica `skipped` se isso não for possível; aspas coladas a um valor à maneira da shell (`password='it'"'"'s…'`) voltam a ser apagadas até ao fim da linha; `é` escrito como `e` mais U+0301 é reconhecido em prosa; o limite da regra de prosa em §2 ficou mais largo, sem código.
- Vermelho antes do código: `test_session_timeline.py` com 64 corridos e 4 falhas. Os casos que já passavam (aspa exterior no fim, antes de `}` ou de `)`) cobrem o que a correção não podia partir.

## 6. Inventário

Novos:

- `docs/changes/features/F0008-past-decisions-and-corrections/README.md` — a spec aprovada (não a editei).
- `docs/changes/features/F0008-past-decisions-and-corrections/RESULT.md`

Alterados:

- `plugins/dev-tools/scripts/session_timeline.py` — subcomando `prompts` e filtro de segredos.
- `scripts/test_session_timeline.py` — `PromptsTests` e `ReviewTests`.
- `plugins/knowledge-base/scripts/check_links.py` — achado `gone`.
- `scripts/test_check_links.py` — `NoteFiles`.
- `plugins/dev-tools/skills/create-agents-md/SKILL.md` — correções repetidas.
- `plugins/dev-tools/skills/diagnose-session/SKILL.md` — cinco subcomandos.
- `plugins/git-workflow/skills/code-analyst/SKILL.md` — decisões registadas e nomes da alteração entre aspas simples.
- `plugins/git-workflow/skills/review-pr/SKILL.md` — as decisões por acordar não são publicadas, e o nome da branch base vai entre aspas simples.
- `plugins/knowledge-base/skills/capture-note/SKILL.md` — descartado e `files:`.
- `plugins/knowledge-base/skills/adr-new/SKILL.md` — alternativas e `files:`.
- `plugins/knowledge-base/skills/compile-wiki/SKILL.md` — leva o descartado e os ficheiros para o artigo.
- `plugins/knowledge-base/skills/wiki-lint/SKILL.md` — achado `gone` e créditos.
- `plugins/knowledge-base/skills/knowledge-base/templates/notes-README.md` — campo `files`.
- `README.md`, `plugins/dev-tools/README.md`, `plugins/git-workflow/README.md`, `plugins/knowledge-base/README.md`, `docs/testing.md`, `AGENTS.md` — documentação e créditos.
- `docs/changes/features/README.md` — linha da F0008.
