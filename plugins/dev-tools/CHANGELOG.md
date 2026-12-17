# Histórico de versões — dev-tools

Mudanças de cada versão do plugin `dev-tools`, da mais recente para a mais antiga.

## 1.7.0 (2026-12-17)

O plugin passa a instalar-se também no Codex, no Cursor, no Antigravity e no Hermes, além do Claude Code.

### Instalação

- **Instala-se no Codex, no Cursor, no Antigravity e no Hermes.** O plugin traz agora os manifestos que cada um destes agentes lê, sempre com a mesma versão do Claude Code. Os passos para cada agente estão no README da raiz. (#40)

### Todas as skills

- **Funcionam fora do Claude Code.** No fim de cada skill há uma secção, *Other harnesses*, que diz que ferramenta usar em cada agente no lugar das do Claude Code: perguntas, subagentes, continuar um agente e chamar outra skill. No Claude Code nada muda. (#40)

## 1.6.0 (2026-12-17)

Skill nova, `diagnose-session`, para perceber porque é que uma skill não arrancou ou se desviou numa sessão do Claude Code.

### diagnose-session

- **Explica, com provas linha a linha, porque é que uma skill não arrancou, arrancou tarde ou saltou um passo.** Pergunta o que correu mal, encontra a sessão no disco e confirma-a contigo. Lê-a com um script que nunca estoura o contexto e compara cada pedido com as descrições das skills e cada passo com o `SKILL.md`. Mostra um relatório que fica guardado em `~/.syntraq/diagnose-session/`. Propõe o texto novo da skill e um caso de eval que reproduza o problema, mas não edita nada. (#39)

## 1.5.1 (2026-12-13)

O `implement-change` deixa claro que a spec vem antes do código mesmo quando lhe pedes para saltar o plano.

### implement-change

- **Escreve a spec primeiro, mesmo quando lhe dizes "escreve logo o código".** A regra já dizia que a pressa encurta o plano mas não o dispensa. Agora diz também que um pedido para saltar o plano não o dispensa, e que o código não aparece antes de a spec estar aprovada, nem como excerto no chat. (#38)

## 1.5.0 (2026-12-12)

O `implement-change` passa a rever cada PR que implementa, a exigir provas de que a verificação foi mesmo corrida e a deixar escolher o modelo de IA dos agentes que implementam. O `create-agents-md` oferece agora duas secções novas para o `AGENTS.md`.

### implement-change

- **Cada PR é revisto antes de ser dado como pronto.** A skill passa a rever o trabalho de cada agente com a `code-analyst`, contra a especificação, e devolve os problemas ao agente para os corrigir, em várias rondas. Antes, bastava a verificação falhar duas vezes para escalar. (#24)
- **O agente que implementa termina com um estado claro e nunca lança outros agentes.** Cada um acaba com `DONE`, `DONE_WITH_CONCERNS`, `NEEDS_CONTEXT` ou `BLOCKED`, para se saber logo se o trabalho ficou feito ou se há dúvidas. (#24)
- **Dar uma verificação como feita exige prova.** Afirmar que os testes passam só vale com uma corrida nova e com os números; num bugfix, o teste tem de falhar sem a correção. (#24)
- **A skill procura a causa de um bug antes de planear a correção.** Reproduz o erro, segue-o até à origem, compara com código que funciona e testa uma hipótese de cada vez; depois de três tentativas falhadas, questiona o desenho. (#24)
- **Quando há uma escolha a sério, a skill propõe duas ou três abordagens.** (#24)
- **Podes escolher o modelo dos agentes que implementam.** A skill usa o que pedires, depois a linha "Agent models (Claude Code)" do ficheiro de convenções do projeto e, por fim, o `sonnet`. O resumo e o relatório dizem qual foi usado, e uma especificação ambígua é corrigida em vez de ser relançada num modelo maior. (#24)
- **A revisão só olha para o que o agente alterou.** A skill regista, antes de delegar, o estado de cada ficheiro já alterado, para distinguir as edições do agente das que já lá estavam; as que já lá estavam são só reportadas. (#24)
- **Sem a `code-analyst` instalada, a revisão faz-se na mesma.** Um revisor novo, só de leitura, usa a especificação, e as rondas de correção usam o mesmo revisor da primeira. (#24)
- **A prova de que o teste falha sem a correção repete-se** quando uma ronda de revisão muda o teste ou a correção. (#24)

### create-agents-md

- **Podes acrescentar ao `AGENTS.md` uma secção "How to work with me".** A skill pergunta se a queres e, nos repositórios que usam estas skills, se queres fixar os modelos dos agentes. (#24)
- **A linha dos modelos dos agentes é oferecida em qualquer pasta de registos.** Antes só aparecia quando os registos de mudanças estavam em `docs/changes/`. (#24)

### write-tests

- **A skill segue as mesmas regras de prova.** Afirmar que os testes passam exige uma corrida nova, e um teste de bugfix tem de falhar sem a correção. (#24)

## 1.4.0 (2026-11-29)

O `implement-change` passa a dividir as mudanças grandes em vários PRs pequenos, cada um com uma funcionalidade que se pode testar, e a exigir que a especificação seja explícita. O `create-agents-md` passa a incluir no `AGENTS.md` uma regra para o agente fazer perguntas de forma interativa.

### implement-change

- **Uma mudança grande deixa de chegar como um único PR impossível de rever.** O plano de entrega é dividido em PRs de uma funcionalidade testável cada (cerca de 200 linhas a rever, com teto de 400), sem nunca deixar âmbito de fora por falta de espaço. (#22)
- **Os PRs independentes constroem-se ao mesmo tempo.** Cada um tem a sua própria cópia de trabalho, cortada da base atualizada; os PRs que dependem de outros esperam pelo merge. (#22)
- **Cada PR tem o seu `RESULT-PR<n>.md`.** Só o primeiro PR e o de fecho mexem no índice dos registos. (#22)
- **A especificação tem de dizer ficheiros, assinaturas, valores e testes antes de se implementar.** O agente que implementa pára em vez de inventar o que faltar. (#22)
- **Dá para continuar a vaga seguinte de uma especificação já aprovada.** (#22)
- **O índice de registos aponta sempre para a pasta certa.** A pasta do tipo de registo é a que contém a pasta da especificação, por isso a linha do índice nunca aponta para a própria especificação. (#22)
- **Os PRs já entregues são identificados pelos dados do PR.** A skill filtra os PRs integrados pela base planeada e usa os metadados do PR como fonte de verdade, porque o histórico de commits não prova que um PR foi entregue quando este é integrado com os commits fundidos num só. (#22)
- **A skill pergunta antes de criar as branches e cópias de trabalho de uma vaga posterior.** (#22)
- **Se o PR 1 ainda está aberto, a skill indica o caminho absoluto da especificação.** (#22)

### create-agents-md

- **O `AGENTS.md` gerado diz ao agente para fazer as perguntas de forma interativa.** Os agentes faziam perguntas em texto corrido; o modelo traz agora uma secção "Asking the user" (toda a pergunta vai pela ferramenta de perguntas do cliente) e a skill mantém-na sempre. (#22)

## 1.3.1 (2026-11-14)

O `implement-change` respeita as pastas onde o projeto já guarda os registos de mudanças, em vez de abrir uma `docs/changes/` paralela.

- **A skill usa as pastas de registos que o projeto já tem.** Se o repositório guarda os registos em `docs/features/`, `docs/bugfixes/` e semelhantes, o `implement-change` usa-as e segue os padrões de branches e de referências a issues do projeto. (#17)
- **O agente a quem a skill delega recebe a pasta certa.** Antes, só recebia o texto da Fase 3 em diante, por isso a regra "os registos existentes têm prioridade" não chegava a ele, e podia escrever o `RESULT.md` e a linha do índice numa árvore `docs/changes/` paralela. (#17)

## 1.3.0 (2026-11-11)

O `implement-change` passa a perguntar se aceitas a especificação antes de escrever código, e entrega a implementação a um agente novo que recebe só a especificação aprovada.

### implement-change

- **A skill pergunta se aceitas a especificação antes de qualquer código.** Depois de aceite, a implementação, a verificação e o `RESULT.md` passam para um agente novo que recebe apenas a especificação aprovada, e assim um plano que não se aguenta sozinho é apanhado logo. A skill confere depois o resultado no disco antes de reportar. (#7)
- **A verificação do que o agente fez ficou mais fiável.** A skill deixa de copiar o seu próprio parágrafo de delegação para o pedido ao agente, o `RESULT.md` e o índice deixam de contar como fora do âmbito, e o README e a árvore de ficheiros são comparados com o estado de antes de delegar. (#7)

## 1.2.3 (2026-11-11)

As skills do dev-tools passam a aparecer completas no claude.ai.

- **As descrições das skills deixam de ser cortadas no claude.ai.** O claude.ai corta as descrições com mais de 1024 caracteres e retira os sinais `<` e `>`, por isso as skills carregadas perdiam os exemplos de pedidos que as ativam. As descrições da `clean-architecture`, do `create-agents-md`, do `create-readme`, do `implement-change` e do `write-tests` ficaram mais curtas, com as frases de ativação mantidas. (#6)

## 1.2.2 (2026-10-17)

Chega a skill `create-agents-md`, para escrever o `AGENTS.md` de um repositório em conjunto contigo. O `create-readme` pergunta se queres um banner, e todo o markdown que as skills escrevem passa a ter um parágrafo por linha, sem quebras a meio.

### create-agents-md

- **Escreve ou atualiza o `AGENTS.md` do repositório, a trabalhar contigo.** O `AGENTS.md` é o ficheiro de instruções que todos os agentes de código leem. A skill parte do que o `/init` gera e do que consegue provar no repositório (scripts, CI, histórico do git, padrões do código) e entrevista-te secção a secção sobre o que o código não diz, incluindo o fluxo de git, com uma recomendação entre GitFlow, GitHub flow ou commits diretos que a `commit-push` e a `create-pr` passam a seguir. (#2)
- **Só ficam as linhas sem as quais um agente se enganaria.** Admite `AGENTS.md` dentro de subprojetos. (#2)
- **O Claude Code passa a ler o ficheiro.** A skill acrescenta um `@AGENTS.md` ao `CLAUDE.md`, nunca mexe num bloco de knowledge base e mostra o ficheiro completo, ou a diferença, antes de escrever. (#2)
- **Não fica nenhum `CLAUDE.md` por aprovar.** A skill lê o que o `/init` gera e apaga-o logo, antes da entrevista, por isso uma execução rejeitada ou interrompida não deixa nada para trás. (#2)
- **O `AGENTS.md` regista o formato de commits que o repositório usa de facto.** Os Conventional Commits são só uma recomendação que podes recusar. (#2)

### create-readme

- **A skill pergunta se o README deve abrir com um banner.** Podes dar a tua própria imagem, pedir um SVG desenhado pela skill (com versões clara e escura, mostradas para aprovares antes de usar) ou não ter banner. O banner fica por cima do título e adapta-se ao tema claro ou escuro. (#2)

### implement-change

- **Passa a creditar [@michelgomessilva](https://github.com/michelgomessilva).** A skill ganhou uma secção de créditos. (#2)

### Manutenção

- **O markdown das skills deixa de ter quebras a meio dos parágrafos.** Cada parágrafo, ponto de lista ou linha de tabela fica numa só linha, e o guia de estilo do `create-readme` deixa de pedir quebras às ~110 colunas. O `create-readme`, o `create-agents-md` e o `implement-change` passam a dizer esta regra. (#2)
- **Cada plugin tem o seu próprio README.** O README da raiz fica com o essencial, e as descrições completas das skills do dev-tools passam para o README do plugin. (#2)

## 1.0.0 (2026-09-29)

Primeira versão publicada do `dev-tools`, que nasce da divisão do plugin único em três (`git-workflow`, `dev-tools` e `knowledge-base`).

- **Atenção:** as skills passam a levar o nome do plugin à frente. Por exemplo, `/git-workflow:commit-push` em vez de `/ai-skills:<skill>`. O marketplace apontava para a raiz do repositório, o que o Claude Desktop não conseguia adicionar.
- **`clean-architecture`:** cria um projeto novo com a estrutura de Clean Architecture (Domain, Application, Infrastructure, Api e, se for preciso, CrossCutting), ou audita e reorganiza um projeto existente, em qualquer stack. Pergunta primeiro as decisões estruturais e só mexe nos ficheiros depois de aprovares o plano.
- **`create-readme`:** escreve ou reescreve o `README.md` de um projeto a partir do modelo da casa, adaptado ao tipo de projeto. Investiga o repositório primeiro, só documenta o que os ficheiros provam e mostra o rascunho completo antes de escrever.
- **`implement-change`:** implementa uma feature, um bugfix ou um hotfix de ponta a ponta e deixa o registo escrito. Aceita o pedido em qualquer formato, investiga, escreve o plano antes de tocar em código, espera a tua aprovação, implementa, corre a verificação do próprio projeto e fecha com um `RESULT.md` que diz o que realmente aconteceu.
- **`write-tests`:** escreve testes unitários e de integração em qualquer linguagem. Pergunta primeiro o que testar e a que nível, deteta o que o projeto já usa, escreve o mínimo de testes que prova o comportamento e corre-os para provar que passam.
