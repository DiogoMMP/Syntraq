# Versões e lançamentos

Cada plugin tem a sua versão, em `plugins/<plugin>/.claude-plugin/plugin.json`, e segue [semver](https://semver.org/lang/pt-BR/):

| Sobe | Quando | Exemplo |
| :--- | :--- | :--- |
| **Patch** (1.3.4 → 1.3.5) | Correções e afinações que não mudam a forma de usar o plugin | uma regra corrigida, um modelo por defeito |
| **Minor** (1.4.0 → 1.5.0) | Uma skill nova, um comportamento novo, uma IA nova suportada | a `review-pr` |
| **Major** (1.7.0 → 2.0.0) | Uma mudança que obriga quem usa a fazer algo diferente | uma skill renomeada ou removida, um formato de registos alterado, uma configuração nova obrigatória |

## Como se lança

1. O trabalho vive numa `feature/<slug>`, `fix/<slug>` ou `docs/<slug>`.
2. Antes do PR, a versão de cada plugin alterado sobe num commit à parte: `chore(release): bump <plugin> to X.Y.Z`. Só os plugins alterados — outro plugin com o mesmo número não faz parte do lançamento. Uma branch que só muda documentação do repositório não sobe nenhuma versão. O CI recusa um PR que mude um plugin sem subir a versão (exceto o `README.md` do plugin); à mão, `python scripts/lint_skills.py --base origin/main`.
3. O PR entra na `main` com merge commit. A `main` é o que se instala: quem já tem o marketplace recebe as versões novas com `/plugin marketplace update syntraq`.
