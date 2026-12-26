# `project-docs` — Produto e documentação

[![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Fproject-docs%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](../../CHANGELOG.md)

Parte do [Syntraq](../../README.md) — *Power up your agents*.

Da ideia à documentação: desenvolver uma ideia até um documento de produto, escrever um documento técnico ou funcional, gerar a árvore de documentação de um repositório, atualizar só o que uma alteração tocou, registar as decisões de arquitetura e perceber e defender um projeto. A regra de ouro: **só entra como facto o que foi dito por ti, medido ou citado de fontes reais**. Contagens são contadas, "não existe X" regista a pesquisa que o provou, e o que não se sabe fica marcado como suposição ou `TODO`. Funcionam em qualquer stack, adaptam-se à documentação que o projeto já tem, as que escrevem documentos mostram o texto antes de o publicar, e nenhuma faz commit — isso fica para o [`git-workflow`](../git-workflow/README.md).

Para o README do projeto e para o `AGENTS.md` há o [`dev-tools`](../dev-tools/README.md); para conhecimento pessoal (notas, wiki, decisões de uma knowledge base) há o [`knowledge-base`](../knowledge-base/README.md).

## Instalação

```
/plugin marketplace add DiogoMMP/syntraq
/plugin install project-docs@syntraq
```

Noutros agentes (Codex, Cursor, Antigravity, Hermes), vê a [Instalação no README da raiz](../../README.md#outros-agentes).

## Skills

| Skill | O que faz |
| :--- | :--- |
| [`shape-idea`](skills/shape-idea/SKILL.md) | Desenvolve contigo uma ideia de produto, põe-na em causa e escreve um documento de produto vivo, com as funcionalidades organizadas em sprints |
| [`write-doc`](skills/write-doc/SKILL.md) | Escreve ou atualiza um documento técnico ou funcional, em Markdown, Notion ou Confluence |
| [`explain-project`](skills/explain-project/SKILL.md) | Explica um projeto, ou uma peça dele, por palavras simples, prepara as perguntas da defesa e faz de júri |
| [`docs-tree`](skills/docs-tree/SKILL.md) | Gera a árvore de documentação técnica a partir do código: arquitetura, spec técnica, desenvolvimento, operações |
| [`update-docs`](skills/update-docs/SKILL.md) | Põe a documentação em dia com uma alteração, tocando só nas secções que o diff afeta |
| [`create-adr`](skills/create-adr/SKILL.md) | Regista uma decisão de arquitetura (ADR) na pasta de ADRs do repositório |

## Em detalhe

<details>
<summary><b><code>shape-idea</code></b> — Da ideia ao documento de produto</summary>

Faz uma pergunta de cada vez até perceber o problema, para quem é e o que seria um bom resultado. Antes de escrever, põe a ideia em causa: procura o que já existe, aponta a suposição mais arriscada e a forma mais barata de a testar, e diz se vale a pena construir, testar primeiro ou largar. O documento separa o que disseste, o que foi comprovado e o que é suposição, e organiza as funcionalidades em sprints, cada um com um objetivo e algo para mostrar no fim. Cada funcionalidade e cada sprint têm um ID para pedires à `implement-change` ("implementa a FT1 do documento de produto", ou "implementa o S1…"). Volta a chamá-la para o atualizar. Não escreve código.

→ [`SKILL.md`](skills/shape-idea/SKILL.md)

</details>

<details>
<summary><b><code>write-doc</code></b> — Escreve um documento técnico ou funcional</summary>

Um assunto, um tipo de leitor, um documento. O técnico explica a quem programa como funciona, porquê e o que o parte; o funcional explica a quem usa ou dá suporte o que faz e com que regras, sem nomes do código. Lê o código e as fontes que lhe deres e, quando o código e a intenção não batem certo, mostra-te os dois em vez de escolher. Antes de to mostrar, um agente sem contexto tenta responder às perguntas do leitor só com o texto. Também atualiza um documento que já existe, mudando só o que deixou de ser verdade.

→ [`SKILL.md`](skills/write-doc/SKILL.md)

</details>

<details>
<summary><b><code>explain-project</code></b> — Explica um projeto e prepara a defesa</summary>

Explica no chat, sem jargão e por partes: primeiro a ideia e um exemplo do princípio ao fim, depois a peça que escolheres, até ao código com `ficheiro:linha`. Só afirma o que leu: quando a razão de uma escolha não está escrita, diz que não está e marca o argumento como sugestão. Para uma defesa, dá as perguntas prováveis com a resposta a dizer e os pontos fracos, e faz de júri, uma pergunta de cada vez. Se pedires, faz uma página privada para estudar. Não muda nenhum ficheiro do projeto. Para a matéria de uma cadeira usa a `teach` do plugin `study`.

→ [`SKILL.md`](skills/explain-project/SKILL.md)

</details>

<details>
<summary><b><code>docs-tree</code></b> — Gera a árvore de documentação técnica a partir do código</summary>

Levanta primeiro um registo de factos verificados (módulos, entry points, entidades contadas, migrations, jobs, dependências externas, testes, pipelines) e só depois escreve — arquitetura (diagramas, ADRs, fluxo de dados), spec técnica (API ou superfície pública, modelo de dados, segurança), desenvolvimento e operações — adaptando a estrutura ao que o projeto realmente tem e respeitando um `docs/` que já exista (nunca lhe substitui o índice). O índice traz a data do snapshot, um mecanismo nunca é documentado como design se o registo de defeitos mostra que era um bug, e uma lacuna vira um `TODO` com quem a pode fechar. Verifica números, caminhos e lint antes de reportar e começa o relatório pelos `TODO`.

→ [`SKILL.md`](skills/docs-tree/SKILL.md)

</details>

<details>
<summary><b><code>update-docs</code></b> — Põe a documentação em dia com uma alteração</summary>

A partir de um módulo que indicas ou do diff da branch contra a base, descobre a estrutura de documentação do projeto, mapeia o que mudou para o que isso invalida (API, modelo de dados, fluxo de dados, segurança, operações, onboarding) e edita só esses parágrafos, linhas ou fragmentos de diagrama — lê antes de editar, nunca regenera um ficheiro inteiro, volta a medir qualquer contagem que toque e verifica se a documentação descrevia um bug como se fosse design. Regista o que mudou no changelog da documentação, quando há um, e se nada precisava de mudar diz isso mesmo.

→ [`SKILL.md`](skills/update-docs/SKILL.md)

</details>

<details>
<summary><b><code>create-adr</code></b> — Regista uma decisão de arquitetura (ADR) no repositório</summary>

Descobre onde o projeto guarda os ADRs (ou propõe `docs/adr/`), numera a partir dos existentes em todas as branches, locais e remotas, e noutras worktrees, segue o template do próprio projeto (ou cria um) e acrescenta uma linha ao índice sem mexer nas que já lá estão. Redige a partir da conversa e mostra-te para confirmares, em vez de te interrogar campo a campo; cada afirmação vem de algo que disseste ou de algo verificável no repositório, uma justificação em falta vira `TODO` e as consequências têm de incluir o custo, não só o benefício. Para uma nota de decisão numa knowledge base usa a `adr-new` do plugin `knowledge-base`.

→ [`SKILL.md`](skills/create-adr/SKILL.md)

</details>

## Onde ficam os documentos

A `shape-idea` e a `write-doc` escrevem em Markdown, Notion ou Confluence. O destino vem do teu pedido ou de uma linha nas *Conventions* do `AGENTS.md`:

- `Docs destination: Notion — <link da página>` — para todos os documentos;
- `Docs destination (product): Confluence — <espaço ou página>` — só para um tipo (`product`, `technical` ou `functional`).

Sem essa linha, a skill pergunta e propõe acrescentá-la. Para Notion e Confluence é preciso ter o conector ligado no agente. A página é a única versão: no repositório fica só o link.

## Versões

As mudanças de cada versão estão no [CHANGELOG do Syntraq](../../CHANGELOG.md), em `### project-docs X.Y.Z`.
