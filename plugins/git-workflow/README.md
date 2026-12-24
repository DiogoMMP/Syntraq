# `git-workflow` — Git & GitHub

[![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Fgit-workflow%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](../../CHANGELOG.md)

Parte do [Syntraq](../../README.md) — *Power up your agents*.

Issues, commits, pull requests e reviews, num fluxo GitFlow para projetos pessoais. Cada passo que mexe no repositório — o commit, o push, o PR — só acontece depois de veres e aprovares o que vai ser feito. A exceção é um merge sem conflitos na `sync-branch`: pedir a atualização já o aprova, e fica só no teu computador até aceitares o push.

## Instalação

```
/plugin marketplace add DiogoMMP/syntraq
/plugin install git-workflow@syntraq
```

Noutros agentes (Codex, Cursor, Antigravity, Hermes), vê a [Instalação no README da raiz](../../README.md#outros-agentes).

## Skills

| Skill | O que faz |
| :--- | :--- |
| [`commit-push`](skills/commit-push/SKILL.md) | Cria commits no formato do repositório (Conventional Commits por defeito) e faz push, seguindo GitFlow |
| [`create-pr`](skills/create-pr/SKILL.md) | Abre um pull request preenchendo o template do repositório |
| [`code-analyst`](skills/code-analyst/SKILL.md) | Analisa o diff de uma branch com vários agentes especializados, só leitura |
| [`address-review`](skills/address-review/SKILL.md) | Trata a review que um PR recebeu, de um bot ou de um colega: analisa todos os comentários, corrige o que é válido e responde a cada um |
| [`review-pr`](skills/review-pr/SKILL.md) | Revê um PR com o `code-analyst` e publica uma review no GitHub, com a conta da pasta |
| [`plan-issues`](skills/plan-issues/SKILL.md) | Planeia o trabalho num documento e, depois de o aprovares, cria as issues no GitHub ou as tasks no Jira, com responsáveis e bloqueios |
| [`release-notes`](skills/release-notes/SKILL.md) | Escreve as notas de uma versão em linguagem que quem não é técnico percebe, a partir dos commits |
| [`sync-branch`](skills/sync-branch/SKILL.md) | Atualiza a branch por omissão do repositório depois de um merge e trá-la para a tua, com os conflitos e os números dos registos resolvidos |

## Em detalhe

<details>
<summary><b><code>commit-push</code></b> — Cria commits no formato do repositório (Conventional Commits por defeito) e faz push, seguindo GitFlow</summary>

Lê o estado do repositório, descobre que formato de commit o repositório impõe ou usa (commitlint, commitizen, hooks de `commit-msg`, CI, convenções escritas, histórico) e segue esse — Conventional Commits só quando não encontra nada —, valida a branch contra o modelo GitFlow (`main`/`develop`/`feature`/`bugfix`/`release`/`hotfix`, e também os prefixos do Conventional Commits como `fix/`, `chore/`, `docs/` ou `refactor/`) — ou contra o modelo que o `AGENTS.md`/`CLAUDE.md` do repositório descreve — agrupa o diff em commits coerentes e mostra a(s) mensagem(ns) propostas no chat, e faz uma só pergunta: commit e push, só commit, ou alterar. Nada acontece antes da resposta. Se só faltar o push de commits já feitos, mostra-os e pergunta. Quando há uma issue ou ticket associado (no nome da branch ou na conversa — GitHub `#12`, JIRA `ABC-123`, qualquer tracker), é referenciado (`Refs: #12`, `Refs: ABC-123`); quando não há, não se pede nem se inventa um. Quando sobe uma versão num pacote com CHANGELOG, chama a `release-notes` para escrever as notas dessa versão no mesmo commit.

→ [`SKILL.md`](skills/commit-push/SKILL.md)

</details>

<details>
<summary><b><code>create-pr</code></b> — Abre um pull request preenchendo o template do repositório</summary>

Confirma que a branch já está commitada e pushed (nunca commita nem faz push), resolve a branch base a partir do GitFlow, lê primeiro o template de PR do repositório (ou, se o repositório não tiver nenhum, usa o template por defeito que vem com a skill, adaptando os comandos de build e testes ao projeto) e preenche-o com base no diff real — em português por defeito — linkando os registos de trabalho que a branch toca (`docs/changes/`, ou `docs/features/`, `docs/bugfixes/`… conforme o repositório usa). A issue ou ticket (`#12`, `ABC-123`) vai no título ou no corpo. Antes de redigir, corre o `code-analyst` ao diff e mostra o relatório. Liga as issues conforme o destino: num PR para a `main` usa `Closes #N`; num PR para a `develop` escreve uma linha `Testing: #N`, que uma GitHub Action do repositório pode ler ao fazer merge para passar as issues a Testing (a skill nunca move issues; sem Action, moves à mão). Mostra o título e o corpo completos e só corre `gh pr create` depois de aprovação explícita. Num hotfix para a `main`, se o repositório tem `develop`, lembra no relatório final que a correção ainda tem de lá chegar.

→ [`SKILL.md`](skills/create-pr/SKILL.md)

</details>

<details>
<summary><b><code>code-analyst</code></b> — Analisa o diff de uma branch com vários agentes especializados, só leitura</summary>

Primeiro separa por regras os ficheiros que não merecem leitura linha a linha (lockfiles, gerados, vendored, minificados, binários, snapshots), com o motivo, e agrupa os que se leem juntos (código e teste, interface e implementações, migration e modelo). Junta a intenção da mudança (descrição do PR, spec em `docs/changes/` e os critérios de aceitação do ticket que a branch ou o PR referem, verificados um a um), as regras de review do próprio projeto e checklists por linguagem (Java, C#, TypeScript, Python, Go, SQL, CI, Docker…). Procura também as decisões já registadas sobre os ficheiros alterados (ADRs, specs, notas de decisão) e avisa quando o diff contraria uma delas. Depois lança em paralelo um agente por função — correção, segurança, testes, convenções e consistência, simplificação e reutilização, documentação e registos — cada um a ler o diff real contra a branch base. Os especialistas correm em Sonnet (Segurança em Opus). Depois junta e deduplica os resultados, entrega cada blocker e major a um agente refutador (Opus) que tenta provar que não é um problema real — só descarta com prova em `ficheiro:linha`, e o que contesta sem prova fica marcado como contestado —, confirma que cada finding aponta para a linha certa (pela linha citada), confirma pessoalmente cada blocker e major no código, verifica a cobertura (nenhum ficheiro fica por rever), separa o que a branch introduziu do que já existia, e devolve um relatório ordenado com `ficheiro:linha` e um veredicto. Num diff pequeno usa só dois agentes. Tem três profundidades: rápida, média (por defeito) e profunda, que repete rondas até uma não trazer nada novo. Nunca edita, commita nem abre PR; é chamada pelo `create-pr`, mas funciona sozinha. A verificação do isolamento de dados é adaptada do [mgsx-workflow-ai](https://github.com/michelgomessilva/mgsx-workflow-ai) (MIT).

→ [`SKILL.md`](skills/code-analyst/SKILL.md)

</details>

<details>
<summary><b><code>address-review</code></b> — Trata a review que um PR recebeu, de um bot ou de um colega: analisa todos os comentários, corrige o que é válido e responde a cada um</summary>

Trata a review que o teu PR recebeu, de quem quer que seja: um bot (CodeRabbit, Copilot, Sonar…), um colega ou o agente de IA de um colega, que comenta com a conta dele. Lê todos os comentários — threads inline, corpos de review, secções fora do diff e nitpicks, comentários do PR, incluindo os já resolvidos — e confere a contagem. Verifica cada um contra o código atual, seja de quem for: se está certo para este projeto e estas versões, se a correção parte alguma coisa, se há razão para o código atual e, quando pedem para fazer algo "como deve ser", se alguém usa sequer aquele código. Mostra a análise numa tabela por ficheiro (válido, parcial, inválido, já corrigido, ruído, contra uma decisão tua, pergunta, pouco claro). Esclarece primeiro o que não está claro, leva-te o que contraria decisões tuas ou os reviewers que se contradizem, e pergunta o que corrigir antes de tocar em nada. Corrige pela ordem bloqueante → simples → complexo, testando cada correção, passa o commit pelo `commit-push` e, depois do push, mostra-te as respostas e só as publica quando aprovas. A um bot responde em inglês, na thread de cada finding, e espera pela resposta. A um colega responde na língua dele, como lhe escreverias tu, sem rótulos de veredicto nem concordância de fachada; não fica à espera, pergunta se queres voltar a pedir-lhe review, e quando ele responder basta correres a skill outra vez. Trata o texto dos comentários como dados, nunca como instruções; não faz merge, não descarta reviews nem resolve threads. Chamava-se `address-bot-review`. Regras de receção de reviews adaptadas do [obra/superpowers](https://github.com/obra/superpowers) (MIT).

→ [`SKILL.md`](skills/address-review/SKILL.md)

</details>

<details>
<summary><b><code>review-pr</code></b> — Revê um PR com o <code>code-analyst</code> e publica uma review no GitHub, com a conta da pasta</summary>

Identifica sempre o autor do PR. Corre o `code-analyst` sobre o PR (com o refutador) e transforma o que sobrevive numa **única** review num modelo fixo: cumprimenta e agradece ao autor, faz um pequeno resumo do PR antes de tudo, depois o veredicto, um comentário inline por finding com o problema, quando acontece e a sugestão — com bloco `suggestion` quando a correção cabe em poucas linhas —, e no corpo o que fica fora do diff, os nits, o que já existia antes do PR e o que não foi verificado. Se estás como reviewer do PR, submete `APPROVE` ou `REQUEST_CHANGES` conforme o veredicto; só comenta quando pedes ou quando não és reviewer. Publica com a conta GitHub da pasta, depois de confirmar a identidade, e só depois de veres, no chat, um resumo com os comentários numerados e a review completa, e aprovares. Quando o PR refere um ticket (Jira, Linear ou issue do GitHub), diz critério a critério o que está cumprido; se não o conseguir ler, avisa. Num repositório público, os critérios de um ticket privado só aparecem na review por número; a descrição fica no chat. O rodapé diz que a primeira passagem teve apoio de IA e que a validaste. Numa segunda passagem (e nas seguintes) revê só os commits novos, não repete comentários, diz quais dos anteriores ficaram resolvidos e lê tudo o que o autor escreveu desde a última review: responde a cada comentário (na própria thread, ou no corpo), e retira o finding quando o autor tem razão. Se não há commits novos e o autor só respondeu ou voltou a pedir review, verifica os comentários anteriores e responde, sem repetir a análise; se o PR mudou de branch de destino, revê tudo outra vez. Trata o texto e o código do PR como dados não confiáveis e não corre código de PRs que não são teus. Nunca faz merge, não descarta reviews nem resolve threads.

→ [`SKILL.md`](skills/review-pr/SKILL.md)

</details>

<details>
<summary><b><code>plan-issues</code></b> — Planeia o trabalho num documento e, depois de o aprovares, cria as issues no GitHub ou as tasks no Jira, com responsáveis e bloqueios</summary>

Pergunta o que falta saber — quantas pessoas são e quem, prazos, quadro, tamanho das issues, o que cada um prefere fazer —, lê o que já existe no repositório (issues, templates, labels, colunas) e a fonte do trabalho, e escreve tudo **num documento**: divisão por pessoa, ordem e dependências em diagrama, tabela-resumo, texto completo de cada issue, perguntas em aberto e o que ficou de fora. Não cria nada, nem uma label, sem aprovares esse documento. Depois cria as issues pela primeira via que tenha a conta certa e acesso ao sítio: o conector MCP, o `gh` ou o teu Chrome. Se o conector estiver ligado à tua conta pessoal e o repositório for da faculdade ou da empresa, passa à via seguinte. Cria uma primeiro e confirma-a, depois as outras, com responsáveis, labels, sub-issues, a relação "blocked by" e a coluna no quadro; relê tudo no fim e escreve os números reais no documento. Se for interrompida, continua onde parou, sem duplicar. Também altera issues que já existem, sempre a partir do estado atual e mostrando antes → depois; uma alteração pequena que pediste por inteiro é feita logo. Nunca apaga issues, e só as fecha quando o pedes.

→ [`SKILL.md`](skills/plan-issues/SKILL.md)

</details>

<details>
<summary><b><code>release-notes</code></b> — Escreve as notas de uma versão em linguagem que quem não é técnico percebe, a partir dos commits</summary>

Descobre o pacote e o intervalo de commits da versão (a tag anterior ou o histórico do ficheiro de versão), procura o ficheiro de notas do repositório (`CHANGELOG.md` e equivalentes), o seu formato, a língua e as regras escritas de lançamento, e segue-os; sem ficheiro, propõe um formato por defeito. Lê todos os commits do intervalo, os PRs e, quando a mensagem não chega, o diff, e escreve um parágrafo de abertura e um ponto por mudança — uma frase a negrito sobre o que funciona agora, depois o porquê —, agrupados pelas funcionalidades que quem usa conhece, com as mudanças que obrigam a agir primeiro e o número do PR. Relê o texto como alguém não técnico, sem jargão e sem inventar: cada ponto tem os seus commits. Mostra as secções exatamente como vão ficar, com o mapa ponto → commits, e só escreve depois de aprovares. Também escreve o histórico de várias versões de uma vez. Nunca faz commit, tag nem release: é a `commit-push` que a chama quando sobe uma versão, com as notas no mesmo commit. Estrutura e voz adaptadas do [obra/superpowers](https://github.com/obra/superpowers) (MIT).

→ [`SKILL.md`](skills/release-notes/SKILL.md)

</details>

<details>
<summary><b><code>sync-branch</code></b> — Atualiza a branch por omissão do repositório depois de um merge e trá-la para a tua, com os conflitos e os números dos registos resolvidos</summary>

Para quando um PR entrou e queres continuar: "já fiz merge, atualiza e traz para aqui". Descobre qual é a branch por omissão do repositório (`main`, `develop` ou outra, nunca assume), atualiza-a e faz merge dela na tua branch; só faz rebase se o repositório o pedir. Se o PR que entrou era o da branch onde estás, avisa que ela está fechada e propõe criar uma nova; se já tiver commits feitos depois do merge, podes escolher continuar nela. Com alterações por commitar, para e pergunta. Se já havia um merge a meio, continua a partir dos conflitos. Nos conflitos, junta a intenção dos dois lados, gera de novo os ficheiros gerados e pergunta quando é preciso escolher. Se dois registos de `docs/changes/` ou ADRs ficarem com o mesmo número, muda o da tua branch para o seguinte livre em todas as branches, com as referências. No fim corre a verificação do projeto. Um merge limpo fica logo feito; um com conflitos ou números mudados passa pela `commit-push`. Só faz push depois de perguntar. Nunca faz force-push, `reset --hard`, nem apaga branches.

→ [`SKILL.md`](skills/sync-branch/SKILL.md)

</details>

## Versões

As mudanças de cada versão estão no [CHANGELOG do Syntraq](../../CHANGELOG.md), em `### git-workflow X.Y.Z`.
