# F0001 — Lint das skills, com hook de pre-commit e GitHub Action

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| Branch | `feature/skill-lint` (PR 1) e `feature/skill-lint-2-ci` (PR 2), ambas de `main` |
| Estado | Aprovada (2026-12-12) |
| Âmbito | Um script Python sem dependências que verifica manifestos, frontmatter, descrições, links, quebras de linha e o sync das skills `-word`; um hook de pre-commit em `.githooks/`; uma GitHub Action que também verifica o salto de versão dos plugins alterados |
| Verificação | `python scripts/test_lint_skills.py` (testes do lint) e `python scripts/lint_skills.py` no repositório, que tem de passar sem erros |

## 1. Situação

Hoje nada verifica as skills automaticamente: não há CI (só a app GitGuardian corre nos PRs) nem hooks. As regras estão escritas no `AGENTS.md` e as verificações em `docs/testing.md`, para correr à mão.

**Evidência:**

- `AGENTS.md`, secção *Conventions*: descrição numa só linha, sem blocos `>`/`|`, com 1024 caracteres no máximo; Markdown sem quebras de linha; ao criar ou renomear uma skill, atualizar `marketplace.json`, `plugin.json` e os READMEs.
- `AGENTS.md`, secção *Git workflow*: cada plugin tem versão semver em `plugins/<plugin>/.claude-plugin/plugin.json`, que sobe num commit `chore(release)` antes do PR.
- `docs/testing.md`: o script de descrições (blocos recusados, aspas envolventes retiradas, sem parser YAML porque o Claude Code aceita descrições sem aspas com `: `).
- `plugins/reports/scripts/sync_word_skill.py --check`: sai com 0 quando as cópias batem certo e 1 quando não (linhas 37–40).
- `.claude-plugin/marketplace.json`: lista de `plugins`, cada um com `name` e `source` (`./plugins/<nome>`).
- Medido a 2026-12-12 na `main` (`da0d90e`): as 37 skills têm `name` igual à pasta e descrição válida; não há links relativos partidos com as regras de §3; a regra de quebras de linha de §3 não encontra nada nos 70 ficheiros `.md` abrangidos; o sync das skills `-word` está certo. Ou seja, o lint passa no repositório de hoje.

**Inventário:**

- **A** — Verificação dos manifestos (marketplace e `plugin.json`).
- **B** — Verificação do frontmatter das skills (`name` e `description`).
- **C** — Verificação das descrições (uma linha, até 1024 caracteres).
- **D** — Verificação dos links relativos.
- **E** — Verificação das quebras de linha a meio dos parágrafos.
- **F** — Verificação do sync das skills `-word`.
- **G** — Verificação do salto de versão dos plugins alterados (só com `--base`).
- **H** — Testes do lint.
- **I** — Hook de pre-commit em `.githooks/`.
- **J** — GitHub Action.
- **K** — Documentação: `docs/testing.md`, `AGENTS.md`, `README.md` (*Contribuir*) e o índice de features.

**Escala:** 6 plugins, 37 skills, 70 ficheiros `.md` verificados nas quebras de linha; o script terá cerca de 250 linhas e os testes cerca de 250.

## 2. Resultado pretendido

Antes de cada commit, o hook corre `scripts/lint_skills.py` e recusa o commit se houver erros, com uma linha por problema (`caminho:linha: [verificação] mensagem`). Em cada PR para a `main` e em cada push para a `main`, uma GitHub Action corre os testes do lint e o lint; nos PRs corre também com `--base`, que exige que cada plugin alterado tenha subido de versão face à base.

**Decisões:**

- **Sem dependências.** Só a biblioteca padrão do Python (3.9 ou mais recente). Nada de PyYAML: o Claude Code aceita descrições sem aspas com `: `, que um parser estrito rejeita.
- **Hook em `.githooks/pre-commit`**, ativado em cada clone com `git config core.hooksPath .githooks`. Sem o framework pre-commit.
- **O salto de versão só se verifica com `--base <ref>`**: na Action em PRs, e à mão (`--base origin/main`). Nunca no hook, porque o commit `chore(release)` é o último da branch e o hook falharia em todos os anteriores.
- **Uma alteração ao `README.md` de um plugin não exige salto de versão.** É documentação para pessoas; qualquer outro ficheiro em `plugins/<plugin>/` exige.
- **Templates fora das quebras de linha.** Ficheiros numa pasta `templates/` ou cujo nome contém `template` (sem distinguir maiúsculas) não são verificados: a estrutura de linhas deles é o formato do output (cartões de flashcards, blocos `:::` do pandoc).
- **Links dentro de `plugins/*/skills/`**: só se verificam os que apontam para `references/`, `reference/`, `templates/`, `scripts/` ou `assets/` (com `../` antes, ou não). Os outros links nas skills são exemplos do output que a skill produz.
- **Script e testes em `scripts/`** na raiz: `scripts/lint_skills.py` e `scripts/test_lint_skills.py` (unittest da biblioteca padrão, sem pytest).
- **Mensagens em inglês**, como as skills e os commits.
- **Dois PRs**: o lint, os testes, o hook e a documentação (PR 1); a Action e a verificação de versões (PR 2). Juntos passariam das ~400 linhas revisíveis.

**Alternativas rejeitadas:**

- *Framework pre-commit* — obriga a `pip install pre-commit` e a `pre-commit install` em cada clone; não traz nada que um script de hook não faça aqui.
- *PyYAML para o frontmatter* — rejeita descrições válidas para o Claude Code (com `: ` sem aspas), como se viu no PR #25.
- *Verificar o salto de versão no hook* — falharia em todos os commits antes do `chore(release)`.
- *`claude plugin validate` na Action* — obrigaria a instalar o Claude Code no runner, e não está provado que funcione sem autenticação. Continua como verificação local em `docs/testing.md`.

## 3. Implementação

### PR 1 — Lint, testes, hook e documentação

#### Fase 1.1 — `scripts/lint_skills.py` (novo)

Script executável (`#!/usr/bin/env python3`), só biblioteca padrão (`argparse`, `json`, `os`, `re`, `subprocess`, `sys`, `pathlib`, `urllib.parse`). Docstring de topo com o uso: `python scripts/lint_skills.py [--base REF]`.

**Estrutura:**

- `ROOT = Path(__file__).resolve().parent.parent` — a raiz do repositório. Todos os caminhos nas mensagens são relativos a `ROOT`, com `/`.
- `class Problem(NamedTuple)`: `path: str`, `line: int` (0 quando não há linha), `check: str`, `message: str`. Formato de saída: `f"{path}:{line}: [{check}] {message}"`, ou `f"{path}: [{check}] {message}"` quando `line == 0`.
- Cada verificação é uma função `check_<nome>(root: Path) -> list[Problem]`. Todas recebem a raiz como argumento (para os testes poderem usar uma pasta temporária).
- `main(argv: list[str] | None = None) -> int`: corre as verificações por esta ordem — `manifests`, `frontmatter`, `descriptions`, `links`, `hard-wraps`, `word-sync` — e, só com `--base`, `versions` (PR 2). Imprime cada problema numa linha, ordenados por caminho e linha. No fim imprime `f"{n} problem(s) found."` e devolve 1, ou `"OK: no problems found."` e devolve 0.
- `if __name__ == "__main__": sys.exit(main())`.
- Ler ficheiros sempre com `encoding="utf-8"`. Em Windows, reconfigurar a saída no início de `main`: `sys.stdout.reconfigure(encoding="utf-8")` dentro de `try/except AttributeError`.

**Funções auxiliares:**

- `md_files(root) -> list[Path]`: os ficheiros `.md` do repositório segundo `git ls-files '*.md'` corrido em `root` (`subprocess.run(["git", "ls-files", "*.md"], cwd=root, capture_output=True, text=True, check=True)`), mais os `.md` por seguir (`git ls-files --others --exclude-standard '*.md'`), para o hook ver ficheiros novos ainda não adicionados. Devolve caminhos absolutos ordenados.
- `skill_files(root) -> list[Path]`: `sorted(root.glob("plugins/*/skills/*/SKILL.md"))`.
- `split_frontmatter(lines: list[str]) -> tuple[list[str] | None, int]`: se `lines[0] == "---"` e existe um `"---"` mais abaixo, devolve as linhas entre os dois e o índice (0-based) da primeira linha depois do `---` de fecho; senão devolve `(None, 0)`.

**Verificação `manifests` (A)** — `check_manifests(root)`:

1. Ler `.claude-plugin/marketplace.json`. Erro de leitura ou JSON inválido → `Problem(".claude-plugin/marketplace.json", 0, "manifests", f"invalid JSON: {erro}")` e parar esta verificação.
2. `plugins = data.get("plugins")`; se não for lista → `"'plugins' must be a list"` e parar.
3. Para cada entrada (índice `i`): faltar `name` ou `source` (string) → `f"plugins[{i}] needs 'name' and 'source'"`, e passar à seguinte. `source` resolvido a partir de `root` (`root / source`); sem `.claude-plugin/plugin.json` nessa pasta → `f"plugins[{i}] '{name}': {source}/.claude-plugin/plugin.json not found"`.
4. Para cada `plugin.json` encontrado: JSON inválido → `Problem(<caminho do plugin.json>, 0, "manifests", f"invalid JSON: {erro}")`. `name` diferente do da entrada → `f"name '{x}' differs from the marketplace entry '{name}'"`. `version` que não case `^\d+\.\d+\.\d+$` → `f"version '{v}' is not MAJOR.MINOR.PATCH"`.
5. Cada pasta em `root / "plugins"` que não seja `source` de nenhuma entrada → `Problem(f"plugins/{pasta}", 0, "manifests", "plugin folder is not listed in .claude-plugin/marketplace.json")`. Comparar os caminhos normalizados (`(root / source).resolve()`).

**Verificação `frontmatter` (B)** — `check_frontmatter(root)`, para cada `SKILL.md`:

- Sem frontmatter (`split_frontmatter` devolve `None`) → linha 1, `"missing YAML frontmatter (--- ... ---)"`.
- Sem linha que comece por `name:` → linha 1, `"frontmatter has no 'name'"`. Com ela: o valor sem espaços e sem aspas envolventes (`"` ou `'`) diferente do nome da pasta → na linha do `name`, `f"name '{valor}' differs from the folder '{pasta}'"`.
- Sem linha que comece por `description:` → linha 1, `"frontmatter has no 'description'"`.

**Verificação `descriptions` (C)** — `check_descriptions(root)`, para cada `SKILL.md` com frontmatter e linha `description:` (os outros casos são da verificação B):

1. `v` = o resto da linha depois de `description:`, sem espaços nas pontas.
2. `v` começa por `>` ou `|` → na linha da descrição, `"block description (> or |): write it on one line"`.
3. Senão, se `len(v) > 1` e `v` começa e acaba com a mesma aspa: com `"` → `v = v[1:-1].replace('\\"', '"').replace('\\\\', '\\')`; com `'` → `v = v[1:-1].replace("''", "'")`.
4. `len(v) > 1024` → `f"description has {len(v)} characters (max 1024)"`.

É a lógica de `docs/testing.md`, que o PR 1 substitui por este comando (Fase 1.4).

**Verificação `links` (D)** — `check_links(root)`, para cada ficheiro de `md_files(root)`:

- Ignorar o conteúdo dentro de blocos de código delimitados (mesma regra de vedação de E) e de código inline (texto entre crases na mesma linha).
- Links: `re.finditer(r"\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", linha)`. Para cada alvo `u`:
  - ignorar se casar `^[a-zA-Z][a-zA-Z0-9+.-]*:` (http, https, mailto…), se começar por `#` ou se contiver `<`;
  - retirar `#...` e `?...` do fim e descodificar com `urllib.parse.unquote`;
  - se o ficheiro está em `plugins/*/skills/`, ignorar o link se `u` não casar `^(\.\./)*(references?|templates|scripts|assets)/`;
  - resolver a partir da pasta do ficheiro (`(ficheiro.parent / u)`); se não existir → na linha do link, `f"broken link: {u}"`.

**Verificação `hard-wraps` (E)** — `check_hard_wraps(root)`, para cada ficheiro de `md_files(root)` exceto os que têm um segmento `templates` no caminho ou cujo nome contém `template` (sem distinguir maiúsculas):

1. Começar depois do frontmatter, se houver (`split_frontmatter`).
2. Vedações: uma linha cujo conteúdo sem espaços começa por 3 ou mais `` ` `` ou `~` abre um bloco; o bloco fecha numa linha que, sem espaços, é só esse carácter repetido pelo menos tantas vezes como na abertura. Linhas dentro de blocos e as próprias vedações não contam.
3. Uma linha é **prosa** quando: não está vazia (depois de `strip()`); não começa por 4 espaços nem por tab; e o seu conteúdo sem espaços não casa `PROSE_EXCLUDED = re.compile(r"([-*+]\s|\d+[.)](\s|$)|#|\||>|<|!\[|\[\^|---|===|\*\*\*|:::|\$\$)")`.
4. Duas linhas de prosa seguidas → erro na segunda: `"hard-wrapped line: join it with the line above (one paragraph per line)"`.

Isto permite a continuação de um item de lista numa linha indentada (a linha anterior é o item, que não é prosa), mas apanha uma segunda linha de continuação.

**Verificação `word-sync` (F)** — `check_word_sync(root)`: se `root / "plugins/reports/scripts/sync_word_skill.py"` não existir, devolve `[]`. Senão corre `[sys.executable, <script>, "--check"]` com `cwd=root`; código de saída diferente de 0 → `Problem("plugins/reports/references", 0, "word-sync", "the -word skills' copies are out of date: run python plugins/reports/scripts/sync_word_skill.py")`.

#### Fase 1.2 — `scripts/test_lint_skills.py` (novo)

`unittest`, só biblioteca padrão. Cada teste cria um repositório mínimo numa pasta temporária (`tempfile.TemporaryDirectory`), com `git init -q` e `git add -A` (para `git ls-files` ver os ficheiros), chama a função `check_*` respetiva com essa raiz e verifica a lista de `Problem`. Importa o módulo com `sys.path.insert(0, str(Path(__file__).parent))` e `import lint_skills`. Corre com `python scripts/test_lint_skills.py` (`unittest.main()` no fim).

Auxiliar `make_repo(files: dict[str, str]) -> Path` que escreve os ficheiros (UTF-8) e faz o `git init` e o `git add`.

Testes (um método cada; "passa" = lista vazia):

- `test_manifests_ok` — marketplace com um plugin `p` em `./plugins/p`, `plugin.json` com `name: p` e `version: 1.0.0` → passa.
- `test_manifests_invalid_json` — marketplace com `{` → um problema `invalid JSON`.
- `test_manifests_unlisted_folder` — pasta `plugins/q/.claude-plugin/plugin.json` sem entrada → um problema `not listed`.
- `test_manifests_name_mismatch` e `test_manifests_bad_version` (`1.0`) → um problema cada.
- `test_frontmatter_ok`, `test_frontmatter_missing`, `test_frontmatter_name_mismatch` (pasta `a`, `name: b`).
- `test_description_quoted_1024_passes` (`description: "` + 1024 × `a` + `"`), `test_description_1025_fails`, `test_description_block_fails` (`description: >` e uma linha indentada), `test_description_unquoted_colon_passes` (`description: Does X: then Y`).
- `test_links_ok`, `test_links_broken` (`[x](docs/nope.md)` num `README.md` → um problema), `test_links_skill_example_ignored` (`[x](attempts/01.md)` num `SKILL.md` → passa), `test_links_skill_reference_broken` (`[x](references/nope.md)` num `SKILL.md` → um problema), `test_links_in_code_ignored`.
- `test_hard_wrap_detected` (duas linhas de prosa seguidas → um problema na linha 2), `test_list_continuation_ok`, `test_code_block_ignored`, `test_frontmatter_not_counted`, `test_template_excluded` (o mesmo texto em `templates/x.md` → passa), `test_nested_fence` (bloco de 4 crases com uma linha de 3 crases dentro, seguido de prosa de uma linha → passa).
- `test_main_exit_codes` — `lint_skills.main([])` corrido com `ROOT` apontado para um repositório válido devolve 0; com uma descrição de 1025 caracteres devolve 1. Para isso, `main` usa `ROOT` (variável de módulo), que o teste substitui com `unittest.mock.patch.object(lint_skills, "ROOT", raiz)`.

#### Fase 1.3 — `.githooks/pre-commit` (novo)

Script `sh`, com o bit de execução no git (`git update-index --chmod=+x .githooks/pre-commit`):

```sh
#!/bin/sh
# Syntraq pre-commit: lint the skills. Enable once per clone:
#   git config core.hooksPath .githooks
root="$(git rev-parse --show-toplevel)"
if command -v python3 >/dev/null 2>&1 && python3 -c "" >/dev/null 2>&1; then py=python3; else py=python; fi
exec "$py" "$root/scripts/lint_skills.py"
```

(O teste `python3 -c ""` evita o atalho `python3` da Microsoft Store no Windows, que existe mas não corre.)

#### Fase 1.4 — Documentação

- `docs/testing.md`: a secção *Verificações* passa a começar com o lint — `python scripts/lint_skills.py` (o que verifica, numa lista curta: manifestos, frontmatter, descrições, links, quebras de linha, sync das skills `-word`) e `python scripts/test_lint_skills.py` para os testes do próprio lint; como ativar o hook (`git config core.hooksPath .githooks`, uma vez por clone). O script de descrições em bloco Python sai (a regra fica descrita numa frase: uma linha, sem `>`/`|`, até 1024 caracteres sem as aspas, sem parser YAML porque o Claude Code aceita `: ` sem aspas). `claude plugin validate` fica como verificação à mão.
- `AGENTS.md`, secção *Commands*: acrescentar `python scripts/lint_skills.py` — lint the skills (also run by the pre-commit hook; enable it with `git config core.hooksPath .githooks`) e `python scripts/test_lint_skills.py` — the lint's own tests. Na secção *Conventions*, a frase das descrições passa a apontar para o lint em vez de `docs/testing.md`. Na *Architecture*, acrescentar `scripts/  # the skill lint and its tests` e `.githooks/  # the pre-commit hook`.
- `README.md`, secção *Contribuir*, item *Validação*: acrescentar `python scripts/lint_skills.py` (que o hook corre sozinho depois de `git config core.hooksPath .githooks`).
- `docs/changes/features/README.md`: a linha do F0001 (ver Fase 5 da skill), estado "em curso (1 de 2 PRs)".

### PR 2 — GitHub Action e verificação de versões

#### Fase 2.1 — Verificação `versions` (G) em `scripts/lint_skills.py`

- `main` aceita `--base REF` (`argparse`). Com ele, corre também `check_versions(root, base)` depois das outras.
- `check_versions(root, base) -> list[Problem]`:
  1. `mb` = `git merge-base <base> HEAD` (em `root`). Falha → `Problem("", 0, "versions", f"cannot find the merge base with {base}")`.
  2. Ficheiros alterados: `git diff --name-only <mb> HEAD`.
  3. Plugins alterados: os `<p>` dos caminhos `plugins/<p>/<resto>` em que `<resto>` não é `README.md`.
  4. Para cada um: versão em `HEAD` (de `plugins/<p>/.claude-plugin/plugin.json` no disco) e na base (`git show <mb>:plugins/<p>/.claude-plugin/plugin.json`; se não existir na base, o plugin é novo e passa). Comparar como tuplos de inteiros. Versão em `HEAD` não maior → `Problem(f"plugins/{p}/.claude-plugin/plugin.json", 0, "versions", f"{p} changed but its version is still {v_base} (bump it in a chore(release) commit)")`.
- Testes novos em `scripts/test_lint_skills.py`: `test_versions_bumped_passes`, `test_versions_not_bumped_fails`, `test_versions_readme_only_passes`, `test_versions_new_plugin_passes` — cada um com dois commits num repositório temporário (base e head; `git -c user.name=t -c user.email=t@t commit`).

#### Fase 2.2 — `.github/workflows/lint.yml` (novo)

```yaml
name: lint
on:
  pull_request:
    branches: [main]
  push:
    branches: [main]
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Lint tests
        run: python scripts/test_lint_skills.py
      - name: Lint
        run: python scripts/lint_skills.py
      - name: Version bumps
        if: github.event_name == 'pull_request'
        run: python scripts/lint_skills.py --base origin/${{ github.base_ref }}
```

#### Fase 2.3 — Documentação e fecho

- `docs/testing.md`: o CI corre os testes e o lint em cada PR e push para a `main`, e nos PRs também `--base`; à mão, antes do PR, `python scripts/lint_skills.py --base origin/main`. A frase "ainda não tem testes automáticos nem CI" sai.
- `AGENTS.md`: a secção *CI* passa a dizer o que a Action corre; *Commands* acrescenta `--base origin/main`.
- `docs/releasing.md`: no passo 2, "o CI recusa um PR que mude um plugin sem subir a versão (exceto o README do plugin)".
- `docs/changes/features/README.md`: a linha do F0001 passa a "implementada", com links para os dois RESULT.

## 4. Verificação

O repositório não tem gate próprio além destes comandos. Linha de base (2026-12-12, `da0d90e`): `claude plugin validate .` passa; o sync das skills `-word` passa; não há testes.

**PR 1 — Como testar** (na branch `feature/skill-lint`):

1. `python scripts/test_lint_skills.py` → todos os testes passam (cerca de 25), exit 0.
2. `python scripts/lint_skills.py` → `OK: no problems found.`, exit 0.
3. `git config core.hooksPath .githooks`; acrescentar uma linha `description: >` a um `SKILL.md` qualquer e tentar `git commit` → o commit é recusado com `[descriptions] block description`. Desfazer a alteração.
4. `claude plugin validate .` continua a passar.

**PR 2 — Como testar** (na branch `feature/skill-lint-2-ci`):

1. `python scripts/test_lint_skills.py` → passam, incluindo os 4 de versões.
2. `python scripts/lint_skills.py --base origin/main` → passa (a branch só muda `scripts/`, `.github/` e `docs/`, sem plugins).
3. No PR aberto no GitHub, o check `lint` aparece e passa.

## 5. Riscos

- **Falsos positivos nas quebras de linha** (uma estrutura de Markdown que a regra não conhece) — validado: a regra corre limpa nos 70 ficheiros de hoje; um falso positivo futuro corrige-se acrescentando o marcador a `PROSE_EXCLUDED`, com um teste.
- **O hook não arranca no Windows** (`python3` da Microsoft Store) — validado pelo teste `python3 -c ""` no hook e pelo passo 3 do PR 1 corrido no Windows.
- **`git merge-base` falha num checkout raso no CI** — validado por `fetch-depth: 0` na Action e pelo passo 3 do PR 2.
- **O lint diverge do que o Claude Code aceita** (por exemplo, uma descrição que ele recusa e o lint deixa passar) — `claude plugin validate` continua documentado como verificação à mão em `docs/testing.md`.

## 6. Plano de entrega — PRs

| PR | Funcionalidade | Branch | Base | Fases | Inventário | Linhas revisíveis (estim.) | Ficheiros | Depende de | Vaga |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | O lint corre à mão e no hook | `feature/skill-lint` | `main` | 1.1–1.4 | A–F, H, I, K (parcial) | ~420 (script ~230, testes ~170, hook e docs ~20) | `scripts/lint_skills.py`, `scripts/test_lint_skills.py`, `.githooks/pre-commit`, `docs/testing.md`, `AGENTS.md`, `README.md`, `docs/changes/features/README.md`, este README | — | 1 |
| 2 (fecho) | O CI corre o lint e verifica as versões | `feature/skill-lint-2-ci` | `main` | 2.1–2.3 | G, J, K (resto) | ~150 | `scripts/lint_skills.py`, `scripts/test_lint_skills.py`, `.github/workflows/lint.yml`, `docs/testing.md`, `AGENTS.md`, `docs/releasing.md`, `docs/changes/features/README.md` | PR 1 | 2 |

O PR 1 fica um pouco acima das ~400 linhas: o script e os testes de cada verificação só fazem sentido juntos, e partir as verificações por PRs deixaria o hook a correr um lint incompleto.

**Ordem dos commits:** PR 1 — o script (1.1), os testes (1.2), o hook (1.3), a documentação e o registo (1.4 e RESULT). PR 2 — a verificação de versões e os seus testes (2.1), a Action (2.2), a documentação e o fecho do registo (2.3 e RESULT). Nenhum plugin muda, por isso não há salto de versão.

## 7. Fora de âmbito

- `claude plugin validate` no CI — fica à mão (ver §2, alternativas rejeitadas).
- CHANGELOGs e releases por plugin — passo seguinte do plano, noutra mudança.
- Testes de comportamento das skills (`claude plugin eval`) — outra mudança.
