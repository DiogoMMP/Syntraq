# Testes

O Syntraq ainda não tem testes automáticos nem CI: só corre a app GitGuardian nos PRs. Até haver, estas verificações correm à mão antes de cada commit.

## Verificações

- **Manifestos** — `claude plugin validate .` (o marketplace) e `claude plugin validate ./plugins/<plugin>` (cada plugin alterado).
- **Descrições das skills** — até 1024 caracteres cada:

  ```bash
  python - <<'PY'
  import glob
  for p in glob.glob('plugins/*/skills/*/SKILL.md'):
      lines = open(p, encoding='utf-8').read().split('---')[1].splitlines()
      d = None
      for i, line in enumerate(lines):
          if line.startswith('description:'):
              v = line[len('description:'):].strip()
              if v[:1] in '>|':  # block scalar, measured as YAML reads it
                  block = []
                  for nxt in lines[i + 1:]:
                      if nxt.strip() and not nxt.startswith((' ', '\t')):
                          break
                      block.append(nxt)
                  ind = min((len(b) - len(b.lstrip()) for b in block if b.strip()), default=0)
                  block = [b[ind:] if b.strip() else '' for b in block]
                  kept = len(block)
                  while block and not block[-1]:
                      block.pop()
                  extra = kept - len(block)  # trailing blank lines
                  if v[0] == '|':
                      d = '\n'.join(block)
                  else:  # folded: lines join with a space, a blank line is a newline
                      d = ''
                      for b in block:
                          d += '\n' if not b else (' ' if d and not d.endswith('\n') else '') + b
                  if '+' in v:
                      d += '\n' * (1 + extra)
                  elif '-' not in v and d:
                      d += '\n'
              elif len(v) > 1 and v[0] == v[-1] and v[0] in '"\'':
                  d = v[1:-1].replace('\\"', '"').replace('\\\\', '\\') if v[0] == '"' else v[1:-1].replace("''", "'")
              else:
                  d = v
              break
      if d is None or len(d) > 1024:
          print(len(d) if d is not None else 'sem description', p)
  PY
  ```

  Mede o valor da descrição, sem as aspas que a envolvem, e lê uma descrição em bloco (`|` ou `>`, com `-` ou `+`) como o YAML a lê, quebra de linha final incluída. Não usa um parser de YAML estrito de propósito: o Claude Code aceita descrições sem aspas com `: ` no meio, que um parser estrito rejeita.

- **Skills `-word` do `reports`** — depois de mudar `plugins/reports/references/`, `python plugins/reports/scripts/sync_word_skill.py`; com `--check` só confirma que as cópias batem certo.

## Experimentar uma skill

A partir do clone, sem instalar o plugin:

```bash
claude --plugin-dir ./plugins/<plugin>
```

Faz o pedido que a skill deve apanhar (os exemplos estão na `description`) e confirma que ela arranca, segue os passos e para nos portões onde deve perguntar. Diz no PR, em *Como testar*, o pedido feito e o que viste.
