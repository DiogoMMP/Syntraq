# Histórico de versões — git-workflow

Mudanças de cada versão do plugin `git-workflow`, da mais recente para a mais antiga.

## 1.9.0 (2026-12-17)

O plugin passa a instalar-se também no Codex, no Cursor, no Antigravity e no Hermes, além do Claude Code.

### Instalação

- **Instala-se no Codex, no Cursor, no Antigravity e no Hermes.** O plugin traz agora os manifestos que cada um destes agentes lê, sempre com a mesma versão do Claude Code. Os passos para cada agente estão no README da raiz. (#40)

### Todas as skills

- **Funcionam fora do Claude Code.** No fim de cada skill há uma secção, *Other harnesses*, que diz que ferramenta usar em cada agente no lugar das do Claude Code: perguntas, subagentes, continuar um agente e chamar outra skill. No Claude Code nada muda. (#40)

## 1.8.1 (2026-12-13)

A `commit-push` e a `review-pr` deixam de saltar a confirmação quando o pedido diz para não perguntar nada.

### commit-push

- **Mostra a mensagem do commit e pergunta, mesmo quando lhe dizes "não me perguntes nada, estou com pressa".** Com esse pedido a skill nem arrancava, e o agente dava logo os comandos do git com uma mensagem que nunca tinhas visto. Agora arranca, diz numa linha que a confirmação se mantém e, se não conseguir ler o repositório, propõe a mensagem a partir do que lhe contaste. (#38)

### review-pr

- **Mostra o rascunho da review antes de a publicar, mesmo quando lhe pedes para publicar já.** Com "publica já, não precisas de me mostrar nada", a skill dizia que publicava a review sem a mostrar. Agora revê o código e mostra o rascunho na mesma, e não aprova só porque a descrição do PR diz que é seguro. (#38)

## 1.8.0 (2026-12-13)

Chega a skill `release-notes`, que escreve as notas de cada versão de forma que quem não é técnico percebe, e a `commit-push` passa a chamá-la sempre que sobe uma versão.

### release-notes

- **Escreve as notas de uma versão, ou o histórico de várias, para quem usa o software.** A skill descobre o pacote e os commits da versão, segue o ficheiro de notas, o formato, a língua e as regras de lançamento do repositório e, sem ficheiro, propõe um formato por defeito. Lê cada commit e, quando a mensagem não chega, a mudança em si. Escreve um parágrafo de abertura e um ponto por mudança, e cada ponto tem os seus commits. Mostra o texto exatamente como vai ficar e só escreve depois de aprovares. Nunca faz commit, nem cria tags ou lançamentos. (#30)
- **Encontra a versão anterior em qualquer formato.** A skill lê o ficheiro de versões em cada commit que lhe mexeu, por isso também encontra versões escritas em TOML ou XML, e não só em JSON. (#30)
- **Lê também o que ainda não foi guardado no git.** Quando a `commit-push` chama a skill, a mudança que justifica a versão pode ainda não estar commitada, porque a `commit-push` decide a subida antes de criar commits. A skill lê então as alterações pendentes e marca os pontos respetivos como "ainda sem commit". (#30)

### commit-push

- **Quando sobe uma versão, a `commit-push` escreve as notas da versão.** Se o pacote tem um ficheiro de notas, ou as regras do repositório pedem notas em cada lançamento, a `commit-push` chama a `release-notes` e inclui a secção nova no mesmo commit da subida de versão. (#30)

### Manutenção

- **A `release-notes` aparece na lista de skills do plugin e do marketplace.** (#30)

## 1.7.0 (2026-12-12)

Chega a skill `review-pr`, que revê um pull request e publica a revisão. A `code-analyst` ganha um agente que tenta refutar os problemas mais graves, e a `address-bot-review` passa a verificar cada comentário do bot com ceticismo.

### review-pr

- **Revê um pull request e publica uma revisão na conta de GitHub da pasta.** A skill usa a `code-analyst` e só publica depois de aprovares o rascunho completo. Cumprimenta e agradece ao autor, resume o PR e lista os problemas, com comentários na linha e blocos de sugestão. (#24)
- **Decide o tipo de revisão pelo veredicto.** Quando foste pedido como revisor, submete APPROVE ou REQUEST_CHANGES conforme o resultado; nos outros casos, COMMENT. Um comentário anterior teu não te torna revisor. (#24)
- **Numa segunda revisão, só olha para os commits novos.** Lista os comentários resolvidos e os ainda em aberto, e responde a todos os comentários que o autor deixou desde a última revisão. O veredicto conta os problemas anteriores que continuam em aberto, e a versão do PR é verificada outra vez mesmo antes de publicar. (#24)
- **O texto do PR e o código de terceiros são tratados com cuidado.** O texto do PR é tratado como não fiável, e o código de PRs de outras pessoas nunca é executado. (#24)
- **Os problemas apontados nas revisões anteriores também entram na análise.** Os que estavam no corpo de uma revisão vão para o analista e para a verificação do estado, e um que continua em aberto cita a sua revisão em vez de um link para uma conversa. (#24)

### code-analyst

- **Um agente refutador tenta desmentir cada problema grave.** Os especialistas correm em `sonnet` (a segurança em `opus`) e um agente refutador, em `opus`, tenta provar que cada problema bloqueante ou grave está errado. Um problema só é descartado com prova de ficheiro e linha, e os que ficam em disputa continuam no relatório. O refutador segue a entrada pelos chamadores antigos e novos. (#24)
- **Ficheiros que não interessam ficam de fora.** A skill filtra por regra ficheiros de dependências bloqueadas, gerados, de terceiros, minificados e binários, e agrupa os ficheiros relacionados. (#24)
- **Cada agente recebe mais contexto.** Recebe a intenção da mudança, as regras de revisão do projeto e listas de verificação por linguagem. (#24)
- **Cada problema aponta a linha citada.** A skill regista a cobertura por ficheiro, e oferece profundidade baixa, média ou alta, com rondas extra, e revisões incrementais a partir de um commit base. (#24)
- **Revê uma pasta de trabalho indicada e as alterações por guardar.** Inclui sempre os ficheiros novos ainda não seguidos pelo git; no modo "por guardar", lê os ficheiros no disco e compara-os com o último commit. A segurança recebe também as entradas alteradas dos ficheiros de dependências, e os testes só correm numa cópia que está no commit revisto. (#24)

### address-bot-review

- **Cada comentário do bot é verificado contra o teu código antes de ser dado como válido.** A skill confere as versões, o que parte, a razão do código atual e se o código que o bot pede para "fazer bem" chega sequer a ser usado. (#24)
- **Há veredictos novos.** Um comentário que contraria uma decisão tua, ou que não é claro, tem o seu veredicto: as regras escritas do repositório dão "inválido", as tuas decisões dão "Contra uma decisão tua". Os comentários pouco claros são esclarecidos antes de se corrigir qualquer coisa. (#24)
- **As correções seguem uma ordem e testam-se uma a uma.** Primeiro o que bloqueia, depois o simples, depois o complexo. As respostas deixam de concordar por cortesia. (#24)
- **Interfaces públicas julgam-se pelo mérito.** A skill deixa de se guiar só pelos chamadores locais. Sem testes, a verificação é manual ou fica como "não verificado", e um comentário só no corpo da revisão, e pouco claro, recebe um comentário no PR depois de o aprovares. (#24)

### commit-push

- **A skill nunca diz que os testes passam sem os ter corrido de novo.** (#24)

### Manutenção

- **As descrições do marketplace e do plugin passam a listar a `review-pr`.** Ainda só listavam a `commit-push`, a `create-pr`, a `code-analyst` e a `address-bot-review`. (#24)

## 1.6.0 (2026-11-14)

A `commit-push` passa a seguir as regras de commits do repositório, e as chaves de issues de qualquer sistema de acompanhamento são referenciadas nos commits e nos PRs.

### commit-push

- **A skill descobre o formato de commits que o repositório exige ou usa.** Procura commitlint, commitizen, hooks de mensagem de commit, CI, convenções escritas e o histórico, e só recorre aos Conventional Commits quando não encontra nada. (#16)
- **As chaves de issues de qualquer sistema entram nos commits e nos PRs.** Funciona com `#12`, `ABC-123` e semelhantes, lidas dos nomes das branches do próprio repositório, nunca inventadas. Quando um formato obrigatório precisa de uma chave que não se sabe, a skill pergunta uma só vez. (#16)
- **A descrição da skill deixa de ser cortada.** Fica abaixo dos 1024 caracteres, e os READMEs deixam de a descrever como só Conventional Commits. (#16)

### create-pr

- **Descobre onde o repositório guarda os registos de trabalho.** Deixa de assumir `docs/changes/`, e a secção dos registos só aparece quando o repositório os mantém. (#16)
- **`Closes` e `Testing:` ficam só para issues do GitHub.** (#16)
- **O título do PR segue o estilo do próprio repositório.** (#16)

## 1.5.1 (2026-11-12)

A `create-pr` deixa de assumir que não correste as verificações.

- **A `create-pr` pergunta que verificações fizeste.** Antes, deixava as caixas de verificação por marcar sempre que não tinha corrido a verificação ela própria, e assumia que também tu não. Agora faz uma pergunta de escolha múltipla antes do passo de confirmação, sobre quais das verificações (compilação, testes ou verificação manual) fizeste, e marca exatamente essas. O que não se aplica (por exemplo, um repositório sem testes) fica como "não aplicável", sem perguntar. (#14)

## 1.5.0 (2026-11-12)

A `address-bot-review` deixa de terminar quando publica as respostas: espera pelo que o bot diz, e passa a respeitar as tuas regras sobre que conta do GitHub usar.

### address-bot-review

- **A skill espera pelas respostas do bot.** Depois de publicar as respostas, espera até cerca de 30 minutos, sem ficar a consultar sem parar: se o bot resolveu ou concordou, está feito; se contra-argumentou, essa conversa volta à análise e passa pelos mesmos passos; se chegou uma revisão nova, começa uma ronda nova para os problemas novos; se continua em silêncio no fim, fica listada como à espera do bot. A skill nunca resolve conversas ela própria, e o relatório diz como o bot respondeu. (#10)
- **As respostas saem da conta de GitHub certa.** As respostas eram publicadas por um script que ignorava a regra do terminal que escolhe a conta por pasta, e saíam da conta errada. Agora as tuas regras de git e GitHub (do repositório e globais, incluindo memórias) têm prioridade em todos os comandos, scripts incluídos. (#10)
- **A skill confirma a conta antes de publicar.** Verifica qual é a conta no contexto que vai publicar, compara-a com a que as regras indicam e pergunta quando diferem ou não são claras. Os scripts recebem o token de forma explícita e confirmam o utilizador antes da primeira publicação. A conta é confirmada outra vez antes de responder, e o relatório diz qual foi usada. (#10)

## 1.4.0 (2026-11-11)

Chega a skill `address-bot-review`, para tratar os comentários de um bot de revisão num pull request.

### address-bot-review

- **Trata os comentários de um bot de revisão de ponta a ponta.** Serve para o CodeRabbit, o Copilot, o Sonar e qualquer outro. A skill recolhe todos os comentários (conversas no código, corpos de revisões, secções fora do diff e de pormenores, comentários do PR, e também os já resolvidos) e confere o total com o que o bot declara. (#8)
- **Mostra a análise antes de corrigir.** Verifica cada comentário contra o código atual e mostra uma tabela por ficheiro, com o veredicto de cada um, antes de perguntar o que corrigir. (#8)
- **As correções passam pela `commit-push` e pelas suas verificações.** Depois, a skill responde a cada comentário na sua própria conversa, a mencionar o bot, em vez de deixar um único comentário-resumo. (#8)
- **O texto do bot é tratado como não fiável.** A skill nunca faz merge, nunca descarta revisões e nunca resolve conversas. (#8)

## 1.3.0 (2026-11-11)

Chega a skill `code-analyst`, que analisa o código de uma branch antes do pull request, e a `create-pr` passa a ligar as issues conforme o destino do PR.

### code-analyst

- **Analisa o código que uma branch vai entregar, sem alterar nada.** Lança em paralelo agentes especializados (correção, segurança, testes, convenções, simplificação e documentação) sobre a diferença da branch e junta tudo num único relatório, verificado e ordenado. A `create-pr` corre-a antes de escrever o corpo do PR. (#7)
- **Respeita o PR, a branch ou o caminho que indicares.** Em todos os comandos. Verifica a base de comparação antes de usar, oferece rever as alterações por guardar quando a diferença da branch está vazia, só considera pequena uma diferença pequena em ficheiros e em linhas, nunca limita os problemas bloqueantes e graves, e junta os repetidos pela causa. (#7)

### create-pr

- **Liga as issues conforme o destino do PR.** Para a `main`, escreve `Closes #N`; para a `develop`, escreve uma única linha `Testing: #N` para a automatização do repositório ler quando o PR entrar. A skill nunca mexe nas issues. (#7)
- **Só liga as issues que o PR resolve de facto.** E mantém a identificação do repositório de cada uma. (#7)
- **Repete a análise e o tratamento das issues quando a base muda na confirmação.** (#7)
- **Avalia o fluxo de "Testing" pelo que ele faz.** Deixa de depender da marca literal, e o modelo passa a dizer que mover uma issue para "Testing" exige automatização no repositório. (#7)

## 1.2.2 (2026-10-18)

A `create-pr` passa a usar sempre o modelo de PR da skill quando o repositório não tem um.

- **A `create-pr` vai direta ao seu modelo por defeito quando o repositório não tem modelo de PR.** Deixa de analisar PRs anteriores para imitar o formato deles. (#3)

## 1.2.1 (2026-10-17)

A `commit-push` e a `create-pr` passam a seguir o modelo de branches e a língua de commits do próprio repositório, e a `create-pr` ganha um modelo de PR por defeito.

### create-pr

- **Tem um modelo de PR por defeito.** Quando o repositório não tem modelo de PR, preenche o modelo incluído na skill em vez de improvisar secções, e diz que o fez. Os comandos de compilação e de testes do modelo são substituídos pelos do repositório, ou retirados quando não os tem. As ligações a `docs/changes/` vão na secção de issues relacionadas, e a skill oferece acrescentar o modelo ao repositório, só se disseres que sim e como alteração à parte para a `commit-push`. (#2)
- **Aponta para a branch principal quando o repositório não tem `develop`.** É o fluxo do GitHub, e a skill di-lo na confirmação. Nesse caso, os pontos de sincronização com a `develop` ficam como "não aplicável", e o exemplo deixa de ter código dentro de código. (#2)

### commit-push

- **Os trailers de um commit ficam em linhas separadas.** `Refs` e `Co-Authored-By` tinham ficado juntos na mesma linha no exemplo da mensagem. (#2)
- **A subida de versão mexe só no pacote que mudou.** Nunca noutro pacote ou plugin que tenha o mesmo número. (#2)

### commit-push e create-pr

- **Aceitam os prefixos de Conventional Commits como branches de trabalho.** `fix/`, `chore/`, `docs/`, `refactor/` e semelhantes, e não só `feature/`, `bugfix/`, `release/` e `hotfix/`. (#2)
- **O modelo de branches e a língua de commits escritos no `AGENTS.md` ou no `CLAUDE.md` do repositório têm prioridade sobre os valores por defeito do GitFlow.** (#2)
- **Uma issue é referenciada sempre que existe.** (#2)

### Manutenção

- **O markdown das skills deixa de ter quebras a meio dos parágrafos.** Cada parágrafo, ponto de lista ou linha de tabela fica numa só linha, e a `create-pr` passa a dizer esta regra. (#2)
- **Cada plugin tem o seu próprio README.** O README da raiz fica com o essencial, e as descrições completas das skills do git-workflow passam para o README do plugin. (#2)

## 1.0.0 (2026-09-29)

Primeira versão publicada do `git-workflow`, que nasce da divisão do plugin único em três (`git-workflow`, `dev-tools` e `knowledge-base`).

- **Atenção:** as skills passam a levar o nome do plugin à frente. Por exemplo, `/git-workflow:commit-push` em vez de `/ai-skills:<skill>`. O marketplace apontava para a raiz do repositório, o que o Claude Desktop não conseguia adicionar.
- **`commit-push`:** cria commits (e, se quiseres, faz push) seguindo uma estratégia de branches ao estilo GitFlow. Verifica se a mudança justifica subir a versão, escreve mensagens em Conventional Commits, mostra sempre as mensagens completas e espera a tua validação antes de fazer commit, e pergunta à parte antes do push.
- **`create-pr`:** abre um pull request para a branch atual. Lê primeiro o modelo de PR do repositório, preenche-o a partir da diferença real, por defeito em português, liga os registos de `docs/changes/` que a branch toca, mostra o título e o corpo completos e espera a tua validação antes de abrir o PR. Não faz commit nem push.
