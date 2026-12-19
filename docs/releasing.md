# Versões e lançamentos

O Syntraq tem uma versão, em `metadata.version` no `.claude-plugin/marketplace.json`, e cada plugin tem a sua, em `plugins/<plugin>/.claude-plugin/plugin.json`. Os agentes usam a versão de cada plugin para saber se há atualização; a do Syntraq dá nome a cada lançamento. Ambas seguem [semver](https://semver.org/lang/pt-BR/):

| Sobe | Quando | Exemplo |
| :--- | :--- | :--- |
| **Patch** (1.3.4 → 1.3.5) | Correções e afinações que não mudam a forma de usar o plugin | uma regra corrigida, um modelo por defeito |
| **Minor** (1.4.0 → 1.5.0) | Uma skill nova, um comportamento novo, uma IA nova suportada | a `review-pr` |
| **Major** (1.7.0 → 2.0.0) | Uma mudança que obriga quem usa a fazer algo diferente | uma skill renomeada ou removida, um formato de registos alterado, uma configuração nova obrigatória |

O Syntraq sobe tanto quanto a maior subida dos plugins do mesmo PR: um plugin minor e outro patch dão um Syntraq minor. Uma mudança só ao repositório (scripts, documentação, CI) não sobe nenhuma versão.

## Como se lança

1. O trabalho vive numa `feature/<slug>`, `fix/<slug>` ou `docs/<slug>`.
2. Antes do PR, um só commit `chore(release): release Syntraq X.Y.Z` sobe a versão de cada plugin alterado (só esses), a do Syntraq, e escreve a secção nova no topo do `CHANGELOG.md` da raiz, no formato abaixo. A `commit-push` escreve-a com a skill `release-notes`. Depois de subir as versões, `python scripts/sync_manifests.py` atualiza os manifestos dos outros agentes, que entram no mesmo commit. O CI recusa um PR que mude um plugin sem subir a sua versão (exceto o `README.md` e a pasta `evals/` do plugin), que suba um plugin sem subir o Syntraq, ou cuja secção nova não liste esse plugin com a versão nova; à mão, `python scripts/lint_skills.py --base origin/main`.
3. O PR entra na `main` com merge commit. A `main` é o que se instala: quem já tem o marketplace recebe as versões novas com `/plugin marketplace update syntraq`.
4. Depois do merge, a Action `release` cria a tag `vX.Y.Z` e a GitHub Release `Syntraq X.Y.Z`, marcada como a mais recente, com o texto da secção. Se falhar, corre-se outra vez em *Actions → release → Run workflow*, e só cria o que falta. À mão, `python scripts/release.py` mostra o que seria criado.

## O CHANGELOG

O `CHANGELOG.md` da raiz, em português de Portugal, tem uma secção por versão do Syntraq, da mais recente para a mais antiga. Termos técnicos, nomes de skills, comandos e caminhos ficam como estão.

```markdown
# Histórico de versões — Syntraq

Mudanças de cada versão do Syntraq, da mais recente para a mais antiga. Cada versão diz que plugins mudaram e para que versão.

## X.Y.Z (AAAA-MM-DD)

<parágrafo de abertura: o que esta versão faz por quem usa, a maior mudança primeiro>

### <plugin> A.B.C

- **<frase que diz o que funciona agora>.** <o que estava mal ou faltava, e porquê>. (#N)

### Manutenção

- **<mudança no repositório que quem usa nota>.** <porquê>. (#N)
```

- O título é `# Histórico de versões — Syntraq`, com travessão.
- O cabeçalho de versão é exatamente `## X.Y.Z (AAAA-MM-DD)`, com a versão do Syntraq e a data do commit da `main` onde entrou.
- Um `### <plugin> A.B.C` por plugin que mudou, com a versão nova do plugin, pela ordem do catálogo. Dentro de um plugin, quando a versão mexe em duas ou mais skills, um `#### <skill>` por skill; quando mexe numa só, os pontos vêm logo a seguir. Scripts, referências partilhadas e manifestos vão em `### Manutenção`, no fim.
- `(#N)` é o número do PR; sem PR, o ponto termina sem parênteses.
- Voz ativa e concreta, para quem usa ("A skill pergunta agora…"), sem descrever internals.
- Uma skill nova tem um ponto com o que ela faz.
- O histórico de antes do Syntraq 1.0.0, quando cada plugin tinha as suas notas, fica no fim, depois de `## Antes do Syntraq 1.0.0`; não se acrescenta nada lá.
- O lint verifica o título, os cabeçalhos, que a primeira secção é a versão do Syntraq, que cada `### <plugin> A.B.C` dessa secção é a versão do `plugin.json`, a ordem decrescente e que nenhuma secção está vazia. Corrigir o texto de uma versão antiga não é uma versão nova.
