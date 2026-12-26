<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img alt="Syntraq — Power up your agents" src="assets/banner-light.svg" width="100%">
</picture>

# Syntraq

![Claude Code](https://img.shields.io/badge/-Claude%20Code-D97757?logo=anthropic&logoColor=white) ![Codex](https://img.shields.io/badge/-Codex-10A37F) ![Cursor](https://img.shields.io/badge/-Cursor-000000?logo=cursor&logoColor=white) ![Antigravity](https://img.shields.io/badge/-Antigravity-4285F4?logo=google&logoColor=white) ![Hermes](https://img.shields.io/badge/-Hermes-6B46C1) [![Syntraq](https://img.shields.io/github/v/release/DiogoMMP/Syntraq?filter=v*&label=Syntraq)](CHANGELOG.md) ![Plugins](https://img.shields.io/badge/plugins-7-7C5CFF) ![Skills](https://img.shields.io/badge/skills-47-22D3EE) ![Commits](https://img.shields.io/badge/commits-Conventional-FE5196?logo=conventionalcommits&logoColor=white) ![License](https://img.shields.io/badge/license-MIT-blue)

Plugins para agentes de programação (Claude Code, Codex, Cursor, Antigravity e Hermes): skills que levam o agente do pedido à entrega — commits e pull requests com aprovação em cada passo, mudanças implementadas com registo escrito, ideias desenvolvidas até um documento de produto, documentação técnica e funcional escrita a partir de fontes reais e mantida em dia, perceber um projeto e preparar a sua defesa, knowledge bases mantidas por LLM, estudo para exames a partir dessa knowledge base e relatórios académicos começados a partir do teu template e depois escritos e revistos só com sugestões, e tarefas do dia a dia, como arrumar os ficheiros de uma pasta (nomes, numeração e repetidos) com forma de desfazer, comparar produtos em várias lojas, ou avaliar o feedback que deram a um trabalho e aplicar só o que aprovares.

Cada plugin instala-se à parte e tem o seu próprio README com a descrição completa de cada skill. As skills foram escritas para o [Claude Code](https://code.claude.com), que é onde são testadas; nos outros agentes seguem os mesmos passos, e a secção *Other harnesses* no fim de cada skill diz que ferramenta usar no lugar das do Claude Code. Algumas dependem de um ambiente próprio: a `diagnose-session` lê sessões do Claude Code e as `-word` do `academic-writing` correm dentro do Word, com o Claude.

---

## Índice

- [Instalação](#instalação)
- [Plugins](#plugins)
- [Estrutura do repositório](#estrutura-do-repositório)
- [Contribuir](#contribuir)
- [Créditos](#créditos)
- [Licença](#licença)

---

## Instalação

### Claude Code

Adiciona o marketplace uma vez e instala só os plugins que queres:

```text
/plugin marketplace add DiogoMMP/syntraq
/plugin install git-workflow@syntraq
/plugin install dev-tools@syntraq
/plugin install project-docs@syntraq
/plugin install knowledge-base@syntraq
/plugin install study@syntraq
/plugin install academic-writing@syntraq
/plugin install everyday@syntraq
```

Para experimentar um plugin a partir de um clone local, sem o instalar:

```bash
claude --plugin-dir ./plugins/dev-tools
```

### Outros agentes

Os manifestos dos outros agentes são gerados a partir dos do Claude Code (`python scripts/sync_manifests.py`), por isso têm sempre a mesma versão. As skills funcionam igual; onde não há uma ferramenta do Claude Code, a secção *Other harnesses* no fim de cada skill diz o que fazer.

**Codex** — Adiciona o catálogo (`.agents/plugins/marketplace.json`) e instala os plugins na app do Codex:

```text
codex plugin marketplace add DiogoMMP/Syntraq
```

**Cursor** — Clona o repositório e copia a pasta do plugin para os plugins locais do Cursor (lê o `.cursor-plugin/plugin.json`):

```bash
git clone https://github.com/DiogoMMP/Syntraq.git
cp -r Syntraq/plugins/dev-tools ~/.cursor/plugins/local/
```

**Antigravity** — Clona o repositório e instala cada plugin a partir da sua pasta (lê o `plugin.json` da raiz, no formato Agent Plugins):

```bash
git clone https://github.com/DiogoMMP/Syntraq.git
agy plugin install ./Syntraq/plugins/dev-tools
```

**Hermes** — Instala o plugin a partir da sua pasta no repositório (lê o plugin nativo em `.hermes-plugin/` ou o `plugin.json` Agent Plugins); se falhar, instala as skills uma a uma:

```text
hermes plugins install DiogoMMP/Syntraq/plugins/dev-tools --enable
hermes skills install DiogoMMP/Syntraq/plugins/dev-tools/skills/implement-change
```

---

## Plugins

### [`git-workflow`](plugins/git-workflow/README.md) — Git & GitHub [![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Fgit-workflow%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](CHANGELOG.md)

| Skill | O que faz |
| :--- | :--- |
| `commit-push` | Cria commits no formato do repositório (Conventional Commits por defeito) e faz push, seguindo GitFlow |
| `create-pr` | Abre um pull request preenchendo o template do repositório (ou um template por defeito, se não houver); fecha as issues na `main`, marca-as com `Testing: #N` na `develop` |
| `code-analyst` | Analisa o diff de uma branch com vários agentes especializados em paralelo (só leitura); é chamada pelo `create-pr` |
| `address-review` | Trata a review que um PR recebeu, de um bot ou de um colega: analisa todos os comentários, corrige o que é válido e responde a cada um |
| `plan-issues` | Planeia o trabalho num documento e, depois de o aprovares, cria as issues no GitHub ou as tasks no Jira, com responsáveis e bloqueios |
| `review-pr` | Revê um PR e publica uma review no GitHub com a conta da pasta: aprova ou pede alterações quando és reviewer |
| `release-notes` | Escreve as notas de uma versão (CHANGELOG ou release) em linguagem que quem não é técnico percebe, a partir dos commits; é chamada pela `commit-push` quando sobe uma versão |
| `sync-branch` | Atualiza a branch por omissão do repositório depois de um merge e trá-la para a tua, com os conflitos e os números dos registos resolvidos |

### [`dev-tools`](plugins/dev-tools/README.md) — Desenvolvimento [![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Fdev-tools%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](CHANGELOG.md)

| Skill | O que faz |
| :--- | :--- |
| `implement-change` | Escreve a spec, pergunta se a aceitas e entrega-a a um agente sem contexto que implementa e escreve o `RESULT.md` |
| `create-readme` | Escreve ou reescreve o README.md raiz no formato da casa |
| `create-agents-md` | Escreve ou atualiza o `AGENTS.md` do repositório, em conjunto contigo |
| `clean-architecture` | Cria (ou reorganiza) um projeto em Clean Architecture |
| `write-tests` | Escreve o teste antes do código em bugs e mudanças pequenas, e testes unitários e/ou de integração para código que já existe |
| `diagnose-session` | Lê uma sessão do Claude Code e explica, com provas linha a linha, porque é que uma skill não arrancou ou saltou um passo, e propõe a correção |

### [`project-docs`](plugins/project-docs/README.md) — Produto e documentação [![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Fproject-docs%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](CHANGELOG.md)

| Skill | O que faz |
| :--- | :--- |
| `shape-idea` | Desenvolve contigo uma ideia de produto, põe-na em causa e escreve um documento de produto vivo, com as funcionalidades organizadas em sprints |
| `write-doc` | Escreve ou atualiza um documento técnico ou funcional, em Markdown, Notion ou Confluence |
| `explain-project` | Explica um projeto, ou uma peça dele, por palavras simples, prepara as perguntas da defesa e faz de júri |
| `docs-tree` | Gera a árvore de documentação técnica a partir do código: arquitetura, spec técnica, desenvolvimento, operações |
| `update-docs` | Põe a documentação em dia com uma alteração, tocando só nas secções que o diff afeta |
| `create-adr` | Regista uma decisão de arquitetura (ADR) na pasta de ADRs do repositório |

### [`knowledge-base`](plugins/knowledge-base/README.md) — Knowledge base pessoal [![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Fknowledge-base%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](CHANGELOG.md)

| Skill | O que faz |
| :--- | :--- |
| `knowledge-base` | Cria a estrutura de pastas de uma knowledge base pessoal |
| `compile-wiki` | Compila/atualiza a `wiki/` a partir de notas e do git |
| `capture-note` | Grava rapidamente uma nota solta em `notes/` |
| `adr-new` | Cria uma nota ADR de decisão arquitetural |
| `resume` | Briefing para retomar um projeto pessoal parado |
| `wiki-lint` | Health check da `wiki/` (links partidos, órfãos, etc.) |
| `dashboard` | `dashboard.html` na raiz da KB, com menus: visão geral, uma página por UC, fontes, wiki, outputs e atividade |

### [`study`](plugins/study/README.md) — Estudo [![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Fstudy%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](CHANGELOG.md)

| Skill | O que faz |
| :--- | :--- |
| `exam-map` | Mapeia o que sai nos exames de uma cadeira |
| `teach` | Faz de professor no chat e explica uma parte da matéria |
| `study-summary` | Escreve um resumo completo para imprimir, em Word e PDF |
| `exam-sheet` | Faz a folha de consulta para o exame: duas colunas, letra pequena |
| `coverage-check` | Verifica se um resumo ou folha chega para os exames e acrescenta o que falta |
| `mock-exam` | Cria simulados de exame com enunciado e correção separados |
| `solve-exam` | Resolve exames e fichas só com a matéria da cadeira |
| `correct-attempt` | Corrige as tuas tentativas e regista os pontos fracos |
| `quiz` | Tutor no chat que te faz perguntas, focado nos pontos fracos |
| `flashcards` | Cria flashcards para o Anki |
| `study-plan` | Faz o plano de estudo, dia a dia, até aos exames |

### [`academic-writing`](plugins/academic-writing/README.md) — Relatórios, teses e artigos científicos [![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Facademic-writing%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](CHANGELOG.md)

| Skill | O que faz |
| :--- | :--- |
| `new-manuscript` | Começa um relatório ou artigo a partir do teu template, com a capa, os logos certos e o esqueleto dos capítulos (a única que escreve diretamente, e só no documento novo) |
| `improve-manuscript` | Escreve ou desenvolve secções em Word ou LaTeX, só como sugestão |
| `review-manuscript` | Revê um relatório ou artigo em Word ou LaTeX no disco só com sugestões e comentários, sem escrever no texto |
| `improve-manuscript-word` | Escreve secções dentro do Word, sobre o documento aberto |
| `review-manuscript-word` | A mesma revisão dentro do Word, sobre o documento aberto |
| `literature-search` | Pesquisa bibliográfica: artigos recentes e publicados (sem preprints), DOIs confirmados, lista de leitura com `.bib` e `.ris` |

### [`everyday`](plugins/everyday/README.md) — Dia a dia [![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Feveryday%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](CHANGELOG.md)

| Skill | O que faz |
| :--- | :--- |
| `organize-files` | Arruma os ficheiros de uma pasta: nomes, numeração (`Natal (01)`), pastas e repetidos; mostra tudo antes, permite desfazer e nunca apaga |
| `compare-products` | Compara produtos e serviços: escolhe modelos com fontes, vê os preços nas páginas das lojas e publica uma página que se atualiza; nunca compra |
| `apply-feedback` | Avalia o feedback que deram a um trabalho, ponto por ponto, aplica só o que aprovares e regista o que foi decidido |

---

## Estrutura do repositório

```
syntraq/
├── .claude-plugin/marketplace.json   # o catálogo: nome do marketplace e a lista de plugins
├── .agents/plugins/marketplace.json  # o catálogo para o Codex (gerado)
├── .cursor-plugin/marketplace.json   # o catálogo para o Cursor (gerado)
├── .github/                          # templates de pull request e de issues
├── .githooks/                        # o hook de pre-commit, que confirma os manifestos e corre o lint
├── AGENTS.md                         # regras para os agentes que trabalham neste repositório
├── CHANGELOG.md                      # as versões do Syntraq e, no fim, o histórico antigo de cada plugin
├── assets/                           # banner do README (versões clara e escura)
├── docs/                             # testes, versões e registos de mudanças grandes (docs/changes/)
├── LICENSE                           # licença MIT
├── scripts/                          # o lint, o gerador de manifestos e os outros scripts, com os testes
└── plugins/
    └── <plugin>/
        ├── .claude-plugin/plugin.json   # nome, descrição e versão do plugin
        ├── plugin.json                  # manifesto Agent Plugins: Codex, Antigravity, Hermes (gerado)
        ├── .cursor-plugin/plugin.json   # manifesto do Cursor (gerado)
        ├── .hermes-plugin/              # plugin nativo do Hermes: plugin.yaml e __init__.py (gerados)
        ├── README.md                    # as skills do plugin em detalhe
        ├── skills/<skill>/SKILL.md      # cada skill, com templates/ ou reference/ quando precisa
        ├── references/                  # regras e formatos partilhados pelas skills (knowledge-base, study, academic-writing, everyday)
        ├── scripts/                     # scripts partilhados pelas skills (knowledge-base, study, academic-writing, everyday)
        └── assets/                      # imagens usadas no README do plugin (knowledge-base)
```

---

## Contribuir

- **Branches** — nada vai diretamente para a `main`: cada trabalho vive numa `feature/<slug>` (ou `fix/<slug>`) e entra por pull request (`create-pr`).
- **Commits** — Conventional Commits em inglês, com o tipo e o plugin no scope: `feat(study): add mock-exam…`, `fix(knowledge-base): …`.
- **Versões** — o Syntraq tem a sua, em `metadata.version` no `.claude-plugin/marketplace.json`, e cada plugin a sua, no `plugins/<plugin>/.claude-plugin/plugin.json`. Num PR que muda plugins, um só commit `chore(release): release Syntraq X.Y.Z` sobe os plugins alterados e o Syntraq e escreve a secção nova do `CHANGELOG.md` (`commit-push` trata disso). O merge cria a tag `vX.Y.Z` e a release.
- **Outros agentes** — só se editam os manifestos do Claude Code (`.claude-plugin/`); depois de mudar um, incluindo uma subida de versão, `python scripts/sync_manifests.py` volta a gerar os dos outros agentes e a secção *Other harnesses* das skills, e os ficheiros gerados entram no mesmo commit.
- **Validação** — antes de um commit, `claude plugin validate ./plugins/<plugin>` e `claude plugin validate .` para o marketplace, mais `python scripts/sync_manifests.py --check` e `python scripts/lint_skills.py` (que o hook corre sozinho depois de `git config core.hooksPath .githooks`). Para o Antigravity, `agy plugin validate ./plugins/<plugin> --strict`.

---

## Créditos

| | Pessoa | Contributo |
| :---: | :--- | :--- |
| <a href="https://github.com/karpathy"><img src="https://github.com/karpathy.png?size=128" width="64" alt="Andrej Karpathy"></a> | **Andrej Karpathy**<br>[@karpathy](https://github.com/karpathy) | O método do [`knowledge-base`](plugins/knowledge-base/README.md): fontes em `raw/`, compiladas numa wiki por um LLM ([nota "LLM Knowledge Bases"](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)). |
| <a href="https://github.com/obra"><img src="https://github.com/obra.png?size=128" width="64" alt="Jesse Vincent"></a> | **Jesse Vincent**<br>[@obra](https://github.com/obra) | O [superpowers](https://github.com/obra/superpowers) (licença MIT), de onde adaptámos a revisão de PRs, os testes e o diagnóstico das skills, a forma de desenvolver uma ideia, as notas de versão e o suporte a outros agentes. |
| <a href="https://github.com/michelgomessilva"><img src="https://github.com/michelgomessilva.png?size=128" width="64" alt="Michel Silva"></a> | **Michel Silva**<br>[@michelgomessilva](https://github.com/michelgomessilva) | As skills [`implement-change`](plugins/dev-tools/README.md) e [`shape-idea`](plugins/project-docs/README.md) (o documento de produto) e, do [mgsx-workflow-ai](https://github.com/michelgomessilva/mgsx-workflow-ai) (licença MIT), os testes antes do código, os critérios de aceitação, a segurança e os casos de falha na spec, a regra de não adivinhar APIs externas, a verificação do isolamento de dados na review e parte das regras da `write-tests`. |
| <a href="https://github.com/obsidianmd"><img src="https://github.com/obsidianmd.png?size=128" width="64" alt="Obsidian"></a> | **Obsidian**<br>[@obsidianmd](https://github.com/obsidianmd) | O [obsidian-skills](https://github.com/obsidianmd/obsidian-skills) (licença MIT), de onde adaptámos as regras de links e callouts e a ideia da verificação de links do [`knowledge-base`](plugins/knowledge-base/README.md). |
| <a href="https://github.com/trailhq"><img src="https://github.com/trailhq.png?size=128" width="64" alt="Trail"></a> | **Trail**<br>[@trailhq](https://github.com/trailhq) | O [Trail-Code](https://github.com/trailhq/Trail-Code) (licença MIT), de onde adaptámos as regras tiradas de correções repetidas ([`create-agents-md`](plugins/dev-tools/README.md)), a verificação de decisões anteriores ([`code-analyst`](plugins/git-workflow/README.md)) e os ficheiros das notas de decisão ([`knowledge-base`](plugins/knowledge-base/README.md)). |
| | **Springer**<br>[LNCS](https://www.springer.com/gp/computer-science/lncs) | A classe e o estilo de bibliografia LNCS em LaTeX ([CTAN](https://ctan.org/pkg/llncs), licenças CC BY 4.0 e LPPL), incluídos sem alterações na [`new-manuscript`](plugins/academic-writing/README.md) |

---

## Licença

MIT — ver [`LICENSE`](LICENSE).
