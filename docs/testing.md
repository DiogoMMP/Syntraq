# Testes

O Syntraq ainda não tem testes automáticos nem CI: só corre a app GitGuardian nos PRs. Até haver, estas verificações correm à mão antes de cada commit.

## Verificações

- **Manifestos** — `claude plugin validate .` (o marketplace) e `claude plugin validate ./plugins/<plugin>` (cada plugin alterado).
- **Descrições das skills** — até 1024 caracteres cada:

  ```bash
  python - <<'PY'
  import glob, re
  for p in glob.glob('plugins/*/skills/*/SKILL.md'):
      m = re.search(r'^description:\s*(.*)$', open(p, encoding='utf-8').read(), re.M)
      if not m or len(m.group(1)) > 1024:
          print(len(m.group(1)) if m else 'sem description', p)
  PY
  ```

- **Skills `-word` do `reports`** — depois de mudar `plugins/reports/references/`, `python plugins/reports/scripts/sync_word_skill.py`; com `--check` só confirma que as cópias batem certo.

## Experimentar uma skill

A partir do clone, sem instalar o plugin:

```bash
claude --plugin-dir ./plugins/<plugin>
```

Faz o pedido que a skill deve apanhar (os exemplos estão na `description`) e confirma que ela arranca, segue os passos e para nos portões onde deve perguntar. Diz no PR, em *Como testar*, o pedido feito e o que viste.
