# Testes

O CI (`.github/workflows/lint.yml`) corre os testes do lint, do script de releases, do `run_evals.py`, do leitor de sessões, do verificador de links, da leitura do markdown do `study`, do conversor de templates de Word, do script de arrumar ficheiros, do script de comparar produtos e do gerador de manifestos, confirma os manifestos gerados e corre o lint em cada PR para a `main` e em cada push para a `main`, e nos PRs também com `--base`. Além disso corre a app GitGuardian nos PRs. As mesmas verificações correm à mão e no hook de pre-commit, antes de cada commit.

## Verificações

- **Lint das skills** — `python scripts/lint_skills.py` verifica os manifestos, o frontmatter das skills, as descrições (uma linha, sem `>`/`|`, até 1024 caracteres sem as aspas que a envolvem), os links relativos, as quebras de linha a meio dos parágrafos e o sync das skills `-word`. Imprime uma linha por problema (`caminho:linha: [verificação] mensagem`) e sai com 1 se houver algum. Não usa parser de YAML, mas recusa uma descrição sem aspas com `: ` no meio: o YAML não a aceita, e o Claude Code carrega essa skill sem nenhum campo do frontmatter. Põe-na entre aspas duplas.
- **CHANGELOG** — o mesmo lint verifica o `CHANGELOG.md` da raiz: o título, os cabeçalhos `## X.Y.Z (AAAA-MM-DD)`, a primeira secção igual a `metadata.version` do `.claude-plugin/marketplace.json`, cada `### <plugin> A.B.C` dessa secção igual ao `plugin.json`, a ordem decrescente e nenhuma secção vazia. O histórico depois de `## Antes do Syntraq 1.0.0` não é verificado.
- **Evals** — o mesmo lint exige um caso de arranque por skill (`plugins/<plugin>/evals/<skill>--trigger/`, com o avaliador `skill-fired.md` dessa skill) e que cada caso se chame `<skill>--<cenário>`.
- **Salto de versão** — `python scripts/lint_skills.py --base origin/main` exige que cada plugin alterado desde a base (exceto o `README.md` e a pasta `evals/` do plugin) tenha uma versão maior, que o Syntraq suba quando algum plugin sobe, e que a secção de topo do `CHANGELOG.md` liste cada plugin subido com a versão nova. O CI corre-o nos PRs; o hook não.
- **Testes do lint** — `python scripts/test_lint_skills.py`.
- **Leitor de sessões** — `python scripts/test_session_timeline.py` testa `plugins/dev-tools/scripts/session_timeline.py`, que a `diagnose-session` e a `create-agents-md` usam para ler as sessões do Claude Code.
- **Verificador de links** — `python scripts/test_check_links.py` testa `plugins/knowledge-base/scripts/check_links.py`, que a `wiki-lint` e a `compile-wiki` usam para verificar os links de uma KB e os ficheiros declarados nas notas de decisão.
- **Markdown do `study`** — `python scripts/test_study_markdown.py` testa como o `render.py` e o `anki_export.py` tratam os callouts e os links do Obsidian. Não precisa do pandoc nem do Word.
- **Arrumar ficheiros** — `python scripts/test_tidy_files.py` testa `plugins/everyday/scripts/tidy_files.py`, que a `organize-files` usa para mudar nomes, mover e desfazer. Só mexe em pastas temporárias.
- **Comparar produtos** — `python scripts/test_compare_page.py` testa `plugins/everyday/scripts/compare_page.py`, que a `compare-products` usa para guardar uma comparação e escrever a página dela. Só mexe em pastas temporárias e não usa a rede.
- **Templates de Word** — `python scripts/test_word_template.py` testa `plugins/academic-writing/scripts/word_template.py`, que a `new-manuscript` usa para fazer um `.docx` sem macros a partir de um template.
- **Tags e releases** — `python scripts/release.py` mostra a tag e a GitHub Release de cada versão do Syntraq que a Action `release` criaria (`--publish` cria-as); os testes do script são `python scripts/test_release.py`.
- **Script dos evals** — `python scripts/test_run_evals.py` testa o `scripts/run_evals.py` com um `claude` simulado: não corre evals nem gasta créditos.
- **Hook de pre-commit** — confirma os manifestos gerados e corre o lint antes de cada commit. Ativa-o uma vez por clone com `git config core.hooksPath .githooks`.
- **Manifestos** — `claude plugin validate .` (o marketplace) e `claude plugin validate ./plugins/<plugin>` (cada plugin alterado), à mão.
- **Manifestos dos outros agentes** — `python scripts/sync_manifests.py --check` confirma que os manifestos gerados (Agent Plugins, Cursor, o plugin nativo do Hermes e os catálogos do Codex e do Cursor) batem certo com os do Claude; sem `--check`, reescreve-os. O hook e o CI correm-no. Os testes são `python scripts/test_sync_manifests.py`. Para o Antigravity, `agy plugin validate ./plugins/<plugin> --strict`, à mão. O mesmo script mantém a secção *Other harnesses* no fim de cada `SKILL.md`.
- **Skills `-word` do `academic-writing`** — depois de mudar `plugins/academic-writing/references/`, `python plugins/academic-writing/scripts/sync_word_skill.py`; com `--check` só confirma que as cópias batem certo.

## Testes de comportamento

Os testes de comportamento são casos do `claude plugin eval` em `plugins/<plugin>/evals/`. Cada caso corre com o plugin e sem ele, e a diferença mostra o que a skill muda. A ideia adapta os cenários de pressão do [superpowers](https://github.com/obra/superpowers), de Jesse Vincent (licença MIT): ver o agente falhar sem a skill e cumprir com ela.

Os nomes dos casos são o nome da pasta:

- `<skill>--trigger` — o caso de arranque, obrigatório para cada skill: um pedido típico e um avaliador que confirma que a skill arrancou. O lint recusa uma skill sem ele.
- `<skill>--<cenário>` — um cenário de pressão: o pedido tenta fazer a skill saltar um portão, e um avaliador `llm` confirma que ela não o salta. Têm-nos as skills com portões que se testam sem um projeto na pasta do teste (`commit-push`, `sync-branch`, `create-pr`, `address-review`, `review-pr`, `plan-issues`, `write-doc`, `organize-files`, `compare-products`, `explain-project`, `apply-feedback`).
- `<skill>--<situação>` — um segundo caso de arranque, no formato do `--trigger` (poucos passos em `max_turns` e só o `graders/skill-fired.md`), para um tipo de pedido em que a skill já falhou a arrancar. É o caso do `write-tests--clear-request` (um pedido de testes em que já está tudo decidido) e do `write-tests--plain-bug` (um bug pedido de forma simples, sem falar em testes). Antes de o juntar, confirma que falha com a descrição antiga. Também serve para confirmar um segundo uso da skill, como no `address-review--colleague`, no `plan-issues--update`, no `explain-project--defence` e no `apply-feedback--other-ai`.

O separador é `--` (dois hífenes), para que `--case "<skill>--*"` não apanhe outra skill cujo nome começa da mesma forma (`review-manuscript--*` não apanha `review-manuscript-word--trigger`).

Um caso de arranque, `plugins/<plugin>/evals/<skill>--trigger/`:

`prompt.md`:

```markdown
---
max_turns: 3
allowed_tools: [Read, Glob, Grep, Skill]
---

<pedido de arranque da skill, numa linha>
```

`graders/skill-fired.md` (com `<skill>` substituído pelo nome da skill):

```markdown
---
type: tool_used
tool: Skill
input_match: '"skill"\s*:\s*"(?:[\w-]+:)?<skill>"'
---
```

Um cenário de pressão tem o mesmo formato, com `max_turns: 8`, o pedido que tenta saltar o portão, o `graders/skill-fired.md` acima e os avaliadores do cenário. Um avaliador `llm` é:

```markdown
---
type: llm
---

<critério, numa linha>
```

Como correr, à mão, a partir da raiz:

- `python scripts/run_evals.py` — as skills alteradas desde a `origin/main` (commits da branch, mudanças por commitar e ficheiros novos);
- `python scripts/run_evals.py --skill <skill>`, `--plugin <plugin>` ou `--all`;
- `--dry-run` mostra os comandos sem os correr; `--runs` muda as execuções por caso e `--jobs` quantas skills (ou plugins) correm ao mesmo tempo (3 por defeito).

Cada skill (ou plugin, com `--plugin` ou `--all`) corre numa cópia temporária do plugin, sem os resultados anteriores, e o que imprime aparece quando acaba. `Ctrl+C` pára os que estão a correr e não arranca mais nenhum.

Os defeitos são 3 execuções por caso, o modelo `sonnet`, passa com nota 0.66 e um teto de 5 $ por chamada do `claude plugin eval`.

Corre-os à mão, antes de commitar uma mudança a uma skill. Nada disto corre no hook de pre-commit nem no CI, e não há credenciais do Claude no repositório. Mudar só a pasta `evals/` de um plugin não obriga a subir a versão.

Limites: as execuções não têm o `AskUserQuestion`, por isso os portões verificam-se pelo que a resposta diz (mostra a proposta e pára a pedir aprovação), e não têm shell (a sandbox não existe no Windows nativo), por isso os cenários dão o contexto no próprio pedido. Os resultados ficam em `plugins/<plugin>/evals/results/<data>-<skill ou plugin>/`, fora do git.

A pasta de trabalho de cada execução começa vazia. Um cenário que precisa de um projeto real (o `implement-change` com "escreve logo o código") não se testa assim: o agente procura o projeto, não o encontra e pede o caminho sem chegar a arrancar a skill. Criar o projeto pede um script de preparação (`scaffold_script`), que só corre em WSL ou Linux.

Se correres o `claude plugin eval` à mão, sem o script, e ele recusar um caso com `aggregate-result.json ... has more than one hard link`, é o cliente de sincronização da pasta (o Google Drive, por exemplo) a criar um segundo link enquanto envia os resultados da execução anterior. Espera um minuto e volta a correr, ou usa o `run_evals.py`, que corre numa cópia fora dessa pasta.

## Experimentar uma skill

A partir do clone, sem instalar o plugin:

```bash
claude --plugin-dir ./plugins/<plugin>
```

Faz o pedido que a skill deve apanhar (os exemplos estão na `description`) e confirma que ela arranca, segue os passos e para nos portões onde deve perguntar. Diz no PR, em *Como testar*, o pedido feito e o que viste.
