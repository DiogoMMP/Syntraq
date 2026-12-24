# 📦 Pull Request

## 🔍 Tipo de alteração

- [ ] Skill nova 🚀
- [ ] Correção ou afinação de uma skill 🐞
- [ ] Documentação 📝
- [ ] Chore / manutenção 🔧
- [ ] BREAKING CHANGE 💥 (skill renomeada ou removida, formato de registos alterado, configuração nova obrigatória)

**Versões:** <!-- ex.: Syntraq 1.0.0 → 1.1.0 (git-workflow 1.9.0 → 1.10.0) -->

---

## 📋 Descrição

<!-- O que muda para quem usa os plugins, e porquê. -->

---

## 🧪 Como testar

<!-- Experimentar a partir do clone, sem instalar: claude --plugin-dir ./plugins/<plugin>. Diz o pedido a fazer e o que se deve ver. -->

1.
2.

---

## ✅ Checklist

- [ ] `claude plugin validate .` e `claude plugin validate ./plugins/<plugin>` passam
- [ ] A `description` de cada skill alterada tem até 1024 caracteres
- [ ] A versão de cada plugin alterado e a do Syntraq subiram no commit `chore(release): release Syntraq X.Y.Z`, com a secção nova no `CHANGELOG.md` da raiz (patch, minor ou major, conforme o `AGENTS.md`)
- [ ] Skill nova ou renomeada: descrições no `marketplace.json` e no `plugin.json`, README do plugin e tabela do README da raiz atualizados
- [ ] Mudanças em `plugins/academic-writing/references/`: `python plugins/academic-writing/scripts/sync_word_skill.py --check` passa
- [ ] Ideias adaptadas de outro projeto têm créditos (secção *Credits* na skill e linha em *Créditos* no README)
- [ ] Markdown sem quebras de linha a meio dos parágrafos

---

## 🔗 Issues relacionadas

<!-- "Closes #123" fecha a issue ao fazer merge na main. -->
