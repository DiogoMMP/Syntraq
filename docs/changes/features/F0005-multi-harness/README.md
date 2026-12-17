# F0005 — Os plugins do Syntraq noutros agentes: Codex, Cursor, Antigravity e Hermes

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| Branch | `feature/multi-harness`, de `main` (um só PR) |
| Estado | Aprovada (2026-12-17) |
| Âmbito | Os 6 plugins passam a instalar-se no Codex, no Cursor, no Antigravity e no Hermes, além do Claude Code: um script, `scripts/sync_manifests.py`, gera a partir dos manifestos do Claude o `plugin.json` do padrão Agent Plugins na raiz de cada plugin, o `.cursor-plugin/plugin.json` e o plugin nativo do Hermes (`.hermes-plugin/plugin.yaml` e `.hermes-plugin/__init__.py`) de cada plugin, e os catálogos `.agents/plugins/marketplace.json` (Codex) e `.cursor-plugin/marketplace.json` (Cursor), e com `--check` o hook e o CI recusam manifestos desatualizados; o mesmo script acrescenta no fim de cada `SKILL.md` uma secção igual em todas, *Other harnesses*, com as ferramentas equivalentes de cada agente onde não há `AskUserQuestion`, subagentes, `model`, `SendMessage` ou `Skill`. Cada plugin sobe minor |
| Verificação | `python scripts/test_sync_manifests.py`, `python scripts/sync_manifests.py --check`, `python scripts/test_lint_skills.py`, `python scripts/lint_skills.py`, `claude plugin validate .` e `claude plugin validate ./plugins/<plugin>`, `agy plugin validate ./plugins/<plugin> --strict` |

## 1. Situação

O Syntraq só se instala no Claude Code: o catálogo é `.claude-plugin/marketplace.json` e cada plugin tem `plugins/<plugin>/.claude-plugin/plugin.json`. As skills (`skills/<skill>/SKILL.md`) seguem o formato aberto Agent Skills, que os outros agentes também leem, mas nenhum deles lê os manifestos do Claude, e várias skills mandam usar ferramentas que só o Claude Code tem.

**Evidência** (documentos oficiais lidos a 2026-12-17; o que não foi possível ler está marcado):

- **Agent Plugins 1.1.0** (agent-plugins.org, especificação e esquemas): um plugin é uma pasta com `plugin.json` na raiz, `skills/` opcional (cada filha direta com `SKILL.md` é uma skill), `mcp.json`, `hooks.json` e `assets/` opcionais. O `plugin.json` tem esquema fechado; obrigatórios `$schema` (`https://agent-plugins.org/schemas/1.1.0/plugin.schema.json`) e `name` (1–64 caracteres, `a-z0-9`, `-` e `.`); opcionais, entre outros, `version`, `description`, `author`, `homepage`, `repository`, `license`, `keywords`. O padrão não define um catálogo de vários plugins.
- **Codex / OpenAI** (developers.openai.com/plugins/build/plugins): o `plugin.json` na raiz do plugin é o manifesto portátil; `.codex-plugin/plugin.json` é só uma alternativa de compatibilidade. O catálogo de um repositório é `$REPO_ROOT/.agents/plugins/marketplace.json`, com `name`, `interface.displayName` e `plugins[]`; cada entrada tem `name`, `source: {"source": "local", "path": "./plugins/<nome>"}`, `policy: {"installation": "AVAILABLE", "authentication": "ON_INSTALL"}` e `category` ("Always include policy.installation, policy.authentication, and category on each plugin entry"; o único valor de `category` mostrado é `Productivity`). Adiciona-se com `codex plugin marketplace add owner/repo`; a instalação de um plugin faz-se na app desktop. A app desktop também lê `.claude-plugin/marketplace.json` ("legacy-compatible"); o CLI não o diz.
- **Cursor** (repositório oficial `github.com/cursor/plugins`, esquemas `schemas/plugin.schema.json` e `schemas/marketplace.schema.json`; as páginas de cursor.com redirecionam para outro domínio e não foram lidas): manifesto `<plugin>/.cursor-plugin/plugin.json`, esquema fechado, obrigatório só `name` (kebab-case); opcionais, entre outros, `displayName`, `description`, `version`, `author {name, email}`, `homepage`, `repository`, `license`, `keywords`, `skills`. Catálogo `.cursor-plugin/marketplace.json` na raiz: obrigatórios `name` e `plugins`; cada entrada obrigatórios `name` e `source` (caminho relativo à raiz ou URL), opcional `description`; o catálogo oficial usa também `owner {name, email}` e `metadata {description}` no topo. Não está documentado se o Cursor aceita o `plugin.json` da raiz (Agent Plugins), nem um comando para adicionar um catálogo de terceiros; o desenvolvimento local usa `~/.cursor/plugins/local`.
- **Antigravity** (antigravity.google/docs/build-plugins e /docs/plugins): manifesto `<plugin>/plugin.json` (ou `.antigravity-plugin/plugin.json`, que tem precedência); aceita Agent Plugins 1.0.0 e 1.1.0, detetado pelo `$schema`. Skills em `skills/<skill>/SKILL.md`, com o `name` do frontmatter igual à pasta. Instala-se com `agy plugin install <url do GitHub>` ou `agy plugin install <pasta>`; não lê catálogos de vários plugins. Valida-se com `agy plugin validate <pasta> --strict`. O `agy` 1.0.6 está instalado nesta máquina: com um `plugin.json` Agent Plugins na raiz de uma cópia de `plugins/project-docs`, `agy plugin validate . --strict` dá `[ok]` e "skills : 3 processed", e `claude plugin validate .` continua a passar com o `plugin.json` da raiz e o `.cursor-plugin/plugin.json` ao lado.
- **Hermes** (hermesagent.com/docs/user-guide/features/plugins e /developer-guide/plugins): "Native packages need both `plugin.yaml` and `__init__.py` with a `register(ctx)` function"; as skills de um plugin nativo só existem se `register(ctx)` chamar `ctx.register_skill(nome, Path(caminho do SKILL.md), description=…)` para cada uma, e ficam com o nome `plugin:skill` (carregadas com `skill_view("plugin:skill")`). Pacotes Agent Plugins v1 (`plugin.json` mais `skills/`) também são aceites e registam as skills como `<plugin>:<skill>`, sem Python. Instala-se com `hermes plugins install owner/repo` (`--enable` para ativar logo), e "A subdirectory install (owner/repo/path/to/plugin) downloads only that folder's files"; a documentação não diz onde procura o `plugin.yaml` numa subpasta. As skills também se instalam uma a uma com `hermes skills install owner/repo/<caminho da pasta da skill>`.
- **O superpowers** (`github.com/obra/superpowers`, MIT, versão 7.1.0, lido a 2026-12-17), que suporta estes agentes todos a partir de um repositório com um só plugin: `.codex-plugin/plugin.json` com `"skills": "./skills/"`; `.agents/plugins/marketplace.json` com `"category": "Developer Tools"` e `"policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"}`; `.cursor-plugin/plugin.json` com `"skills": "./skills/"`; `.antigravity-plugin/plugin.json`; e, para o Hermes, `.hermes-plugin/plugin.yaml` (`name`, `version`, `description`, `author`) com `.hermes-plugin/__init__.py`, cujo `register(ctx)` procura `skills/` em `../skills` ou `./skills` relativos ao próprio ficheiro, lê a `description` do frontmatter sem YAML (linha `chave: valor`, sem aspas) e chama `ctx.register_skill(name, Path(skill_md), description=description)` por cada pasta com `SKILL.md`, por ordem alfabética (um caminho em `str` em vez de `Path` faz o Hermes desativar o plugin sem aviso). Instala-se no Hermes com `hermes plugins install obra/superpowers --enable`. As ferramentas de cada agente estão em `skills/using-superpowers/references/<agente>-tools.md`: no Codex, um subagente é `spawn_agent` com `fork_turns: "none"` (com `model` e `reasoning_effort` em cada um), `wait_agent` para esperar e `followup_task` para continuar; no Antigravity, `invoke_subagent` com `TypeName` `self` ou `research`; no Hermes, `delegate_task(goal=…, context=…, role="leaf")` para um subagente e `skill_view("<plugin>:<skill>")` para outra skill. Nenhum dos agentes tem uma ferramenta equivalente ao `AskUserQuestion` documentada.
- **Manifestos de hoje:** `.claude-plugin/marketplace.json` tem `name: "syntraq"`, `owner {name, email}`, `metadata.description` e `plugins[]` com `name`, `source` (`./plugins/<plugin>`), `description` e `category` (`development` em git-workflow, dev-tools e project-docs; `productivity` em knowledge-base, study e reports). Cada `plugins/<plugin>/.claude-plugin/plugin.json` tem só `name`, `description`, `version` e `author {name, email}`. Versões a 2026-12-17: dev-tools 1.6.0, git-workflow 1.8.1, knowledge-base 2.4.3, project-docs 1.0.1, reports 1.2.0, study 1.3.5. Licença MIT (`LICENSE`).
- **Skills:** 39 `SKILL.md`. Mencionam `AskUserQuestion` 35, `Agent` 8, `SendMessage` 1, `model` 15; 36 têm `allowed-tools` no frontmatter, um campo só do Claude Code. Nenhuma usa `${CLAUDE_PLUGIN_ROOT}`.
- **Scripts e CI:** `scripts/lint_skills.py` (`check_manifests`, linha 133) e `scripts/release_plugins.py` leem a versão de `.claude-plugin/plugin.json`. `.github/workflows/release.yml` só dispara com `plugins/*/.claude-plugin/plugin.json` e CHANGELOGs. `.githooks/pre-commit` corre `exec "$py" "$root/scripts/lint_skills.py"`. O lint `--base` (`check_versions`, linha 367) exige versão maior em cada plugin alterado, exceto o `README.md`, o `CHANGELOG.md` e `evals/`.
- **`AGENTS.md`**, *Versions*: minor para "a new skill, behaviour or supported harness".

**Inventário:**

- **A** — `scripts/sync_manifests.py` (novo): gera os manifestos e a secção das skills; `--check` só compara.
- **B** — `scripts/test_sync_manifests.py` (novo): os testes do script.
- **C** — Os ficheiros gerados: `plugins/<plugin>/plugin.json`, `plugins/<plugin>/.cursor-plugin/plugin.json`, `plugins/<plugin>/.hermes-plugin/plugin.yaml` e `plugins/<plugin>/.hermes-plugin/__init__.py` (4 × 6), `.agents/plugins/marketplace.json`, `.cursor-plugin/marketplace.json`.
- **D** — `.githooks/pre-commit` e `.github/workflows/lint.yml`: o `--check` e os testes.
- **E** — Documentação: a *Instalação* do `README.md` da raiz para cada agente, a árvore do repositório, a linha de instalação dos 6 READMEs de plugin, `AGENTS.md`, `docs/testing.md`, `docs/releasing.md`.
- **F** — A secção *Other harnesses* no fim dos 39 `SKILL.md`, gerada pelo script.
- **G** — Registo: esta spec, `RESULT.md`, a linha no índice.

**Escala:** 1 script (~280 linhas), 1 ficheiro de testes (~300 linhas), 26 ficheiros gerados, 39 secções iguais geradas, ~60 linhas de documentação.

## 2. Resultado pretendido

Quem usa outro agente instala os plugins a partir deste repositório, seguindo a secção *Instalação* do `README.md`:

- **Codex:** `codex plugin marketplace add DiogoMMP/Syntraq` e depois instala os plugins na app.
- **Cursor:** clona o repositório e copia (ou liga) a pasta `plugins/<plugin>` para `~/.cursor/plugins/local/`, que lê o `.cursor-plugin/plugin.json`; o catálogo `.cursor-plugin/marketplace.json` fica pronto para quando o Cursor o ler de um repositório.
- **Antigravity:** clona o repositório e corre `agy plugin install ./plugins/<plugin>`.
- **Hermes:** `hermes plugins install DiogoMMP/Syntraq/plugins/<plugin> --enable`, que lê o plugin nativo (`.hermes-plugin/`) ou o pacote Agent Plugins (`plugin.json`); se falhar, instala as skills uma a uma com `hermes skills install DiogoMMP/Syntraq/plugins/<plugin>/skills/<skill>`.

Quem mantém o repositório só edita os manifestos do Claude. `python scripts/sync_manifests.py` reescreve os outros; o hook de pre-commit e o CI correm `python scripts/sync_manifests.py --check` e recusam um commit ou um PR em que algum esteja desatualizado. Cada `SKILL.md` acaba numa secção *Other harnesses*, igual em todas, com uma tabela das ferramentas de cada agente que fazem o papel das do Claude Code, para cumprir os mesmos passos e portões. O comportamento no Claude Code não muda.

**Decisões:**

- **Manifestos gerados, uma só fonte.** Os manifestos do Claude (`.claude-plugin/marketplace.json` e cada `.claude-plugin/plugin.json`) continuam a ser os únicos editados à mão; os outros são gerados. Decidido pelo utilizador.
- **Secção comum gerada nas skills.** Uma secção igual no fim de cada `SKILL.md`, entre marcadores, inserida e verificada pelo script; os passos atuais não mudam. Decidido pelo utilizador.
- **Cursor com o formato próprio.** Gera-se `.cursor-plugin/plugin.json` (com `"skills": "./skills/"`, como o superpowers) e `.cursor-plugin/marketplace.json`, o formato confirmado no repositório oficial. Decidido pelo utilizador.
- **Hermes com plugin nativo gerado**, além do pacote Agent Plugins: `.hermes-plugin/plugin.yaml` e um `.hermes-plugin/__init__.py` igual em todos os plugins, adaptado do do superpowers (MIT), que regista as skills de `../skills`. Decidido pelo utilizador.
- **Ferramentas concretas na secção das skills**, como as referências do superpowers: uma tabela com o Claude Code, o Codex, o Antigravity e o Hermes; o Cursor e os outros agentes usam o que o cliente oferecer. Decidido pelo utilizador.
- **Agent Plugins 1.1.0** na raiz de cada plugin (Codex, Antigravity, Hermes): a versão mais recente do padrão, aceite pelo Antigravity e validada pelo `agy` nesta máquina.
- **Campos gerados:** só os que os esquemas fechados aceitam e que existem na fonte, mais o repositório e a licença: `repository` = `https://github.com/DiogoMMP/Syntraq`, `license` = `MIT`. O Agent Plugins leva `author` só com `name`; o Cursor leva `author` com `name` e `email`, como o manifesto do Claude.
- **`category` do Codex:** `development` → `Developer Tools` (o valor do superpowers), `productivity` → `Productivity` (o valor do exemplo oficial); qualquer outra → `Developer Tools`.
- **`policy` do Codex:** `installation` `AVAILABLE` e `authentication` `ON_INSTALL`, os valores do exemplo oficial (nenhum plugin pede autenticação).
- **Formato dos ficheiros gerados:** `json.dumps(…, indent=2, ensure_ascii=False)` mais `"\n"`, escritos com fins de linha LF; o `--check` compara depois de trocar `\r\n` por `\n`, por causa do `core.autocrlf` no Windows.
- **O `--check` fora do lint.** Fica num passo próprio do hook e do CI, e não em `lint_skills.py`, para não partir os testes do lint, que criam repositórios sem os ficheiros gerados.
- **Versões:** os 6 plugins sobem minor uma vez (harness novo suportado: dev-tools 1.7.0, git-workflow 1.9.0, knowledge-base 2.5.0, project-docs 1.1.0, reports 1.3.0, study 1.4.0). Cada subida vai num commit `chore(release)` à parte com a secção do CHANGELOG, escrita pela `commit-push` com a `release-notes`, fora do implementador. O script corre depois do bump, porque os manifestos gerados levam a versão.
- **Um só PR** (~580 linhas revisíveis, acima do teto de ~400): decidido pelo utilizador, para uma só subida de versão e porque o script e a secção das skills vivem no mesmo ficheiro. Os commits separam o gerador de manifestos, a secção das skills e os ficheiros gerados, para se poderem rever um a um.

**Alternativas rejeitadas:**

- **Manifestos mantidos à mão com o lint a comparar versões:** cada versão e cada descrição editadas em 4 a 5 sítios.
- **Só Agent Plugins:** sem catálogos, e o Cursor ficaria dependente de um suporte não confirmado.
- **Reescrever as skills em termos neutros:** toca nas 39 skills, obriga a correr os evals de todas e arrisca mudar o comportamento no Claude Code.
- **`.codex-plugin/plugin.json`:** a OpenAI trata-o como compatibilidade; o `plugin.json` da raiz serve o Codex e o Antigravity ao mesmo tempo.
- **Dois PRs (manifestos, depois a secção das skills):** obrigaria a duas subidas de versão de cada plugin e o segundo PR esperaria pelo merge do primeiro.

## 3. Implementação

Nenhuma dependência nova: só a biblioteca padrão do Python, com as anotações de tipos de `scripts/release_plugins.py` (`from typing import Dict, List, Optional, Tuple`). Cabeçalho como `scripts/release_plugins.py:1-8`: `#!/usr/bin/env python3` e uma docstring com o que faz e o uso.

#### Fase 1 — `scripts/sync_manifests.py` (novo)

**Constantes:**

- `ROOT = Path(__file__).resolve().parent.parent`
- `AGENT_PLUGINS_SCHEMA = "https://agent-plugins.org/schemas/1.1.0/plugin.schema.json"`
- `REPOSITORY = "https://github.com/DiogoMMP/Syntraq"`
- `LICENSE = "MIT"`
- `CLAUDE_MARKETPLACE = ".claude-plugin/marketplace.json"`
- `CODEX_MARKETPLACE = ".agents/plugins/marketplace.json"`
- `CURSOR_MARKETPLACE = ".cursor-plugin/marketplace.json"`
- `CODEX_POLICY = {"installation": "AVAILABLE", "authentication": "ON_INSTALL"}`
- `CODEX_CATEGORIES = {"development": "Developer Tools", "productivity": "Productivity"}` e `CODEX_DEFAULT_CATEGORY = "Developer Tools"`
- `HERMES_INIT` — o texto exato do `.hermes-plugin/__init__.py` gerado, igual em todos os plugins, descrito na função `hermes_init` abaixo.

**Exceção:** `class SourceError(Exception)` — uma fonte que falta ou é inválida; a mensagem é `<caminho relativo>: <motivo>`.

**Funções:**

- `dump(data: dict) -> str` — `json.dumps(data, indent=2, ensure_ascii=False) + "\n"`.
- `read_json(root: Path, rel: str) -> dict` — lê `root / rel` em UTF-8 e devolve o objeto; ficheiro inexistente → `SourceError(f"{rel}: not found")`; JSON inválido → `SourceError(f"{rel}: invalid JSON: {erro}")`; não é um objeto → `SourceError(f"{rel}: not a JSON object")`.
- `load_sources(root: Path) -> Tuple[dict, List[Tuple[dict, dict]]]` — lê `CLAUDE_MARKETPLACE` e, para cada entrada de `plugins` (pela ordem do ficheiro), lê `<source>/.claude-plugin/plugin.json` (com `source` sem o `./` inicial). Devolve o catálogo e a lista `(entrada, manifesto)`. Uma entrada sem `name`, `source` (strings), ou um manifesto sem `name`, `version`, `description` (strings) → `SourceError(f"{caminho}: missing '{campo}'")`.
- `agent_plugin(manifest: dict) -> dict` — por esta ordem de chaves: `"$schema": AGENT_PLUGINS_SCHEMA`, `"name"`, `"version"`, `"description"` (do manifesto), `"author": {"name": manifest["author"]["name"]}` só quando o manifesto tem `author.name`, `"repository": REPOSITORY`, `"license": LICENSE`.
- `cursor_plugin(manifest: dict) -> dict` — por esta ordem: `"name"`, `"version"`, `"description"`, `"author"` (o objeto `author` do manifesto, só com as chaves `name` e `email` que existirem, quando existe), `"repository": REPOSITORY`, `"license": LICENSE`, `"skills": "./skills/"`.
- `hermes_yaml(manifest: dict) -> str` — quatro ou cinco linhas, por esta ordem, cada valor escrito com `json.dumps(valor, ensure_ascii=False)` (uma string JSON é YAML válido entre aspas duplas): `name: <name>`, `version: <version>`, `description: <description>`, `author: <author.name>` (só quando existe), e `"\n"` no fim de cada linha. Exemplo: `name: "dev-tools"`.
- `HERMES_INIT` (constante) — um módulo Python 3, só com a biblioteca padrão (`os`, `re`, `pathlib.Path`), com: uma docstring `"""Hermes Agent entry point for a Syntraq plugin: registers every skills/<name>/SKILL.md. Generated by scripts/sync_manifests.py — do not edit. Adapted from obra/superpowers (MIT)."""`; `_skills_dir() -> str`, que devolve o primeiro de `os.path.realpath(os.path.join(here, "..", "skills"))` e `os.path.realpath(os.path.join(here, "skills"))` (com `here = os.path.dirname(os.path.realpath(__file__))`) que seja uma pasta, e senão levanta `RuntimeError("skills/ folder not found next to the Hermes plugin")`; `_frontmatter_value(content: str, key: str) -> str`, que isola o frontmatter com `re.match(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n", content)` e, para cada linha, `name, sep, value = line.partition(":")`, devolvendo `value.strip().strip("\"'")` quando `sep` e `name.strip() == key`, e `""` quando não encontra; e `register(ctx)`, que para cada `name` em `sorted(os.listdir(skills_dir))` com `skills_dir/name/SKILL.md` ficheiro, lê-o em UTF-8 e chama `ctx.register_skill(name, Path(skill_md), description=_frontmatter_value(texto, "description"))`. Sem hooks.
- `codex_marketplace(marketplace: dict, plugins: List[Tuple[dict, dict]]) -> dict` — `{"name": marketplace["name"], "interface": {"displayName": "Syntraq"}, "plugins": [...]}`, uma entrada por plugin: `{"name": entrada["name"], "source": {"source": "local", "path": entrada["source"]}, "policy": dict(CODEX_POLICY), "category": CODEX_CATEGORIES.get(entrada.get("category"), CODEX_DEFAULT_CATEGORY)}`.
- `cursor_marketplace(marketplace: dict, plugins: List[Tuple[dict, dict]]) -> dict` — `{"name": marketplace["name"]}`, mais `"owner"` (copiado) quando existe, mais `"metadata": {"description": marketplace["metadata"]["description"]}` quando existe, mais `"plugins": [{"name": entrada["name"], "source": entrada["source"], "description": entrada["description"]}]` (sem `description` quando a entrada não a tem).
- `expected_files(root: Path) -> Dict[str, str]` — chama `load_sources` e devolve `{caminho relativo com "/": conteúdo}`: para cada plugin, `<dir>/plugin.json` → `dump(agent_plugin(m))` `<dir>/.cursor-plugin/plugin.json` → `dump(cursor_plugin(m))`, `<dir>/.hermes-plugin/plugin.yaml` → `hermes_yaml(m)` e `<dir>/.hermes-plugin/__init__.py` → `HERMES_INIT`, com `<dir>` = `source` sem `./`; e `CODEX_MARKETPLACE` → `dump(codex_marketplace(...))`, `CURSOR_MARKETPLACE` → `dump(cursor_marketplace(...))`. A ordem do dicionário é a dos plugins no catálogo, com os dois catálogos no fim.
- `stale_files(root: Path, files: Dict[str, str]) -> List[str]` — os caminhos de `files` cujo ficheiro não existe ou cujo conteúdo (lido em UTF-8, com `\r\n` trocado por `\n`) é diferente; pela ordem de `files`.
- `write_files(root: Path, files: Dict[str, str]) -> List[str]` — escreve (criando as pastas) só os de `stale_files`, com `open(…, "w", encoding="utf-8", newline="\n")`, e devolve-os.
- `main(argv: Optional[List[str]] = None) -> int` — `sys.stdout.reconfigure(encoding="utf-8")` dentro de `try/except AttributeError`, como em `scripts/lint_skills.py:409-412`. `argparse` com `--check` ("compare only; write nothing") e `--root` (pasta, por defeito `ROOT`; serve os testes). `SourceError` → `sync_manifests: <mensagem>` em stderr, sai com 2. Com `--check`: para cada ficheiro desatualizado `out of date: <caminho>`; se houver algum, a seguir `run python scripts/sync_manifests.py` e sai com 1; senão `OK: manifests in sync.` e sai com 0. Sem `--check`: para cada ficheiro escrito `wrote <caminho>`, e no fim `<n> file(s) written.` (ou `OK: manifests in sync.` quando nada mudou); sai com 0.
- `if __name__ == "__main__": sys.exit(main())`.

#### Fase 2 — `scripts/test_sync_manifests.py` (novo)

Padrão de `scripts/test_run_evals.py`: `unittest`, `sys.path.insert(0, str(Path(__file__).parent))` e `import sync_manifests`. Um ajudante `make_root(plugins)` escreve num `tempfile.TemporaryDirectory` (limpo com `addCleanup`) um `.claude-plugin/marketplace.json` com `name: "syntraq"`, `owner {name: "D", email: "d@x"}`, `metadata.description: "M"` e uma entrada por plugin (`name`, `source: "./plugins/<n>"`, `description`, `category`), e o `plugins/<n>/.claude-plugin/plugin.json` de cada um (`name`, `description`, `version`, `author {name: "D", email: "d@x"}`). A saída de `main` captura-se com `contextlib.redirect_stdout`/`redirect_stderr`.

Testes (nome — entrada — resultado esperado):

- `test_agent_plugin_fields` — plugin `p` 1.2.3 → `plugins/p/plugin.json` com exatamente as chaves `$schema`, `name`, `version`, `description`, `author`, `repository`, `license`, por esta ordem; `author == {"name": "D"}`; `$schema == AGENT_PLUGINS_SCHEMA`.
- `test_agent_plugin_without_author` — manifesto sem `author` → sem chave `author`.
- `test_cursor_plugin_fields` — `plugins/p/.cursor-plugin/plugin.json` com `name`, `version`, `description`, `author {name, email}`, `repository`, `license`, `skills == "./skills/"`, e sem `$schema`.
- `test_hermes_yaml` — `plugins/p/.hermes-plugin/plugin.yaml` é exatamente `name: "p"\nversion: "1.2.3"\ndescription: "<descrição>"\nauthor: "D"\n`; uma descrição com `: ` e aspas fica escrita como string JSON.
- `test_hermes_init_registers_skills` — escreve os ficheiros num plugin com duas skills (`b` e `a`, a `a` com `description: "Say: hi"`), carrega `plugins/p/.hermes-plugin/__init__.py` com `importlib.util.spec_from_file_location` e chama `register` com um objeto falso que guarda as chamadas → duas chamadas, `a` primeiro, o segundo argumento é um `Path` que aponta para `plugins/p/skills/a/SKILL.md`, e `description == "Say: hi"`.
- `test_hermes_init_without_skills` — o mesmo sem pasta `skills/` → `register` levanta `RuntimeError`.
- `test_codex_marketplace` — dois plugins com `category` `development` e `productivity` → `name == "syntraq"`, `interface == {"displayName": "Syntraq"}`, entradas com `source == {"source": "local", "path": "./plugins/p"}`, `policy == CODEX_POLICY` e `category` `Developer Tools` e `Productivity`, pela ordem do catálogo.
- `test_codex_category_default` — entrada sem `category`, e outra com `education` → `Developer Tools`.
- `test_cursor_marketplace` — `name`, `owner`, `metadata == {"description": "M"}`, entradas `{name, source: "./plugins/p", description}`.
- `test_write_then_check_in_sync` — `main(["--root", r])` sai com 0 e escreve 10 ficheiros para 2 plugins (4 por plugin, mais os 2 catálogos); a seguir `main(["--check", "--root", r])` sai com 0 e imprime `OK: manifests in sync.`.
- `test_check_reports_stale_and_writes_nothing` — depois de escrever, muda a `version` de um `.claude-plugin/plugin.json` → `--check` sai com 1, imprime `out of date: plugins/p/plugin.json` `out of date: plugins/p/.cursor-plugin/plugin.json` e `out of date: plugins/p/.hermes-plugin/plugin.yaml`, e o conteúdo do `plugins/p/plugin.json` continua o antigo.
- `test_check_missing_file` — sem correr a escrita → `--check` sai com 1 e lista os 10 caminhos.
- `test_crlf_is_in_sync` — depois de escrever, troca `\n` por `\r\n` num ficheiro gerado → `--check` sai com 0.
- `test_written_files_use_lf` — os ficheiros escritos não contêm `\r`.
- `test_write_only_changes_stale` — segunda escrita sem mudanças imprime `OK: manifests in sync.` e não muda o `st_mtime_ns` dos ficheiros.
- `test_source_errors` — sem `.claude-plugin/marketplace.json` → sai com 2 e `not found`; com um `plugin.json` sem `version` → sai com 2 e `missing 'version'`; com JSON inválido → sai com 2 e `invalid JSON`.
- `test_repo_is_in_sync` — `main(["--check"])` na raiz real do repositório sai com 0 (falha quando alguém muda um manifesto do Claude sem correr o script).

#### Fase 3 — Os ficheiros gerados

Correr `python scripts/sync_manifests.py` na raiz. Cria `plugins/<plugin>/plugin.json`, `plugins/<plugin>/.cursor-plugin/plugin.json`, `plugins/<plugin>/.hermes-plugin/plugin.yaml` e `plugins/<plugin>/.hermes-plugin/__init__.py` para os 6 plugins, `.agents/plugins/marketplace.json` e `.cursor-plugin/marketplace.json`, com as versões atuais (o bump de minor é depois, no commit `chore(release)`, que corre o script outra vez). Nenhum é editado à mão.

#### Fase 4 — Hook e CI

- `.githooks/pre-commit`: trocar a última linha, `exec "$py" "$root/scripts/lint_skills.py"`, por duas: `"$py" "$root/scripts/sync_manifests.py" --check || exit 1` e `exec "$py" "$root/scripts/lint_skills.py"`; e a primeira linha de comentário passa a `# Syntraq pre-commit: check the generated manifests and lint the skills. Enable once per clone:`.
- `.github/workflows/lint.yml`: depois do passo `Session reader tests`, dois passos no mesmo formato: `name: Manifest sync tests` com `run: python scripts/test_sync_manifests.py`, e `name: Manifests in sync` com `run: python scripts/sync_manifests.py --check`.

#### Fase 5 — Documentação

- `README.md` (raiz), *Instalação*: manter o bloco do Claude Code sob um subtítulo `### Claude Code` e, a seguir, `### Outros agentes`, com esta introdução: "Os manifestos dos outros agentes são gerados a partir dos do Claude Code (`python scripts/sync_manifests.py`), por isso têm sempre a mesma versão. As skills funcionam igual; onde não há uma ferramenta do Claude Code, a secção *Other harnesses* no fim de cada skill diz o que fazer.", e quatro blocos:
  - `**Codex**` — "Adiciona o catálogo (`.agents/plugins/marketplace.json`) e instala os plugins na app do Codex:" e um bloco `text` com `codex plugin marketplace add DiogoMMP/Syntraq`.
  - `**Cursor**` — "Clona o repositório e copia a pasta do plugin para os plugins locais do Cursor (lê o `.cursor-plugin/plugin.json`):" e um bloco `bash` com `git clone https://github.com/DiogoMMP/Syntraq.git` e `cp -r Syntraq/plugins/dev-tools ~/.cursor/plugins/local/`.
  - `**Antigravity**` — "Clona o repositório e instala cada plugin a partir da sua pasta (lê o `plugin.json` da raiz, no formato Agent Plugins):" e um bloco `bash` com `git clone https://github.com/DiogoMMP/Syntraq.git` e `agy plugin install ./Syntraq/plugins/dev-tools`.
  - `**Hermes**` — "Instala o plugin a partir da sua pasta no repositório (lê o plugin nativo em `.hermes-plugin/` ou o `plugin.json` Agent Plugins); se falhar, instala as skills uma a uma:" e um bloco `text` com `hermes plugins install DiogoMMP/Syntraq/plugins/dev-tools --enable` e `hermes skills install DiogoMMP/Syntraq/plugins/dev-tools/skills/implement-change`.
  - O parágrafo "Para experimentar um plugin a partir de um clone local, sem o instalar:" e o seu bloco ficam dentro de `### Claude Code`.
- `README.md` (raiz), *Estrutura do repositório*: na árvore, depois da linha de `.claude-plugin/marketplace.json`, `├── .agents/plugins/marketplace.json   # o catálogo para o Codex (gerado)` e `├── .cursor-plugin/marketplace.json   # o catálogo para o Cursor (gerado)`; a linha de `scripts/` passa a `# o lint, o gerador de manifestos e os outros scripts, com os testes`; dentro de `<plugin>/`, depois da linha de `.claude-plugin/plugin.json`, `├── plugin.json                      # manifesto Agent Plugins: Codex, Antigravity, Hermes (gerado)` `├── .cursor-plugin/plugin.json       # manifesto do Cursor (gerado)` e `├── .hermes-plugin/                  # plugin nativo do Hermes: plugin.yaml e __init__.py (gerados)`. Os comentários alinhados como as linhas vizinhas.
- Os 6 `plugins/<plugin>/README.md`, secção *Instalação*: a seguir ao bloco de código, a linha `Noutros agentes (Codex, Cursor, Antigravity, Hermes), vê a [Instalação no README da raiz](../../README.md#outros-agentes).`
- `AGENTS.md`:
  - *Commands*, depois da linha de `test_session_timeline.py`: `- \`python scripts/sync_manifests.py\` — regenerate the other harnesses' manifests from the Claude ones (\`--check\` only compares; the pre-commit hook and CI run it)` e `- \`python scripts/test_sync_manifests.py\` — its tests`.
  - *Architecture*, na árvore: depois de `.claude-plugin/marketplace.json     # the catalogue: …`, as linhas `.agents/plugins/marketplace.json    # generated: the Codex catalogue` e `.cursor-plugin/marketplace.json     # generated: the Cursor catalogue`; dentro de `plugins/<plugin>/`, depois de `.claude-plugin/plugin.json`, as linhas `plugin.json                       # generated: Agent Plugins manifest (Codex, Antigravity, Hermes)` `.cursor-plugin/plugin.json        # generated: Cursor manifest` e `.hermes-plugin/                   # generated: Hermes native plugin (plugin.yaml, __init__.py)`.
  - *Conventions*, nova linha depois de **Adding or renaming a skill**: `- **Other harnesses** — only the Claude manifests (\`.claude-plugin/marketplace.json\`, \`plugins/<plugin>/.claude-plugin/plugin.json\`) are edited by hand; after changing one (a version bump included), run \`python scripts/sync_manifests.py\` and commit the generated files with it.`
  - *CI*: na primeira frase, `runs the lint's tests and the lint` passa a `runs the tests of the lint and of the repo's scripts, checks the generated manifests and runs the lint`.
- `README.md` (raiz), *Créditos*: na linha dos créditos do superpowers, trocar `os testes de comportamento com e sem cada skill e o diagnóstico de sessões da [`diagnose-session`](plugins/dev-tools/README.md) adaptam` por `os testes de comportamento com e sem cada skill, o diagnóstico de sessões da [`diagnose-session`](plugins/dev-tools/README.md) e os manifestos para outros agentes, o plugin do Hermes e a tabela de ferramentas da secção *Other harnesses* adaptam`, mantendo o resto da linha.
- `docs/testing.md`, *Verificações*, depois de **Manifestos**: `- **Manifestos dos outros agentes** — \`python scripts/sync_manifests.py --check\` confirma que os manifestos gerados (Agent Plugins, Cursor, o plugin nativo do Hermes e os catálogos do Codex e do Cursor) batem certo com os do Claude; sem \`--check\`, reescreve-os. O hook e o CI correm-no. Os testes são \`python scripts/test_sync_manifests.py\`. Para o Antigravity, \`agy plugin validate ./plugins/<plugin> --strict\`, à mão.`
- `docs/releasing.md`, no passo 2 (a linha que começa por `2. Antes do PR, a versão de cada plugin alterado sobe num commit à parte`), acrescentar no fim da linha: ` Depois de subir a versão, \`python scripts/sync_manifests.py\` atualiza os manifestos dos outros agentes, que entram no mesmo commit.`

#### Fase 6 — `scripts/sync_manifests.py` (alterado)

**Constantes novas:**

- `NOTES_START = "<!-- other-harnesses:start -->"`
- `NOTES_END = "<!-- other-harnesses:end -->"`
- `NOTES_BODY` — exatamente este texto (cada item numa só linha, sem quebras a meio):

```
## Other harnesses

This skill is written for Claude Code. In another agent, keep every step, rule and gate above, and use your client's tool where this skill names a Claude Code one:

| This skill says | Codex | Antigravity | Hermes |
| :--- | :--- | :--- | :--- |
| Ask with `AskUserQuestion` | ask as a short numbered list of options, the recommended one first, and stop until the user answers | the same | the same |
| Start a subagent (`Agent`) | `spawn_agent` with `fork_turns: "none"`, then `wait_agent` | `invoke_subagent` with `TypeName: "self"` | `delegate_task(goal=…, context=…, role="leaf")` |
| A subagent's `model` | set `model` on `spawn_agent` when you can, else the current model | the current model | the current model |
| Continue a running agent (`SendMessage`) | `followup_task` | a new `invoke_subagent` given the same context | a new `delegate_task` given the same context |
| Run another skill (`Skill`, `/plugin:skill`) | read that skill's `SKILL.md` in its plugin's `skills/` folder | the same | `skill_view("<plugin>:<skill>")` |

In Cursor or any other agent, use its own question and subagent tools; with none, ask as a numbered list and do each subagent's task yourself, one after another, with the same brief and output format. Never skip a review or a check a subagent would have done. `allowed-tools` in the frontmatter is read only by Claude Code. Tool names adapted from obra/superpowers (MIT).
```

**Funções novas:**

- `notes_block() -> str` — `NOTES_START + "\n" + NOTES_BODY + "\n" + NOTES_END + "\n"`.
- `with_notes(text: str) -> str` — `text` com `\r\n` trocado por `\n`; se contém `NOTES_START` e, depois dele, `NOTES_END`, troca tudo desde o início de `NOTES_START` até ao fim da linha de `NOTES_END` (incluindo o `\n`) por `notes_block()`; senão, tira os espaços e linhas vazias do fim e devolve `texto + "\n\n" + notes_block()`. Um `NOTES_START` sem `NOTES_END` depois dele → `SourceError(f"{caminho}: '{NOTES_START}' without '{NOTES_END}'")` (por isso recebe também o caminho: `with_notes(text: str, rel: str) -> str`).
- `expected_files` passa a juntar, depois dos manifestos e antes dos catálogos, um item por `SKILL.md` de cada plugin do catálogo (`<dir>/skills/*/SKILL.md`, por ordem de caminho): `caminho` → `with_notes(conteúdo atual, caminho)`.

**Testes novos** em `scripts/test_sync_manifests.py` (o `make_root` passa a aceitar skills, `plugins/<n>/skills/<s>/SKILL.md` com um frontmatter e um corpo):

- `test_notes_appended` — `SKILL.md` sem marcadores e com duas linhas vazias no fim → depois da escrita acaba em `"\n\n" + notes_block()`, com o corpo original intacto antes.
- `test_notes_replaced_in_place` — `SKILL.md` com um bloco antigo entre os marcadores (texto `old`) e uma linha depois do fim → o bloco passa a `notes_block()` e a linha de depois continua lá.
- `test_notes_idempotent` — escrever duas vezes dá o mesmo conteúdo, e o `--check` sai com 0.
- `test_notes_stale_detected` — um `SKILL.md` sem o bloco → `--check` sai com 1 e imprime `out of date: plugins/p/skills/s/SKILL.md`.
- `test_notes_start_without_end` — `NOTES_START` sem `NOTES_END` → sai com 2 e `without`.
- `test_notes_keep_frontmatter` — o frontmatter (as linhas até ao segundo `---`) fica igual byte a byte.

#### Fase 7 — As skills

Correr `python scripts/sync_manifests.py`: os 39 `SKILL.md` ganham o bloco no fim. Nenhum é editado à mão. Depois, `python scripts/lint_skills.py` tem de continuar a dar `OK: no problems found.` (o bloco não tem quebras de linha a meio dos parágrafos nem links relativos).

#### Fase 8 — Documentação da secção e registo

- `AGENTS.md`, a linha *Other harnesses* das *Conventions* (fase 5) ganha no fim: ` The same script appends the shared "Other harnesses" section, between \`<!-- other-harnesses:start -->\` and \`<!-- other-harnesses:end -->\`, to every SKILL.md: change its text only in \`NOTES_BODY\`, never inside a skill.`
- `docs/testing.md`, a linha **Manifestos dos outros agentes** (fase 5) ganha no fim: ` O mesmo script mantém a secção *Other harnesses* no fim de cada \`SKILL.md\`.`
- `RESULT.md` nesta pasta, e a linha da F0005 no índice `docs/changes/features/README.md`, no formato das linhas da F0001–F0004 (estado `implementada`, data, branch `feature/multi-harness`, *Em aberto* com o resumo do RESULT §2).

## 4. Verificação

Linha de base em `main` (`d5be922`): `python scripts/test_lint_skills.py` (70 testes), `python scripts/test_release_plugins.py` (8), `python scripts/test_run_evals.py` (19), `python scripts/test_session_timeline.py` (26) e `python scripts/lint_skills.py` passam sem avisos; `claude plugin validate .` passa.

Passa quando:

- `python scripts/test_sync_manifests.py` passa (os 23 testes das fases 2 e 6);
- `python scripts/sync_manifests.py --check` dá `OK: manifests in sync.`;
- os testes da linha de base continuam a passar e `python scripts/lint_skills.py` dá `OK: no problems found.`;
- `claude plugin validate .` e `claude plugin validate ./plugins/<plugin>` passam para os 6 plugins;
- `agy plugin validate ./plugins/<plugin> --strict` dá `[ok]` para os 6 plugins;
- depois do commit `chore(release)` (fora do implementador, que também corre o script), `python scripts/lint_skills.py --base origin/main` passa.

**Como testar (o PR):**

1. `python scripts/test_sync_manifests.py` → 23 testes OK.
2. `python scripts/sync_manifests.py --check` → `OK: manifests in sync.`
3. Muda à mão a `version` em `plugins/project-docs/.claude-plugin/plugin.json` e corre outra vez `--check` → sai com 1 e lista `plugins/project-docs/plugin.json` e `plugins/project-docs/.cursor-plugin/plugin.json`; desfaz a mudança.
4. `agy plugin validate ./plugins/dev-tools --strict` → `[ok]` e o número de skills do plugin.
5. `claude plugin validate ./plugins/dev-tools` → passa.
6. Abre `.agents/plugins/marketplace.json` e `.cursor-plugin/marketplace.json` → os 6 plugins, com as versões e descrições dos manifestos do Claude.
7. Abre `plugins/git-workflow/skills/commit-push/SKILL.md` → acaba na secção *Other harnesses*, entre os marcadores.
8. Apaga uma linha do bloco num `SKILL.md` e corre `python scripts/sync_manifests.py --check` → sai com 1 e lista esse ficheiro; corre o script sem `--check` → o bloco volta.
9. `python scripts/run_evals.py --skill commit-push --runs 1` → os casos dão o mesmo que antes (1.00 com o plugin no caso de arranque e no `commit-push--message-gate`). Corrido pelo agente principal, não pelo implementador (custa dinheiro).

## 5. Riscos

- **Um esquema fechado recusa um campo gerado.** Só se geram campos listados nos esquemas lidos. Validação: `agy plugin validate --strict` nos 6 plugins (o Antigravity usa `additionalProperties: false`); para o Cursor, os testes fixam as chaves geradas, iguais às do esquema oficial.
- **O Cursor não lê o catálogo de um repositório de terceiros, ou o Hermes não aceita o pacote Agent Plugins.** O README dá a alternativa documentada a cada um (pasta local no Cursor, skills uma a uma no Hermes). Validação: não há Cursor nem Hermes nesta máquina; fica no RESULT §4 como não verificado.
- **`category` do Codex com um valor que a app não conhece.** `Developer Tools` é o que o superpowers usa no catálogo e `Productivity` o do exemplo oficial. Validação: não há Codex nesta máquina; fica no RESULT §4.
- **Manifestos gerados desatualizados depois de um bump.** O hook e o CI correm `--check`, e `test_repo_is_in_sync` falha no CI. Validação: passo 3 do *Como testar*.
- **Fins de linha no Windows** fazem o `--check` dar sempre desatualizado. O `--check` normaliza `\r\n`. Validação: `test_crlf_is_in_sync`.
- **Os nomes das ferramentas de cada agente mudam numa versão nova.** Vêm das referências do superpowers (julho a dezembro de 2026) e estão num só sítio, `NOTES_BODY`: corrige-se lá e o script atualiza as 39 skills. Validação: não há Codex nem Hermes nesta máquina; fica no RESULT §4.
- **O `__init__.py` do Hermes não regista as skills** (onde o Hermes procura o `plugin.yaml` numa instalação de subpasta não está documentado). O código segue o do superpowers, que funciona com o repositório inteiro, e o `plugin.json` Agent Plugins fica ao lado como segundo caminho; o README dá ainda a instalação skill a skill. Validação: `test_hermes_init_registers_skills` com um `ctx` falso; a instalação real fica no RESULT §4.
- **O bloco nas skills muda o comportamento no Claude Code** (por exemplo, a skill deixa de usar `AskUserQuestion`). O texto diz "In another agent" e manda manter cada passo e portão. Validação: passo 9 do *Como testar*.
- **O bloco estraga o frontmatter ou o corpo de uma skill.** Só se acrescenta no fim ou se troca entre marcadores. Validação: `test_notes_keep_frontmatter`, `test_notes_replaced_in_place` e o lint.
- **A Action `release` dispara com os manifestos gerados.** Só dispara com `plugins/*/.claude-plugin/plugin.json` e CHANGELOGs (`.github/workflows/release.yml:5-7`), por isso não muda.

## 6. Plano de entrega — PRs

| PR | Funcionalidade | Branch | Base | Fases | Inventário | Linhas revisíveis | Ficheiros | Depende de | Onda |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Os 6 plugins instalam-se no Codex, Cursor, Antigravity e Hermes, com manifestos gerados e verificados no hook e no CI, e todas as skills dizem que ferramenta usar em cada agente | `feature/multi-harness` | `main` | 1–8 | A–G | ~580 (script ~280, testes ~300) mais ~50 de documentação; 26 ficheiros e 39 blocos iguais gerados à parte | 82 (2 scripts, 26 gerados, 39 skills, hook, workflow, README da raiz, AGENTS, 6 READMEs de plugin, testing, releasing, 3 registos) | — | 1 |

Um só PR por decisão do utilizador, acima do teto de ~400 linhas (~580); os commits abaixo deixam rever o gerador, a secção e os ficheiros gerados em separado.

Ordem dos commits:

1. `feat(release): generate the other harnesses' manifests` — fase 1.
2. `test(release): test the manifest generator` — fase 2.
3. `feat: add the Agent Plugins, Cursor, Hermes and Codex manifests` — fase 3 (os ficheiros gerados).
4. `ci: check the generated manifests in the hook and CI` — fase 4.
5. `docs: install the plugins in other harnesses` — fase 5.
6. `feat(release): add the shared Other harnesses section to the generator` — fase 6 com os seus testes.
7. `docs: add the Other harnesses section to every skill` — fase 7.
8. `docs(release): record F0005` — a documentação da fase 8, esta spec, o RESULT e o índice.
9. Um `chore(release): bump <plugin> to X.Y.Z` por plugin (minor), com a secção do CHANGELOG e os manifestos gerados de novo — fora do implementador.

## 7. Fora de âmbito

- **MCP servers e hooks** (`mcp.json`, `hooks.json`): nenhum plugin do Syntraq tem.
- **Publicar nos catálogos oficiais** (Cursor Marketplace, catálogo da Google, Hermes Skills Hub): pede uma revisão de cada empresa e campos que o Syntraq não tem (logótipo, prompts sugeridos).
- **Evals noutros agentes:** o `claude plugin eval` só corre no Claude Code.
- **Reescrever as skills em termos neutros:** decidido não fazer; a secção comum cobre os outros agentes.
- **Hooks do Hermes** (o `pre_llm_call` que o superpowers usa para carregar uma skill no início de cada sessão): o Syntraq não tem uma skill de arranque.
- **Skills que dependem de serviços só do Claude** (as `-word` do `reports`, que correm dentro do Word com o add-in do Claude, e as que usam o Chrome do utilizador): continuam a precisar desse ambiente; a secção comum não as torna portáteis.
