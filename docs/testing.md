# Testes

O Syntraq ainda não tem testes automáticos nem CI: só corre a app GitGuardian nos PRs. Até haver, estas verificações correm à mão antes de cada commit.

## Verificações

- **Manifestos** — `claude plugin validate .` (o marketplace) e `claude plugin validate ./plugins/<plugin>` (cada plugin alterado).
- **Descrições das skills** — numa só linha, até 1024 caracteres cada:

  ```bash
  python - <<'PY'
  import glob
  for p in glob.glob('plugins/*/skills/*/SKILL.md'):
      front = open(p, encoding='utf-8').read().split('---')[1].splitlines()
      v = next((l[len('description:'):].strip() for l in front if l.startswith('description:')), None)
      if v is None:
          print('sem description', p)
      elif v[:1] in '>|':
          print('description em bloco (>, |): escreve-a numa só linha', p)
      else:
          if len(v) > 1 and v[0] == v[-1] and v[0] in '"\'':  # tira as aspas que a envolvem
              v = v[1:-1].replace('\\"', '"').replace('\\\\', '\\') if v[0] == '"' else v[1:-1].replace("''", "'")
          if len(v) > 1024:
              print(len(v), p)
  PY
  ```

  Mede o valor da descrição sem as aspas que a envolvem. Descrições em bloco (`>` ou `|`) não são aceites — cada descrição fica numa só linha —, por isso o script não precisa de um parser de YAML: o Claude Code aceita descrições sem aspas com `: ` no meio, que um parser estrito rejeita.

- **Skills `-word` do `reports`** — depois de mudar `plugins/reports/references/`, `python plugins/reports/scripts/sync_word_skill.py`; com `--check` só confirma que as cópias batem certo.

## Experimentar uma skill

A partir do clone, sem instalar o plugin:

```bash
claude --plugin-dir ./plugins/<plugin>
```

Faz o pedido que a skill deve apanhar (os exemplos estão na `description`) e confirma que ela arranca, segue os passos e para nos portões onde deve perguntar. Diz no PR, em *Como testar*, o pedido feito e o que viste.
