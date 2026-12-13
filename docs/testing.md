# Testes

O CI (`.github/workflows/lint.yml`) corre os testes do lint e do script de releases e o lint em cada PR para a `main` e em cada push para a `main`, e nos PRs também com `--base`. Além disso corre a app GitGuardian nos PRs. As mesmas verificações correm à mão e no hook de pre-commit, antes de cada commit.

## Verificações

- **Lint das skills** — `python scripts/lint_skills.py` verifica os manifestos, o frontmatter das skills, as descrições (uma linha, sem `>`/`|`, até 1024 caracteres sem as aspas que a envolvem), os links relativos, as quebras de linha a meio dos parágrafos e o sync das skills `-word`. Imprime uma linha por problema (`caminho:linha: [verificação] mensagem`) e sai com 1 se houver algum. Não usa parser de YAML, mas recusa uma descrição sem aspas com `: ` no meio: o YAML não a aceita, e o Claude Code carrega essa skill sem nenhum campo do frontmatter. Põe-na entre aspas duplas.
- **CHANGELOG** — o mesmo lint verifica o `CHANGELOG.md` de cada plugin que o tem: o título, os cabeçalhos `## X.Y.Z (AAAA-MM-DD)`, a primeira secção igual à versão do `plugin.json`, a ordem decrescente das versões e que nenhuma secção está vazia.
- **Salto de versão** — `python scripts/lint_skills.py --base origin/main` exige que cada plugin alterado desde a base (exceto o `README.md` e o `CHANGELOG.md` do plugin) tenha uma versão maior no `plugin.json`. O hook não o corre (falharia em todos os commits antes do `chore(release)`); corre-o à mão antes do PR. O CI corre-o em cada PR.
- **Testes do lint** — `python scripts/test_lint_skills.py`.
- **Tags e releases** — `python scripts/release_plugins.py` mostra as tags e as GitHub Releases que a Action `release` criaria (`--publish` cria-as); os testes do script são `python scripts/test_release_plugins.py`.
- **Hook de pre-commit** — corre o lint antes de cada commit. Ativa-o uma vez por clone com `git config core.hooksPath .githooks`.
- **Manifestos** — `claude plugin validate .` (o marketplace) e `claude plugin validate ./plugins/<plugin>` (cada plugin alterado), à mão.
- **Skills `-word` do `reports`** — depois de mudar `plugins/reports/references/`, `python plugins/reports/scripts/sync_word_skill.py`; com `--check` só confirma que as cópias batem certo.

## Experimentar uma skill

A partir do clone, sem instalar o plugin:

```bash
claude --plugin-dir ./plugins/<plugin>
```

Faz o pedido que a skill deve apanhar (os exemplos estão na `description`) e confirma que ela arranca, segue os passos e para nos portões onde deve perguntar. Diz no PR, em *Como testar*, o pedido feito e o que viste.
