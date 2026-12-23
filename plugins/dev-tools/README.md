# `dev-tools` — Desenvolvimento

[![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Fdev-tools%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](../../CHANGELOG.md)

Parte do [Syntraq](../../README.md) — *Power up your agents*. 

Do pedido à entrega: implementar mudanças com um registo escrito, estruturar projetos em Clean Architecture, escrever os testes que importam e documentar o projeto para pessoas (`README.md`) e para agentes (`AGENTS.md`). Funcionam em qualquer stack e nunca fazem commit — isso fica para o [`git-workflow`](../git-workflow/README.md).

## Instalação

```
/plugin marketplace add DiogoMMP/syntraq
/plugin install dev-tools@syntraq
```

Noutros agentes (Codex, Cursor, Antigravity, Hermes), vê a [Instalação no README da raiz](../../README.md#outros-agentes).

## Skills

| Skill | O que faz |
| :--- | :--- |
| [`implement-change`](skills/implement-change/SKILL.md) | Escreve a spec, pergunta se a aceitas e entrega-a a um agente sem contexto que implementa e escreve o `RESULT.md` |
| [`create-readme`](skills/create-readme/SKILL.md) | Escreve ou reescreve o README.md raiz no formato da casa |
| [`create-agents-md`](skills/create-agents-md/SKILL.md) | Escreve ou atualiza o `AGENTS.md` do repositório, em conjunto contigo |
| [`clean-architecture`](skills/clean-architecture/SKILL.md) | Cria (ou reorganiza) um projeto em Clean Architecture |
| [`write-tests`](skills/write-tests/SKILL.md) | Escreve o teste antes do código em bugs e mudanças pequenas, e testes unitários e/ou de integração para código que já existe |
| [`diagnose-session`](skills/diagnose-session/SKILL.md) | Lê uma sessão do Claude Code e explica, com provas linha a linha, porque é que uma skill não arrancou ou saltou um passo, e propõe a correção |

## Em detalhe

<details>
<summary><b><code>implement-change</code></b> — Implementa uma feature, bugfix ou hotfix ponta a ponta, com registo escrito</summary>

Aceita o pedido em qualquer formato (texto livre, issue, página de wiki, spec, screenshots), determina o tipo de mudança (feature/bugfix/hotfix), investiga o projeto (num bug, procura a causa raiz antes de planear a correção: reproduz, segue o valor errado até à origem, compara com o que funciona, testa uma hipótese de cada vez e, ao fim de três tentativas falhadas, questiona o desenho), propõe 2–3 abordagens quando há mais do que uma forma razoável de o fazer, escreve a spec em `docs/changes/<tipo>/<PREFIXO><NNNN>-<slug>/README.md` antes de tocar em código — separado de `docs/wiki/`/`docs/notes/` para não poluir uma knowledge base que viva no mesmo `docs/` (se o repositório já guarda esses registos noutro sítio, como `docs/features/`, usa esse), com o número seguinte ao mais alto de todas as branches, locais e remotas, e das outras worktrees, para dois registos não ficarem com o mesmo — explícita ao ponto de não deixar nada para o agente inventar (ficheiros, assinaturas, valores, mensagens, testes, casos de falha), com critérios de aceitação numerados e, quando se aplica, quem pode fazer o quê e com que dados. Por defeito é um só PR: só propõe dividir quando há funcionalidades independentes, nunca pelo número de linhas, e és tu que decides — mostra-te o resumo da spec na conversa, num formato fixo, e pergunta-te se a aceitas. Só depois de aceite, entrega **apenas a spec** a agentes novos, sem o contexto da conversa, um por PR — a spec é escrita pela sessão principal (Opus) e os agentes implementam em Sonnet por defeito, salvo se pedires outro modelo ou o `AGENTS.md` do projeto fixar um: os PRs independentes avançam ao mesmo tempo em worktrees próprias, criadas a partir da branch base e apagadas depois do push, e os dependentes esperam pelo merge. Cada agente escreve primeiro os testes da spec e vê-os falhar, implementa até passarem, corre a verificação própria do projeto — só afirma que passa com o comando e as contagens que viu, e num bugfix prova que o teste novo falha sem a correção — e fecha com um `RESULT.md` honesto sobre o que realmente aconteceu, desvios incluídos, e com um estado (feito, feito com dúvidas, falta contexto, bloqueado). No fim, a skill confere o que o agente fez no disco e revê cada PR com o `code-analyst` contra a spec; os problemas voltam ao mesmo agente até três rondas, depois a um agente novo em Opus, no máximo cinco. Não commita nem abre PR — isso fica para `commit-push` e `create-pr`. Créditos: [@michelgomessilva](https://github.com/michelgomessilva); os estados do agente, a review com ciclo de correção, a prova antes de afirmar e a procura da causa raiz são adaptados do [obra/superpowers](https://github.com/obra/superpowers) (MIT). Também arranca a partir de uma funcionalidade ou de um sprint de um documento de produto escrito pela [`shape-idea`](../project-docs/README.md).

→ [`SKILL.md`](skills/implement-change/SKILL.md)

</details>

<details>
<summary><b><code>create-readme</code></b> — Escreve ou reescreve o README.md raiz no formato da casa</summary>

Investiga o repositório (stack, arquitetura, módulos, portas, testes, CI) e preenche um template fixo — badges, índice, stack técnica, diagrama de arquitetura, layout anotado, getting started, testes, contribuição — só com factos que consegue provar em ficheiros reais. Pergunta se queres um banner no topo: usa a tua imagem ou, só se pedires, desenha um em SVG (versão clara e escura) e mostra-to antes de o usar. Nunca inventa comandos, versões ou URLs, remove secções sem evidência em vez de as inventar, e nunca escreve nada que pareça um segredo. Mostra o rascunho completo e espera aprovação antes de escrever o ficheiro.

→ [`SKILL.md`](skills/create-readme/SKILL.md)

</details>

<details>
<summary><b><code>create-agents-md</code></b> — Escreve ou atualiza o <code>AGENTS.md</code> do repositório, em conjunto contigo</summary>

Cria o ficheiro de instruções que todos os agentes leem (Claude Code, Codex, Cursor, Copilot…) a partir de um primeiro rascunho do `/init` e do que consegue provar no repositório — scripts, CI (o que corre e o que não corre, branch guards, título de PR, versões automáticas), histórico de branches e commits, padrões do código — e vai perguntando, secção a secção, o que o código não diz: armadilhas, o que nunca fazer, língua e o fluxo git (commits na `main` ou não, `develop`, branches `feature`/`fix`/`hotfix`), com uma recomendação. Pergunta também se queres a secção opcional *How to work with me* (o agente não concorda por defeito, dá opções quando há escolha real, verifica em vez de assumir) e, quando o projeto usa `implement-change`/`code-analyst`, se queres fixar os modelos dos agentes. Se deixares, lê também o que escreveste nas sessões passadas do projeto e propõe como regras as correções que repetiste em dias diferentes, com as citações, para escolheres. Só fica o que faria um agente errar se faltasse. Garante que o Claude Code o lê (`@AGENTS.md` num `CLAUDE.md`), não mexe no bloco da knowledge base, mostra o ficheiro completo (ou o diff, ao atualizar) e espera aprovação antes de escrever. Pode registar onde ficam os documentos do projeto (Notion, Confluence ou Markdown), que a `shape-idea` e a `write-doc` leem.

→ [`SKILL.md`](skills/create-agents-md/SKILL.md)

</details>

<details>
<summary><b><code>clean-architecture</code></b> — Cria (ou reorganiza) um projeto em Clean Architecture</summary>

Estrutura um projeto novo em camadas Domain/Application/Infrastructure/Api (+ CrossCutting opcional), ou audita um já existente e propõe um plano de reorganização — adaptando projetos/pastas/ferramentas ao stack real (.NET, Node, Python, Java, Go, ...) em vez de copiar um template. Pergunta primeiro as decisões estruturais (CQRS ou não, um serviço ou vários, base de dados e migrations, Docker, jobs, auth, alcance dos testes) e só cria/move depois de aprovação. Nunca mexe em `docs/` (isso é o `implement-change`/`knowledge-base`) nem commita.

→ [`SKILL.md`](skills/clean-architecture/SKILL.md)

</details>

<details>
<summary><b><code>write-tests</code></b> — Teste antes do código em mudanças pequenas, e testes para código que já existe</summary>

Num pedido simples de código ("corrige este bug", "quero uma função que…"), escreve primeiro o teste com o resultado que queres, vê-o falhar e só depois escreve o código, sem spec nem perguntas a mais; se a mudança for maior do que parecia, propõe a `implement-change`. Para testar código que já existe, pergunta primeiro o alvo (um ficheiro/função/feature à tua escolha, ou uma varredura de cobertura ao projeto) e o nível (unit, integração a nível de serviço/API, ou ambos — sem E2E/browser). Deteta a framework de testes e convenções já usadas (ou pergunta qual montar), resolve como subir dependências reais para testes de integração (Testcontainers, docker-compose existente, host de testes em processo), escreve os menos testes possível que provem o comportamento — em vez de um por cada permutação trivial, já que cada teste é um custo recorrente no CI/CD — corre-os para provar que passam, estraga o código de propósito no comportamento principal para confirmar que o teste falha, cobre em cada ligação testada o caso normal e pelo menos um de falha, e sinaliza — sem gerar sozinho — outras lacunas de cobertura que note pelo caminho. Nunca escreve registos em `docs/` nem commita. Os agentes da `implement-change` escrevem os testes pelas mesmas regras.

→ [`SKILL.md`](skills/write-tests/SKILL.md)

</details>

<details>
<summary><b><code>diagnose-session</code></b> — Explica porque é que uma skill não arrancou ou se desviou numa sessão</summary>

Pergunta primeiro o que falta para ter um problema concreto (que sessão, que skill, o que esperavas e o que aconteceu), encontra o ficheiro da sessão e confirma-o citando o primeiro pedido e a hora. Lê-o só através de um script que nunca devolve um registo inteiro (cada campo é cortado), por isso uma linha de 1 MB não estoura o contexto, e tira uma linha do tempo com os pedidos, as skills que arrancaram, as compactações e os subagentes, cada um com o número da linha. Analisa três dimensões: o arranque (arrancou, arrancou tarde, não arrancou ou arrancou outra), o cumprimento dos passos de cada skill (com subagentes em paralelo quando há mais de três arranques) e os conflitos com o pedido. O relatório cita `caminho:linha` em cada constatação, é mostrado no chat e guardado em `~/.syntraq/diagnose-session/<id>/report.md`, fora de qualquer repositório. Para cada falha da skill propõe o texto novo e um caso de eval que a reproduza, mas não edita nenhuma skill nem nenhum ficheiro de sessão: a correção segue pela `implement-change` ou à mão.

→ [`SKILL.md`](skills/diagnose-session/SKILL.md)

</details>

## Créditos

- **implement-change** — créditos a [@michelgomessilva](https://github.com/michelgomessilva); a ordem de testes antes do código, os critérios de aceitação e a segurança na spec, os casos de falha obrigatórios e a regra de não adivinhar APIs externas são adaptados do [mgsx-workflow-ai](https://github.com/michelgomessilva/mgsx-workflow-ai) (licença MIT).
- **write-tests** — parte das regras (estado inicial conhecido, caso de falha por ligação, testes independentes e relatório por teste) é adaptada do [mgsx-workflow-ai](https://github.com/michelgomessilva/mgsx-workflow-ai) (licença MIT).
- **diagnose-session** — adapta as regras de leitura de sessões e a linha do tempo das skills do `diagnosing-superpowers` do [superpowers](https://github.com/obra/superpowers) (licença MIT).

## Versões

As mudanças de cada versão estão no [CHANGELOG do Syntraq](../../CHANGELOG.md), em `### dev-tools X.Y.Z`.
