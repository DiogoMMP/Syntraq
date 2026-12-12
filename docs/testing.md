# Testes

O Syntraq ainda não tem CI: só corre a app GitGuardian nos PRs. O lint das skills e os seus testes correm à mão e no hook de pre-commit; estas verificações correm antes de cada commit.

## Verificações

- **Lint das skills** — `python scripts/lint_skills.py` verifica os manifestos, o frontmatter das skills, as descrições (uma linha, sem `>`/`|`, até 1024 caracteres sem as aspas que a envolvem), os links relativos, as quebras de linha a meio dos parágrafos e o sync das skills `-word`. Imprime uma linha por problema (`caminho:linha: [verificação] mensagem`) e sai com 1 se houver algum. Não usa parser de YAML: o Claude Code aceita descrições sem aspas com `: ` no meio, que um parser estrito rejeita.
- **Testes do lint** — `python scripts/test_lint_skills.py`.
- **Hook de pre-commit** — corre o lint antes de cada commit. Ativa-o uma vez por clone com `git config core.hooksPath .githooks`.
- **Manifestos** — `claude plugin validate .` (o marketplace) e `claude plugin validate ./plugins/<plugin>` (cada plugin alterado), à mão.
- **Skills `-word` do `reports`** — depois de mudar `plugins/reports/references/`, `python plugins/reports/scripts/sync_word_skill.py`; com `--check` só confirma que as cópias batem certo.

## Experimentar uma skill

A partir do clone, sem instalar o plugin:

```bash
claude --plugin-dir ./plugins/<plugin>
```

Faz o pedido que a skill deve apanhar (os exemplos estão na `description`) e confirma que ela arranca, segue os passos e para nos portões onde deve perguntar. Diz no PR, em *Como testar*, o pedido feito e o que viste.
