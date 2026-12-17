# Versões e lançamentos

Cada plugin tem a sua versão, em `plugins/<plugin>/.claude-plugin/plugin.json`, e segue [semver](https://semver.org/lang/pt-BR/):

| Sobe | Quando | Exemplo |
| :--- | :--- | :--- |
| **Patch** (1.3.4 → 1.3.5) | Correções e afinações que não mudam a forma de usar o plugin | uma regra corrigida, um modelo por defeito |
| **Minor** (1.4.0 → 1.5.0) | Uma skill nova, um comportamento novo, uma IA nova suportada | a `review-pr` |
| **Major** (1.7.0 → 2.0.0) | Uma mudança que obriga quem usa a fazer algo diferente | uma skill renomeada ou removida, um formato de registos alterado, uma configuração nova obrigatória |

## Como se lança

1. O trabalho vive numa `feature/<slug>`, `fix/<slug>` ou `docs/<slug>`.
2. Antes do PR, a versão de cada plugin alterado sobe num commit à parte: `chore(release): bump <plugin> to X.Y.Z`. Só os plugins alterados — outro plugin com o mesmo número não faz parte do lançamento. O mesmo commit leva a secção nova no topo do `plugins/<plugin>/CHANGELOG.md`, no formato e na voz abaixo. A `commit-push` escreve-a com a skill `release-notes` quando sobe a versão; também se pode pedir à parte (por exemplo "escreve as notas da versão X.Y.Z do <plugin>"). Uma branch que só muda documentação do repositório não sobe nenhuma versão. O CI recusa um PR que mude um plugin sem subir a versão (exceto o `README.md`, o `CHANGELOG.md` e a pasta `evals/` do plugin); à mão, `python scripts/lint_skills.py --base origin/main`. Depois de subir a versão, `python scripts/sync_manifests.py` atualiza os manifestos dos outros agentes, que entram no mesmo commit.
3. O PR entra na `main` com merge commit. A `main` é o que se instala: quem já tem o marketplace recebe as versões novas com `/plugin marketplace update syntraq`.
4. Depois do merge, a Action `release` cria a tag `<plugin>-vX.Y.Z` e a GitHub Release com o texto da secção. Se falhar, corre-se outra vez em *Actions → release → Run workflow*, e só cria o que falta. À mão, `python scripts/release_plugins.py` mostra o que seria criado. O README de cada plugin mostra a sua última versão com um emblema filtrado pela sua tag, porque o GitHub só marca uma release como "Latest" por repositório (a que ele escolhe sozinho).

## O CHANGELOG

Cada plugin tem um `CHANGELOG.md`, em português de Portugal, com uma secção por versão, da mais recente para a mais antiga. Termos técnicos, nomes de skills, comandos e caminhos ficam como estão.

```markdown
# Histórico de versões — <plugin>

Mudanças de cada versão do plugin `<plugin>`, da mais recente para a mais antiga.

## X.Y.Z (AAAA-MM-DD)

<parágrafo de abertura: o que esta versão faz por quem usa, a maior mudança primeiro>

### <nome-da-skill>

- **<frase que diz o que funciona agora>.** <o que estava mal ou faltava, e porquê>. (#N)
```

- O título é `# Histórico de versões — <plugin>`, com travessão.
- O cabeçalho de versão é exatamente `## X.Y.Z (AAAA-MM-DD)`, com a data do commit da `main` onde a versão entrou.
- Usa-se uma secção `### <skill>` por skill afetada quando a versão mexe em duas ou mais skills; quando mexe numa só, ou só em ficheiros partilhados, os pontos vêm logo a seguir ao parágrafo. Scripts, referências partilhadas e manifestos vão em `### Manutenção`, no fim.
- `(#N)` é o número do PR; sem PR, o ponto termina sem parênteses.
- Voz ativa e concreta, para quem usa ("A skill pergunta agora…"), sem descrever internals.
- Na primeira versão do plugin, o parágrafo diz que é a primeira versão publicada, e há um ponto por skill com o que ela faz.
- O lint verifica o título, os cabeçalhos, que a primeira secção é a versão do `plugin.json`, a ordem decrescente e que nenhuma secção está vazia. Corrigir o texto de uma versão antiga não é uma versão nova: uma mudança só ao `CHANGELOG.md` não obriga a subir a versão.
