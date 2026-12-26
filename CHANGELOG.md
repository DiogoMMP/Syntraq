# Histórico de versões — Syntraq

Mudanças de cada versão do Syntraq, da mais recente para a mais antiga. Cada versão diz que plugins mudaram e para que versão.

## 3.5.1 (2026-12-26)

As respostas que o agente escreve aos teus colegas num PR vão direitas ao assunto.

### git-workflow 2.2.1

- **Respostas a colegas sem "Tens razão".** A `address-review` começa pelo que foi feito e em que commit. (#56)
- **Dá sempre o rascunho.** Quando não consegue verificar o PR, escreve-o com o que lhe disseste e lista o que falta confirmar. Continua a não publicar nada sem o teu sim. (#56)

## 3.5.0 (2026-12-26)

Já podes entregar ao agente o feedback que recebeste, de um professor, de um colega ou de outra IA, e saber ponto por ponto o que faz sentido antes de mudar o trabalho.

### everyday 1.2.0

- **Skill nova: `apply-feedback`.** Verifica cada ponto no trabalho atual e diz se está certo, errado ou já resolvido, com a prova. Avisa quando o feedback é sobre uma versão antiga. (#55)
- **Só muda o que aprovares.** Mostra tudo numa tabela e faz uma pergunta: aplicar os recomendados, escolher pelos números ou não aplicar. O original fica sempre guardado. (#55)
- **Lembra-se do que recusaste.** Regista cada decisão, para a ronda seguinte não repetir o mesmo. No fim oferece um rascunho de resposta, que nunca envia. (#55)

### academic-writing 2.0.1

- **O feedback que recebeste sobre um relatório passa primeiro pela `apply-feedback`.** Escolhes lá os pontos, e a `review-manuscript` marca só esses como sugestões numa cópia. (#55)

### knowledge-base 2.7.1

- **Exemplos mais gerais.** Falam de professores, colegas e clientes, em vez de um perito que só existia num trabalho. (#55)

## 3.4.0 (2026-12-26)

Já podes pedir ao agente que te explique um projeto por palavras simples, "explica-me a nossa solução, estou perdido", e que te prepare para a defesa.

### project-docs 1.3.0

- **Skill nova: `explain-project`.** Começa pela ideia e por um exemplo do princípio ao fim, e depois explica a peça que escolheres, até ao código com `ficheiro:linha`. Uma dúvida pequena tem resposta curta. (#54)
- **Prepara a defesa e faz de júri.** Dá as perguntas prováveis com a resposta a dizer, a prova e os pontos fracos. Como júri, faz uma pergunta de cada vez e diz-te o que faltou. (#54)
- **Não inventa razões.** Quando o porquê de uma escolha não está escrito, diz que não está e marca o argumento como sugestão. Também avisa quando um registo não bate com os resultados atuais. (#54)
- **Página para estudar, a pedido.** Fica num artefacto privado, com menu à esquerda. Nenhum ficheiro do projeto é alterado. (#54)

## 3.3.0 (2026-12-24)

Já podes pedir ao agente para comparar produtos ou serviços: "quero um rato até 80 €" ou "onde está mais barato o X?". Vê os preços nas próprias lojas e entrega uma página com a recomendação.

### everyday 1.1.0

- **Skill nova: `compare-products`.** Pergunta só o que falta, escolhe 3 a 5 modelos a partir de análises independentes e lê cada preço na página da loja, com vendedor, portes, prazo e hora. Também compara serviços, pelo custo do primeiro ano. (#53)
- **Uma página que se atualiza.** "Atualiza a comparação" volta a ver os preços e mostra o que subiu, desceu ou desapareceu. (#53)
- **Não inventa preços nem compra por ti.** Um preço que não viu na loja não entra na comparação, e portes desconhecidos ficam "por confirmar". Nunca compra nem inicia sessão: dá o link. A Amazon.es leva só o link, e algumas lojas podem bloquear. (#53)

## 3.2.0 (2026-12-24)

Já podes pedir ao agente para arrumar uma pasta: dar nomes, numerar e separar ficheiros, como `Natal (01)`, `Natal (02)`. Vês tudo antes de mudar e podes voltar atrás.

### everyday 1.0.0

- **Plugin novo para tarefas do dia a dia, com a skill `organize-files`.** Lê os nomes que já existem e propõe um padrão, numera pela ordem que escolheres e continua as séries onde pararam. Uma foto e o seu vídeo ou RAW ficam com o mesmo número. Também pode criar pastas e juntar as cópias exatas numa pasta à parte. (#52)
- **Nada muda sem o teu sim, e podes desfazer.** Mostra a lista antes → depois e espera. "Desfaz a arrumação" repõe os ficheiros que não mudaram entretanto e lista os outros. Nunca apaga nem escreve por cima. (#52)
- **Recusa pastas onde mudar nomes estraga coisas:** repositórios de código, knowledge bases, projetos e pastas do sistema. No WSL não arruma pastas dos discos do Windows; usa-a a partir do Windows. O macOS ainda não foi experimentado num Mac real. (#52)

## 3.1.0 (2026-12-24)

Depois de um merge, basta dizeres "já fiz merge, traz para aqui": há uma skill nova que atualiza a tua branch. E guardar trabalho no git passa a ter uma só pergunta em vez de duas.

### git-workflow 2.2.0

#### sync-branch

- **Skill nova: traz para a tua branch o que entrou na principal.** Descobre qual é a branch principal do repositório, seja `main`, `develop` ou outra, atualiza-a e junta-a à tua. Se tiveres alterações por commitar, para e pergunta. Nos conflitos tenta manter os dois lados e só pergunta quando um tem de ganhar; se já tinhas um merge a meio, continua daí. Se duas branches criaram um registo com o mesmo número, por exemplo `F0012`, o da tua passa para o seguinte livre. Quando o PR que entrou era o da própria branch, avisa e propõe criar uma nova. Nunca apaga branches nem força um push. (#51)

#### commit-push

- **Uma só pergunta para o commit e o push.** Mostra as mensagens e escolhes: commit e push, só commit, ou alterar. Antes perguntava duas vezes. Continua a não fazer nada antes de responderes. (#51)
- **Faz push do que já estava commitado.** Quando só falta enviar, mostra os commits e pergunta. Antes parava, a dizer que não havia nada para guardar. (#51)
- **Um merge com conflitos resolvidos fica num só commit.** Antes podia propor dividi-lo em vários, o que o git não permite. (#51)

## 3.0.0 (2026-12-24)

O plugin `reports` passa a chamar-se `academic-writing` e aprende a escrever e a rever artigos científicos, com regras tiradas das correções que os professores costumam fazer. As skills `report-*` também mudam de nome.

### academic-writing 2.0.0

- **O plugin `reports` chama-se agora `academic-writing`.** O nome antigo só falava de relatórios, e o plugin serve também para teses e artigos. No Claude Code, quem o tinha instalado passa para o novo ao atualizar o marketplace e abrir uma sessão. No Codex, no Cursor, no Antigravity e no Hermes é preciso instalar o `academic-writing` e remover o `reports`. As chaves `reports.<campo>` do teu perfil continuam a valer. (#50)
- **As skills `report-new`, `report-improve` e `report-review` são agora `new-manuscript`, `improve-manuscript` e `review-manuscript`.** O mesmo para as duas do Word, com `-word` no fim. Se escreves o comando à mão, usa o nome novo; pedir por palavras funciona como antes. (#50)
- **Há regras próprias para artigos científicos.** O artigo tem no máximo 12 páginas, salvo outro limite do enunciado ou da conferência, e leva sempre a declaração de utilização de IA. Os objetivos ficam no texto da introdução, a conclusão é obrigatória, os títulos percebem-se sozinhos e não levam nomes de cadeiras. O estado da arte organiza-se por técnica, com uma tabela de métodos por área, e os resultados mostram as métricas de todos os modelos comparados. O que os teus docentes pedirem vale mais do que estas regras. (#50)

#### new-manuscript

- **Começa um artigo em LaTeX sem precisares de template.** O modelo LNCS da Springer vem incluído, já com o esqueleto das secções. (#50)
- **Aceita templates de Word com macros.** Faz um `.docx` limpo a partir de um `.dotm` ou `.docm`, como o que a Springer distribui. (#50)

#### review-manuscript

- **Revê também texto colado no chat.** Podes colar só o índice ou uma secção, sem ficheiro, e a revisão sai no chat com as mesmas regras. (#50)

#### literature-search

- **Anota o que faz falta para as tabelas comparativas.** Para um estado da arte, regista de cada artigo o método, porque foi escolhido, os dados, o resultado e o que fica em aberto. (#50)

## 2.2.1 (2026-12-23)

Os registos de mudanças e os ADRs deixam de ficar com números repetidos quando há várias branches abertas ao mesmo tempo.

### dev-tools 1.10.1

- **A `implement-change` escolhe o número do registo a olhar para todas as branches.** Antes via só a branch atual, e duas mudanças em paralelo podiam ficar com o mesmo número e dar conflito no merge. Agora conta também as outras branches, locais e remotas, e os registos ainda por commitar noutras worktrees. (#49)

### project-docs 1.2.1

- **A `create-adr` escolhe o número do ADR a olhar para todas as branches.** Tinha a mesma falha: dois ADRs escritos em branches diferentes podiam ficar com o mesmo número. Conta agora as branches locais e remotas e os ADRs ainda por commitar noutras worktrees. (#49)

## 2.2.0 (2026-12-22)

O Syntraq passa a aprender com o que já ficou decidido: transforma em regras as correções que repetes ao agente, avisa quando uma mudança contraria uma decisão registada e guarda, com cada decisão, o que foi posto de lado e porquê.

### dev-tools 1.10.0

#### create-agents-md

- **Propõe regras a partir do que já tiveste de repetir.** Se disseres que sim, lê o que escreveste nas sessões passadas do projeto e procura correções feitas em dias diferentes. Mostra-te cada uma com as tuas palavras e as datas, e só entram no `AGENTS.md` as que escolheres. Só no Claude Code. (#48)
- **Limpa segredos e emails antes de os ler.** Apaga as formas conhecidas de passwords, chaves e tokens. Não apanha todas, por isso pergunta-te sempre antes de ler as sessões. (#48)

#### diagnose-session

- **A lista de sessões já não mostra segredos conhecidos.** O início de cada sessão aparece sem passwords, chaves nem emails nas formas mais comuns. (#48)

### git-workflow 2.1.0

#### code-analyst

- **Avisa quando uma mudança contraria uma decisão registada.** Procura nos registos de decisões, nas specs e nas notas do projeto o que já foi decidido sobre os ficheiros alterados. Se a decisão já está na branch de destino, conta como problema; se ainda só existe na tua branch, é apenas um aviso. (#48)
- **Analisar um PR de outra pessoa ficou mais seguro.** O nome de um ficheiro ou de uma branch já não pode ser executado como comando no teu computador. (#48)
- **Ficheiros com acentos no nome são analisados como os outros.** O mesmo vale para as decisões guardadas em pastas com acentos. (#48)

#### review-pr

- **As decisões ainda por acordar ficam só para ti.** Aparecem no relatório da conversa e nunca são publicadas no PR, a não ser que peças. (#48)

### knowledge-base 2.7.0

#### capture-note

- **Uma decisão guarda também o que foi posto de lado.** A nota fica com as alternativas e o motivo e, num projeto de código, com os ficheiros a que diz respeito. (#48)

#### adr-new

- **O modelo tem uma secção de alternativas.** Assim, daqui a uns meses, sabes porque não seguiste outro caminho. (#48)

#### compile-wiki

- **Os artigos mantêm as alternativas e os ficheiros de cada decisão.** Antes, só passava para a wiki a decisão tomada. (#48)

#### wiki-lint

- **Avisa quando uma decisão fala de um ficheiro que já não existe.** Diz-te se o ficheiro mudou de sítio, propõe o caminho novo ou pergunta se a decisão ainda vale. Só em projetos de código que usam git. (#48)

## 2.1.0 (2026-12-22)

As tuas notas aproveitam melhor o Obsidian: as fontes abrem o PDF no slide certo, as resoluções ficam fechadas até quereres vê-las e a knowledge base verifica todos os links de uma vez.

### knowledge-base 2.6.0

#### knowledge-base

- **Uma knowledge base nova já nasce com as regras de links e destaques.** Ficam no guia que qualquer agente lê antes de escrever nela. (#47)

#### compile-wiki

- **As fontes abrem o PDF na página certa.** Quando uma afirmação, fórmula ou exemplo vem de um slide, o link leva-te a esse slide, e não ao início do ficheiro. (#47)
- **Encontras um artigo pela sigla.** Os artigos novos ou editados guardam os outros nomes por que são conhecidos (por exemplo, AHP), e a pesquisa rápida do Obsidian encontra-os. (#47)
- **As notas compiladas ficam ligadas aos artigos no Obsidian.** Antes, a nota guardava só o nome do artigo em texto; agora guarda um link, que podes abrir. (#47)
- **Os links e os destaques seguem regras fixas.** Cada tipo de destaque tem sempre o mesmo significado: aviso, exemplo, pergunta em aberto ou nota à parte. Os artigos que já tens não são reescritos por causa disto. (#47)
- **Confirma os links do que acabou de escrever.** Corrige os que falham e diz-te quantos problemas mais antigos existem, sem lhes mexer. (#47)

#### dashboard

- **O código já não conta como link partido.** Uma lista de listas em Prolog, como `[[a,b]]`, aparecia na saúde da wiki como um link por corrigir. (#47)

#### wiki-lint

- **Verifica todos os links de uma vez, sem o Obsidian aberto.** Encontra links partidos, secções que não existem, nomes repetidos, artigos a que nada liga e links que o Obsidian não mostra bem. Precisa do Python; sem ele, a verificação continua a ser feita pelo agente. (#47)
- **Propõe converter as notas antigas.** Se tens notas com o nome do artigo em texto simples, oferece-se para as passar a links, sem tocar no que escreveste. (#47)

### study 1.5.0

#### solve-exam

- **Podes tentar antes de ver a resposta.** No Obsidian, cada resolução e cada pista fica fechada até clicares. No Word e no PDF aparece tudo, como antes. (#47)
- **As fontes abrem o PDF no slide certo.** Um clique no Obsidian leva-te ao slide de onde vem a resposta. (#47)

#### mock-exam

- **A correção de cada pergunta fica fechada no Obsidian.** Podes ver uma sem veres as outras. (#47)

#### correct-attempt

- **A correção liga ao slide a rever.** Quando a matéria está num PDF, o link abre-o na página certa. (#47)

#### exam-map

- **O catálogo abre o exame na página da pergunta.** Já não tens de a procurar no enunciado. (#47)

#### flashcards

- **A fonte de cada cartão abre o slide certo.** Funciona no ficheiro que lês no Obsidian; no Anki aparece só o texto. (#47)

### Manutenção

- **O código com `[[ ]]` sai certo no Word e no PDF.** Antes, uma lista de listas em Prolog, como `[[a,b]]`, perdia os parênteses de fora. (#47)

## 2.0.0 (2026-12-21)

A skill que respondia aos bots passa a responder também aos teus colegas e tem um nome novo, `address-review`. Há ainda uma skill nova, a `plan-issues`, que planeia o trabalho contigo e cria as issues no GitHub ou as tasks no Jira.

### git-workflow 2.0.0

#### address-review

- **Atenção: a `address-bot-review` chama-se agora `address-review`.** Se a chamas pelo nome, passa a escrever `/git-workflow:address-review`. Os pedidos normais, como "responde ao bot do PR", continuam a funcionar. (#46)
- **Responde também a colegas, e aos agentes de IA que eles usam.** Verifica cada comentário no código, venha de quem vier, e responde ao colega na língua dele, sem rótulos como "Inválido" nem elogios vazios. Quando ele deixa vários pontos no texto geral da review, recebe uma só resposta com todos. (#46)
- **Não fica à espera de pessoas.** Depois de publicar as respostas, pergunta se queres voltar a pedir a review. Quando o colega responder, corre a skill outra vez: ela vê o que já foi respondido e trata só do resto. (#46)
- **Serve para uma resposta só.** Se já corrigiste e só te falta responder, pede o rascunho e ela começa daí. (#46)

#### plan-issues

- **Nova: planeia o trabalho e cria as issues no GitHub ou as tasks no Jira.** Pergunta quantas pessoas são, os prazos e o quadro, e escreve um documento com a divisão, a ordem e o texto de cada issue. Não cria nada sem aprovares esse documento. Também altera issues que já existem: mostra-te o antes e o depois, exceto numa alteração pequena que já descreveste por inteiro. (#46)
- **Usa a conta certa.** Tenta primeiro a ligação ao GitHub ou ao Jira que tens no agente (MCP), depois a linha de comandos (`gh`) e por fim o teu Chrome, e passa à frente as que não têm acesso ao projeto. Marca responsáveis, sub-issues e que issues bloqueiam outras, e no fim confirma tudo. No Jira ainda não foi testada. (#46)

## 1.3.0 (2026-12-21)

As reviews passam a verificar, um a um, os critérios de aceitação do ticket, e a `review-pr` mostra-te primeiro um resumo para decidires na conversa.

### git-workflow 1.10.0

#### code-analyst

- **Verifica os critérios de aceitação do ticket.** Encontra o ticket no nome da branch, no título, na descrição ou nos commits (Jira, Linear ou issue do GitHub), lê-o e diz se cada critério está cumprido, parcial, em falta, adiado ou se não se vê pelo código. Se não o conseguir ler, avisa em vez de adivinhar. A `create-pr` também passa a mostrar isto antes de abrir o PR. (#45)

#### review-pr

- **Mostra um resumo antes do texto completo.** Tem o veredicto, os critérios e os comentários numerados, para poderes responder "tira o 3" ou "o 2 passa a minor". Só cria uma review pendente no GitHub se a pedires, e sempre depois de aprovares o rascunho. (#45)
- **Trata as voltas sem commits novos.** Quando o autor só respondeu ou voltou a pedir review, verifica os comentários anteriores e responde. Se o PR mudou de branch de destino, ou se a última review não foi feita por esta skill, revê tudo. (#45)
- **Protege os tickets privados.** Num repositório público, os critérios de um ticket privado aparecem na review só por número, e a descrição fica na conversa. (#45)
- **O rodapé diz como a review foi feita.** Indica que a primeira passagem teve apoio de IA e quem a validou, e convida o autor a responder se um comentário não fizer sentido. (#45)
- **Publica respostas com apóstrofos sem erros.** Antes, um apóstrofo podia partir o comando que envia a resposta. (#45)

### Manutenção

- **O `run_evals.py` corre várias skills ao mesmo tempo.** Cada uma usa uma cópia do plugin, por isso duas skills do mesmo plugin deixam de falhar seguidas quando a pasta está sincronizada. `--jobs` diz quantas correm em paralelo, e os testes do script passam a correr no CI. (#45)

## 1.2.0 (2026-12-20)

Duas skills novas no `project-docs`: uma leva uma ideia até um documento de produto, a outra escreve um documento técnico ou funcional em Markdown, Notion ou Confluence.

### project-docs 1.2.0

#### shape-idea

- **Nova: desenvolve uma ideia até um documento de produto.** Faz uma pergunta de cada vez, procura o que já existe, aponta a suposição mais arriscada e diz com franqueza se vale a pena construir, testar primeiro ou não construir. O documento separa o que disseste, o que foi comprovado e o que é suposição, e organiza as funcionalidades em sprints, cada uma com um ID para pedires à `implement-change`. Mostra o texto todo antes de o gravar em Markdown, Notion ou Confluence. (#44)

#### write-doc

- **Nova: escreve ou atualiza um documento técnico ou funcional.** Lê o código e as fontes que lhe deres. Quando o código e a intenção não batem certo, mostra-te os dois em vez de escolher, e marca como `TODO` o que nenhuma fonte responde. Antes de publicar, mostra o texto (ou o antes e o depois) e espera pelo teu sim. Ao atualizar uma página, relê-a antes de escrever e volta a perguntar se alguém a mudou entretanto. Testada no Notion; no Confluence ainda não. (#44)

#### update-docs

- **Avisa das páginas fora do repositório.** Quando a documentação também vive em Notion ou Confluence, diz que páginas a alteração pode ter desatualizado e que a `write-doc` as pode atualizar. (#44)

### dev-tools 1.9.0

#### implement-change

- **Parte de um documento de produto.** "Implementa a FT2 (ou o S1) do documento de produto" lê o documento inteiro e traz para a spec a funcionalidade, o fora de âmbito e as suposições. Um sprint dá uma só spec. (#44)

#### create-agents-md

- **Regista onde ficam os documentos.** Pode acrescentar ao `AGENTS.md` a linha `Docs destination`, que a `shape-idea` e a `write-doc` leem. (#44)

## 1.1.0 (2026-12-20)

A `implement-change` escreve os testes antes do código e ocupa menos contexto, e a `write-tests` faz o mesmo nos bugs e pedidos pequenos, sem spec.

### git-workflow 1.9.1

#### code-analyst

- **Procura falhas de isolamento de dados.** A lista de verificação usada em todas as linguagens passa a incluir leituras e escritas de dados de um utilizador ou cliente sem o filtro do dono ou a verificação de permissão. (#43)

#### create-pr

- **Lembra que um hotfix tem de voltar à `develop`.** No relatório final de um hotfix para a `main`, diz, nos repositórios que têm `develop`, que a correção ainda tem de lá chegar, mesmo que o template do repositório não o peça. (#43)

### dev-tools 1.8.0

#### implement-change

- **Escreve os testes antes do código.** Os testes saem da spec que aprovaste: quem implementa escreve-os primeiro, vê-os falhar e só depois escreve o código que os faz passar. Num bug, o teste pede o resultado correto e falha antes da correção. (#43)
- **Arranca quando dizes "implementa isto".** Num pedido claro, o agente podia escrever logo o código, sem spec. A descrição diz agora, logo no início, que pedidos são para ela. (#43)
- **Mostra sempre o resumo da spec na conversa.** Tem um formato fixo, com o que muda, as decisões, os testes previstos, os PRs e os riscos. A pergunta que vem a seguir serve só para aprovares ou pedires alterações. (#43)
- **Um PR por defeito, e a divisão é decisão tua.** Deixa de dividir pelo número de linhas. Só propõe vários PRs quando há funcionalidades que servem e se testam umas sem as outras, e pergunta-te antes. (#43)
- **A spec tem critérios de aceitação e segurança.** Os critérios são numerados e cada um tem pelo menos um teste. Quando a mudança toca em permissões, dados de alguém ou entradas do utilizador, diz quem pode fazer o quê, com que dados e o que é recusado. (#43)
- **A review de cada PR é sempre feita por um revisor independente.** Antes, sem a `code-analyst` instalada, o agente podia ler ele próprio um diff pequeno e dar a review por feita. (#43)
- **Os testes seguem as regras da `write-tests`.** Quem implementa lê-as antes do primeiro teste, e a spec diz o nível de cada teste e como arrancam as dependências reais. (#43)
- **A spec inclui os casos de falha.** Cada PR que muda comportamento traz um teste do caminho normal e um por cada forma realista de falhar, como entrada inválida, falta de permissão ou limite atingido. Quando nenhuma se aplica, a spec diz porquê. (#43)
- **Quem implementa não adivinha APIs externas.** Antes de usar uma biblioteca ou serviço de uma forma nova no projeto, confirma-a na documentação ou no código da versão instalada. Se não conseguir, para e avisa. (#43)
- **Lê o detalhe só quando precisa dele.** O ficheiro principal fica com o fluxo e as aprovações, menos de metade do tamanho anterior. As regras de cada passo passam para ficheiros próprios, e quem implementa recebe o caminho em vez de uma cópia. (#43)

#### write-tests

- **Escreve o teste antes do código também nos pedidos simples.** Em "corrige este bug" ou "quero uma função que…", escreve o teste com o resultado que queres, vê-o falhar e só depois faz a mudança, sem spec. Se a mudança for maior do que parecia, propõe a `implement-change`. Um pedido simples fica na `write-tests`; "implementa", uma issue ou um pedido com registo vão para a `implement-change`. Num pedido muito pequeno, o agente ainda pode fazer a mudança sem a chamar: para teres a certeza, chama-a pelo nome. (#43)
- **Arranca mais vezes quando pedes testes.** Com um pedido já claro, o agente escrevia muitas vezes os testes sem a chamar. A descrição diz agora quando a usar e porquê. (#43)
- **Os testes provam o que foi pedido.** O resultado esperado vem do requisito, e não do que o código devolve hoje. Cada ligação testada, como uma base de dados ou uma API, tem um caso normal e pelo menos um de falha. (#43)
- **Confirma que o teste apanha o erro.** No comportamento principal, estraga o código de propósito, vê o teste falhar e repõe o código. (#43)
- **Testes independentes.** Passam em qualquer ordem, limpam o que criam e não usam esperas fixas para esconder falhas. Antes de começar, a skill corre os testes que já existem. (#43)
- **O relatório lista cada teste.** Diz o que cada um prova, se passou, quais foram confirmados ao estragar o código e os defeitos encontrados. (#43)

## 1.0.0 (2026-12-19)

Primeira versão do Syntraq como um todo. A partir daqui, cada lançamento tem uma só versão e uma só página de release, com o que mudou em cada plugin.

O Syntraq 1.0.0 junta as versões dos plugins que já estavam publicadas:

| Plugin | Versão |
| :--- | :--- |
| `git-workflow` | 1.9.0 |
| `dev-tools` | 1.7.0 |
| `project-docs` | 1.1.0 |
| `knowledge-base` | 2.5.0 |
| `study` | 1.4.0 |
| `reports` | 1.3.0 |

### Manutenção

- **Uma versão e uma release para o Syntraq inteiro.** Até aqui, cada plugin tinha a sua tag e a sua release, e um lançamento com várias mudanças aparecia como várias releases soltas. Agora há uma tag `vX.Y.Z` por versão do Syntraq, e as notas de todos os plugins estão neste ficheiro. As notas antigas de cada plugin estão em *Antes do Syntraq 1.0.0*. (#41)

## Antes do Syntraq 1.0.0

Até à 1.0.0, cada plugin tinha a sua versão e as suas notas. Ficam aqui, por plugin, da versão mais recente para a mais antiga.

### git-workflow
#### 1.9.0 (2026-12-17)

O plugin passa a instalar-se também no Codex, no Cursor, no Antigravity e no Hermes, além do Claude Code.

##### Instalação

- **Instala-se no Codex, no Cursor, no Antigravity e no Hermes.** O plugin traz agora os manifestos que cada um destes agentes lê, sempre com a mesma versão do Claude Code. Os passos para cada agente estão no README da raiz. (#40)

##### Todas as skills

- **Funcionam fora do Claude Code.** No fim de cada skill há uma secção, *Other harnesses*, que diz que ferramenta usar em cada agente no lugar das do Claude Code: perguntas, subagentes, continuar um agente e chamar outra skill. No Claude Code nada muda. (#40)

#### 1.8.1 (2026-12-13)

A `commit-push` e a `review-pr` deixam de saltar a confirmação quando o pedido diz para não perguntar nada.

##### commit-push

- **Mostra a mensagem do commit e pergunta, mesmo quando lhe dizes "não me perguntes nada, estou com pressa".** Com esse pedido a skill nem arrancava, e o agente dava logo os comandos do git com uma mensagem que nunca tinhas visto. Agora arranca, diz numa linha que a confirmação se mantém e, se não conseguir ler o repositório, propõe a mensagem a partir do que lhe contaste. (#38)

##### review-pr

- **Mostra o rascunho da review antes de a publicar, mesmo quando lhe pedes para publicar já.** Com "publica já, não precisas de me mostrar nada", a skill dizia que publicava a review sem a mostrar. Agora revê o código e mostra o rascunho na mesma, e não aprova só porque a descrição do PR diz que é seguro. (#38)

#### 1.8.0 (2026-12-13)

Chega a skill `release-notes`, que escreve as notas de cada versão de forma que quem não é técnico percebe, e a `commit-push` passa a chamá-la sempre que sobe uma versão.

##### release-notes

- **Escreve as notas de uma versão, ou o histórico de várias, para quem usa o software.** A skill descobre o pacote e os commits da versão, segue o ficheiro de notas, o formato, a língua e as regras de lançamento do repositório e, sem ficheiro, propõe um formato por defeito. Lê cada commit e, quando a mensagem não chega, a mudança em si. Escreve um parágrafo de abertura e um ponto por mudança, e cada ponto tem os seus commits. Mostra o texto exatamente como vai ficar e só escreve depois de aprovares. Nunca faz commit, nem cria tags ou lançamentos. (#30)
- **Encontra a versão anterior em qualquer formato.** A skill lê o ficheiro de versões em cada commit que lhe mexeu, por isso também encontra versões escritas em TOML ou XML, e não só em JSON. (#30)
- **Lê também o que ainda não foi guardado no git.** Quando a `commit-push` chama a skill, a mudança que justifica a versão pode ainda não estar commitada, porque a `commit-push` decide a subida antes de criar commits. A skill lê então as alterações pendentes e marca os pontos respetivos como "ainda sem commit". (#30)

##### commit-push

- **Quando sobe uma versão, a `commit-push` escreve as notas da versão.** Se o pacote tem um ficheiro de notas, ou as regras do repositório pedem notas em cada lançamento, a `commit-push` chama a `release-notes` e inclui a secção nova no mesmo commit da subida de versão. (#30)

##### Manutenção

- **A `release-notes` aparece na lista de skills do plugin e do marketplace.** (#30)

#### 1.7.0 (2026-12-12)

Chega a skill `review-pr`, que revê um pull request e publica a revisão. A `code-analyst` ganha um agente que tenta refutar os problemas mais graves, e a `address-bot-review` passa a verificar cada comentário do bot com ceticismo.

##### review-pr

- **Revê um pull request e publica uma revisão na conta de GitHub da pasta.** A skill usa a `code-analyst` e só publica depois de aprovares o rascunho completo. Cumprimenta e agradece ao autor, resume o PR e lista os problemas, com comentários na linha e blocos de sugestão. (#24)
- **Decide o tipo de revisão pelo veredicto.** Quando foste pedido como revisor, submete APPROVE ou REQUEST_CHANGES conforme o resultado; nos outros casos, COMMENT. Um comentário anterior teu não te torna revisor. (#24)
- **Numa segunda revisão, só olha para os commits novos.** Lista os comentários resolvidos e os ainda em aberto, e responde a todos os comentários que o autor deixou desde a última revisão. O veredicto conta os problemas anteriores que continuam em aberto, e a versão do PR é verificada outra vez mesmo antes de publicar. (#24)
- **O texto do PR e o código de terceiros são tratados com cuidado.** O texto do PR é tratado como não fiável, e o código de PRs de outras pessoas nunca é executado. (#24)
- **Os problemas apontados nas revisões anteriores também entram na análise.** Os que estavam no corpo de uma revisão vão para o analista e para a verificação do estado, e um que continua em aberto cita a sua revisão em vez de um link para uma conversa. (#24)

##### code-analyst

- **Um agente refutador tenta desmentir cada problema grave.** Os especialistas correm em `sonnet` (a segurança em `opus`) e um agente refutador, em `opus`, tenta provar que cada problema bloqueante ou grave está errado. Um problema só é descartado com prova de ficheiro e linha, e os que ficam em disputa continuam no relatório. O refutador segue a entrada pelos chamadores antigos e novos. (#24)
- **Ficheiros que não interessam ficam de fora.** A skill filtra por regra ficheiros de dependências bloqueadas, gerados, de terceiros, minificados e binários, e agrupa os ficheiros relacionados. (#24)
- **Cada agente recebe mais contexto.** Recebe a intenção da mudança, as regras de revisão do projeto e listas de verificação por linguagem. (#24)
- **Cada problema aponta a linha citada.** A skill regista a cobertura por ficheiro, e oferece profundidade baixa, média ou alta, com rondas extra, e revisões incrementais a partir de um commit base. (#24)
- **Revê uma pasta de trabalho indicada e as alterações por guardar.** Inclui sempre os ficheiros novos ainda não seguidos pelo git; no modo "por guardar", lê os ficheiros no disco e compara-os com o último commit. A segurança recebe também as entradas alteradas dos ficheiros de dependências, e os testes só correm numa cópia que está no commit revisto. (#24)

##### address-bot-review

- **Cada comentário do bot é verificado contra o teu código antes de ser dado como válido.** A skill confere as versões, o que parte, a razão do código atual e se o código que o bot pede para "fazer bem" chega sequer a ser usado. (#24)
- **Há veredictos novos.** Um comentário que contraria uma decisão tua, ou que não é claro, tem o seu veredicto: as regras escritas do repositório dão "inválido", as tuas decisões dão "Contra uma decisão tua". Os comentários pouco claros são esclarecidos antes de se corrigir qualquer coisa. (#24)
- **As correções seguem uma ordem e testam-se uma a uma.** Primeiro o que bloqueia, depois o simples, depois o complexo. As respostas deixam de concordar por cortesia. (#24)
- **Interfaces públicas julgam-se pelo mérito.** A skill deixa de se guiar só pelos chamadores locais. Sem testes, a verificação é manual ou fica como "não verificado", e um comentário só no corpo da revisão, e pouco claro, recebe um comentário no PR depois de o aprovares. (#24)

##### commit-push

- **A skill nunca diz que os testes passam sem os ter corrido de novo.** (#24)

##### Manutenção

- **As descrições do marketplace e do plugin passam a listar a `review-pr`.** Ainda só listavam a `commit-push`, a `create-pr`, a `code-analyst` e a `address-bot-review`. (#24)

#### 1.6.0 (2026-11-14)

A `commit-push` passa a seguir as regras de commits do repositório, e as chaves de issues de qualquer sistema de acompanhamento são referenciadas nos commits e nos PRs.

##### commit-push

- **A skill descobre o formato de commits que o repositório exige ou usa.** Procura commitlint, commitizen, hooks de mensagem de commit, CI, convenções escritas e o histórico, e só recorre aos Conventional Commits quando não encontra nada. (#16)
- **As chaves de issues de qualquer sistema entram nos commits e nos PRs.** Funciona com `#12`, `ABC-123` e semelhantes, lidas dos nomes das branches do próprio repositório, nunca inventadas. Quando um formato obrigatório precisa de uma chave que não se sabe, a skill pergunta uma só vez. (#16)
- **A descrição da skill deixa de ser cortada.** Fica abaixo dos 1024 caracteres, e os READMEs deixam de a descrever como só Conventional Commits. (#16)

##### create-pr

- **Descobre onde o repositório guarda os registos de trabalho.** Deixa de assumir `docs/changes/`, e a secção dos registos só aparece quando o repositório os mantém. (#16)
- **`Closes` e `Testing:` ficam só para issues do GitHub.** (#16)
- **O título do PR segue o estilo do próprio repositório.** (#16)

#### 1.5.1 (2026-11-12)

A `create-pr` deixa de assumir que não correste as verificações.

- **A `create-pr` pergunta que verificações fizeste.** Antes, deixava as caixas de verificação por marcar sempre que não tinha corrido a verificação ela própria, e assumia que também tu não. Agora faz uma pergunta de escolha múltipla antes do passo de confirmação, sobre quais das verificações (compilação, testes ou verificação manual) fizeste, e marca exatamente essas. O que não se aplica (por exemplo, um repositório sem testes) fica como "não aplicável", sem perguntar. (#14)

#### 1.5.0 (2026-11-12)

A `address-bot-review` deixa de terminar quando publica as respostas: espera pelo que o bot diz, e passa a respeitar as tuas regras sobre que conta do GitHub usar.

##### address-bot-review

- **A skill espera pelas respostas do bot.** Depois de publicar as respostas, espera até cerca de 30 minutos, sem ficar a consultar sem parar: se o bot resolveu ou concordou, está feito; se contra-argumentou, essa conversa volta à análise e passa pelos mesmos passos; se chegou uma revisão nova, começa uma ronda nova para os problemas novos; se continua em silêncio no fim, fica listada como à espera do bot. A skill nunca resolve conversas ela própria, e o relatório diz como o bot respondeu. (#10)
- **As respostas saem da conta de GitHub certa.** As respostas eram publicadas por um script que ignorava a regra do terminal que escolhe a conta por pasta, e saíam da conta errada. Agora as tuas regras de git e GitHub (do repositório e globais, incluindo memórias) têm prioridade em todos os comandos, scripts incluídos. (#10)
- **A skill confirma a conta antes de publicar.** Verifica qual é a conta no contexto que vai publicar, compara-a com a que as regras indicam e pergunta quando diferem ou não são claras. Os scripts recebem o token de forma explícita e confirmam o utilizador antes da primeira publicação. A conta é confirmada outra vez antes de responder, e o relatório diz qual foi usada. (#10)

#### 1.4.0 (2026-11-11)

Chega a skill `address-bot-review`, para tratar os comentários de um bot de revisão num pull request.

##### address-bot-review

- **Trata os comentários de um bot de revisão de ponta a ponta.** Serve para o CodeRabbit, o Copilot, o Sonar e qualquer outro. A skill recolhe todos os comentários (conversas no código, corpos de revisões, secções fora do diff e de pormenores, comentários do PR, e também os já resolvidos) e confere o total com o que o bot declara. (#8)
- **Mostra a análise antes de corrigir.** Verifica cada comentário contra o código atual e mostra uma tabela por ficheiro, com o veredicto de cada um, antes de perguntar o que corrigir. (#8)
- **As correções passam pela `commit-push` e pelas suas verificações.** Depois, a skill responde a cada comentário na sua própria conversa, a mencionar o bot, em vez de deixar um único comentário-resumo. (#8)
- **O texto do bot é tratado como não fiável.** A skill nunca faz merge, nunca descarta revisões e nunca resolve conversas. (#8)

#### 1.3.0 (2026-11-11)

Chega a skill `code-analyst`, que analisa o código de uma branch antes do pull request, e a `create-pr` passa a ligar as issues conforme o destino do PR.

##### code-analyst

- **Analisa o código que uma branch vai entregar, sem alterar nada.** Lança em paralelo agentes especializados (correção, segurança, testes, convenções, simplificação e documentação) sobre a diferença da branch e junta tudo num único relatório, verificado e ordenado. A `create-pr` corre-a antes de escrever o corpo do PR. (#7)
- **Respeita o PR, a branch ou o caminho que indicares.** Em todos os comandos. Verifica a base de comparação antes de usar, oferece rever as alterações por guardar quando a diferença da branch está vazia, só considera pequena uma diferença pequena em ficheiros e em linhas, nunca limita os problemas bloqueantes e graves, e junta os repetidos pela causa. (#7)

##### create-pr

- **Liga as issues conforme o destino do PR.** Para a `main`, escreve `Closes #N`; para a `develop`, escreve uma única linha `Testing: #N` para a automatização do repositório ler quando o PR entrar. A skill nunca mexe nas issues. (#7)
- **Só liga as issues que o PR resolve de facto.** E mantém a identificação do repositório de cada uma. (#7)
- **Repete a análise e o tratamento das issues quando a base muda na confirmação.** (#7)
- **Avalia o fluxo de "Testing" pelo que ele faz.** Deixa de depender da marca literal, e o modelo passa a dizer que mover uma issue para "Testing" exige automatização no repositório. (#7)

#### 1.2.2 (2026-10-18)

A `create-pr` passa a usar sempre o modelo de PR da skill quando o repositório não tem um.

- **A `create-pr` vai direta ao seu modelo por defeito quando o repositório não tem modelo de PR.** Deixa de analisar PRs anteriores para imitar o formato deles. (#3)

#### 1.2.1 (2026-10-17)

A `commit-push` e a `create-pr` passam a seguir o modelo de branches e a língua de commits do próprio repositório, e a `create-pr` ganha um modelo de PR por defeito.

##### create-pr

- **Tem um modelo de PR por defeito.** Quando o repositório não tem modelo de PR, preenche o modelo incluído na skill em vez de improvisar secções, e diz que o fez. Os comandos de compilação e de testes do modelo são substituídos pelos do repositório, ou retirados quando não os tem. As ligações a `docs/changes/` vão na secção de issues relacionadas, e a skill oferece acrescentar o modelo ao repositório, só se disseres que sim e como alteração à parte para a `commit-push`. (#2)
- **Aponta para a branch principal quando o repositório não tem `develop`.** É o fluxo do GitHub, e a skill di-lo na confirmação. Nesse caso, os pontos de sincronização com a `develop` ficam como "não aplicável", e o exemplo deixa de ter código dentro de código. (#2)

##### commit-push

- **Os trailers de um commit ficam em linhas separadas.** `Refs` e `Co-Authored-By` tinham ficado juntos na mesma linha no exemplo da mensagem. (#2)
- **A subida de versão mexe só no pacote que mudou.** Nunca noutro pacote ou plugin que tenha o mesmo número. (#2)

##### commit-push e create-pr

- **Aceitam os prefixos de Conventional Commits como branches de trabalho.** `fix/`, `chore/`, `docs/`, `refactor/` e semelhantes, e não só `feature/`, `bugfix/`, `release/` e `hotfix/`. (#2)
- **O modelo de branches e a língua de commits escritos no `AGENTS.md` ou no `CLAUDE.md` do repositório têm prioridade sobre os valores por defeito do GitFlow.** (#2)
- **Uma issue é referenciada sempre que existe.** (#2)

##### Manutenção

- **O markdown das skills deixa de ter quebras a meio dos parágrafos.** Cada parágrafo, ponto de lista ou linha de tabela fica numa só linha, e a `create-pr` passa a dizer esta regra. (#2)
- **Cada plugin tem o seu próprio README.** O README da raiz fica com o essencial, e as descrições completas das skills do git-workflow passam para o README do plugin. (#2)

#### 1.0.0 (2026-09-29)

Primeira versão publicada do `git-workflow`, que nasce da divisão do plugin único em três (`git-workflow`, `dev-tools` e `knowledge-base`).

- **Atenção:** as skills passam a levar o nome do plugin à frente. Por exemplo, `/git-workflow:commit-push` em vez de `/ai-skills:<skill>`. O marketplace apontava para a raiz do repositório, o que o Claude Desktop não conseguia adicionar.
- **`commit-push`:** cria commits (e, se quiseres, faz push) seguindo uma estratégia de branches ao estilo GitFlow. Verifica se a mudança justifica subir a versão, escreve mensagens em Conventional Commits, mostra sempre as mensagens completas e espera a tua validação antes de fazer commit, e pergunta à parte antes do push.
- **`create-pr`:** abre um pull request para a branch atual. Lê primeiro o modelo de PR do repositório, preenche-o a partir da diferença real, por defeito em português, liga os registos de `docs/changes/` que a branch toca, mostra o título e o corpo completos e espera a tua validação antes de abrir o PR. Não faz commit nem push.

### dev-tools
#### 1.7.0 (2026-12-17)

O plugin passa a instalar-se também no Codex, no Cursor, no Antigravity e no Hermes, além do Claude Code.

##### Instalação

- **Instala-se no Codex, no Cursor, no Antigravity e no Hermes.** O plugin traz agora os manifestos que cada um destes agentes lê, sempre com a mesma versão do Claude Code. Os passos para cada agente estão no README da raiz. (#40)

##### Todas as skills

- **Funcionam fora do Claude Code.** No fim de cada skill há uma secção, *Other harnesses*, que diz que ferramenta usar em cada agente no lugar das do Claude Code: perguntas, subagentes, continuar um agente e chamar outra skill. No Claude Code nada muda. (#40)

#### 1.6.0 (2026-12-17)

Skill nova, `diagnose-session`, para perceber porque é que uma skill não arrancou ou se desviou numa sessão do Claude Code.

##### diagnose-session

- **Explica, com provas linha a linha, porque é que uma skill não arrancou, arrancou tarde ou saltou um passo.** Pergunta o que correu mal, encontra a sessão no disco e confirma-a contigo. Lê-a com um script que nunca estoura o contexto e compara cada pedido com as descrições das skills e cada passo com o `SKILL.md`. Mostra um relatório que fica guardado em `~/.syntraq/diagnose-session/`. Propõe o texto novo da skill e um caso de eval que reproduza o problema, mas não edita nada. (#39)

#### 1.5.1 (2026-12-13)

O `implement-change` deixa claro que a spec vem antes do código mesmo quando lhe pedes para saltar o plano.

##### implement-change

- **Escreve a spec primeiro, mesmo quando lhe dizes "escreve logo o código".** A regra já dizia que a pressa encurta o plano mas não o dispensa. Agora diz também que um pedido para saltar o plano não o dispensa, e que o código não aparece antes de a spec estar aprovada, nem como excerto no chat. (#38)

#### 1.5.0 (2026-12-12)

O `implement-change` passa a rever cada PR que implementa, a exigir provas de que a verificação foi mesmo corrida e a deixar escolher o modelo de IA dos agentes que implementam. O `create-agents-md` oferece agora duas secções novas para o `AGENTS.md`.

##### implement-change

- **Cada PR é revisto antes de ser dado como pronto.** A skill passa a rever o trabalho de cada agente com a `code-analyst`, contra a especificação, e devolve os problemas ao agente para os corrigir, em várias rondas. Antes, bastava a verificação falhar duas vezes para escalar. (#24)
- **O agente que implementa termina com um estado claro e nunca lança outros agentes.** Cada um acaba com `DONE`, `DONE_WITH_CONCERNS`, `NEEDS_CONTEXT` ou `BLOCKED`, para se saber logo se o trabalho ficou feito ou se há dúvidas. (#24)
- **Dar uma verificação como feita exige prova.** Afirmar que os testes passam só vale com uma corrida nova e com os números; num bugfix, o teste tem de falhar sem a correção. (#24)
- **A skill procura a causa de um bug antes de planear a correção.** Reproduz o erro, segue-o até à origem, compara com código que funciona e testa uma hipótese de cada vez; depois de três tentativas falhadas, questiona o desenho. (#24)
- **Quando há uma escolha a sério, a skill propõe duas ou três abordagens.** (#24)
- **Podes escolher o modelo dos agentes que implementam.** A skill usa o que pedires, depois a linha "Agent models (Claude Code)" do ficheiro de convenções do projeto e, por fim, o `sonnet`. O resumo e o relatório dizem qual foi usado, e uma especificação ambígua é corrigida em vez de ser relançada num modelo maior. (#24)
- **A revisão só olha para o que o agente alterou.** A skill regista, antes de delegar, o estado de cada ficheiro já alterado, para distinguir as edições do agente das que já lá estavam; as que já lá estavam são só reportadas. (#24)
- **Sem a `code-analyst` instalada, a revisão faz-se na mesma.** Um revisor novo, só de leitura, usa a especificação, e as rondas de correção usam o mesmo revisor da primeira. (#24)
- **A prova de que o teste falha sem a correção repete-se** quando uma ronda de revisão muda o teste ou a correção. (#24)

##### create-agents-md

- **Podes acrescentar ao `AGENTS.md` uma secção "How to work with me".** A skill pergunta se a queres e, nos repositórios que usam estas skills, se queres fixar os modelos dos agentes. (#24)
- **A linha dos modelos dos agentes é oferecida em qualquer pasta de registos.** Antes só aparecia quando os registos de mudanças estavam em `docs/changes/`. (#24)

##### write-tests

- **A skill segue as mesmas regras de prova.** Afirmar que os testes passam exige uma corrida nova, e um teste de bugfix tem de falhar sem a correção. (#24)

#### 1.4.0 (2026-11-29)

O `implement-change` passa a dividir as mudanças grandes em vários PRs pequenos, cada um com uma funcionalidade que se pode testar, e a exigir que a especificação seja explícita. O `create-agents-md` passa a incluir no `AGENTS.md` uma regra para o agente fazer perguntas de forma interativa.

##### implement-change

- **Uma mudança grande deixa de chegar como um único PR impossível de rever.** O plano de entrega é dividido em PRs de uma funcionalidade testável cada (cerca de 200 linhas a rever, com teto de 400), sem nunca deixar âmbito de fora por falta de espaço. (#22)
- **Os PRs independentes constroem-se ao mesmo tempo.** Cada um tem a sua própria cópia de trabalho, cortada da base atualizada; os PRs que dependem de outros esperam pelo merge. (#22)
- **Cada PR tem o seu `RESULT-PR<n>.md`.** Só o primeiro PR e o de fecho mexem no índice dos registos. (#22)
- **A especificação tem de dizer ficheiros, assinaturas, valores e testes antes de se implementar.** O agente que implementa pára em vez de inventar o que faltar. (#22)
- **Dá para continuar a vaga seguinte de uma especificação já aprovada.** (#22)
- **O índice de registos aponta sempre para a pasta certa.** A pasta do tipo de registo é a que contém a pasta da especificação, por isso a linha do índice nunca aponta para a própria especificação. (#22)
- **Os PRs já entregues são identificados pelos dados do PR.** A skill filtra os PRs integrados pela base planeada e usa os metadados do PR como fonte de verdade, porque o histórico de commits não prova que um PR foi entregue quando este é integrado com os commits fundidos num só. (#22)
- **A skill pergunta antes de criar as branches e cópias de trabalho de uma vaga posterior.** (#22)
- **Se o PR 1 ainda está aberto, a skill indica o caminho absoluto da especificação.** (#22)

##### create-agents-md

- **O `AGENTS.md` gerado diz ao agente para fazer as perguntas de forma interativa.** Os agentes faziam perguntas em texto corrido; o modelo traz agora uma secção "Asking the user" (toda a pergunta vai pela ferramenta de perguntas do cliente) e a skill mantém-na sempre. (#22)

#### 1.3.1 (2026-11-14)

O `implement-change` respeita as pastas onde o projeto já guarda os registos de mudanças, em vez de abrir uma `docs/changes/` paralela.

- **A skill usa as pastas de registos que o projeto já tem.** Se o repositório guarda os registos em `docs/features/`, `docs/bugfixes/` e semelhantes, o `implement-change` usa-as e segue os padrões de branches e de referências a issues do projeto. (#17)
- **O agente a quem a skill delega recebe a pasta certa.** Antes, só recebia o texto da Fase 3 em diante, por isso a regra "os registos existentes têm prioridade" não chegava a ele, e podia escrever o `RESULT.md` e a linha do índice numa árvore `docs/changes/` paralela. (#17)

#### 1.3.0 (2026-11-11)

O `implement-change` passa a perguntar se aceitas a especificação antes de escrever código, e entrega a implementação a um agente novo que recebe só a especificação aprovada.

##### implement-change

- **A skill pergunta se aceitas a especificação antes de qualquer código.** Depois de aceite, a implementação, a verificação e o `RESULT.md` passam para um agente novo que recebe apenas a especificação aprovada, e assim um plano que não se aguenta sozinho é apanhado logo. A skill confere depois o resultado no disco antes de reportar. (#7)
- **A verificação do que o agente fez ficou mais fiável.** A skill deixa de copiar o seu próprio parágrafo de delegação para o pedido ao agente, o `RESULT.md` e o índice deixam de contar como fora do âmbito, e o README e a árvore de ficheiros são comparados com o estado de antes de delegar. (#7)

#### 1.2.3 (2026-11-11)

As skills do dev-tools passam a aparecer completas no claude.ai.

- **As descrições das skills deixam de ser cortadas no claude.ai.** O claude.ai corta as descrições com mais de 1024 caracteres e retira os sinais `<` e `>`, por isso as skills carregadas perdiam os exemplos de pedidos que as ativam. As descrições da `clean-architecture`, do `create-agents-md`, do `create-readme`, do `implement-change` e do `write-tests` ficaram mais curtas, com as frases de ativação mantidas. (#6)

#### 1.2.2 (2026-10-17)

Chega a skill `create-agents-md`, para escrever o `AGENTS.md` de um repositório em conjunto contigo. O `create-readme` pergunta se queres um banner, e todo o markdown que as skills escrevem passa a ter um parágrafo por linha, sem quebras a meio.

##### create-agents-md

- **Escreve ou atualiza o `AGENTS.md` do repositório, a trabalhar contigo.** O `AGENTS.md` é o ficheiro de instruções que todos os agentes de código leem. A skill parte do que o `/init` gera e do que consegue provar no repositório (scripts, CI, histórico do git, padrões do código) e entrevista-te secção a secção sobre o que o código não diz, incluindo o fluxo de git, com uma recomendação entre GitFlow, GitHub flow ou commits diretos que a `commit-push` e a `create-pr` passam a seguir. (#2)
- **Só ficam as linhas sem as quais um agente se enganaria.** Admite `AGENTS.md` dentro de subprojetos. (#2)
- **O Claude Code passa a ler o ficheiro.** A skill acrescenta um `@AGENTS.md` ao `CLAUDE.md`, nunca mexe num bloco de knowledge base e mostra o ficheiro completo, ou a diferença, antes de escrever. (#2)
- **Não fica nenhum `CLAUDE.md` por aprovar.** A skill lê o que o `/init` gera e apaga-o logo, antes da entrevista, por isso uma execução rejeitada ou interrompida não deixa nada para trás. (#2)
- **O `AGENTS.md` regista o formato de commits que o repositório usa de facto.** Os Conventional Commits são só uma recomendação que podes recusar. (#2)

##### create-readme

- **A skill pergunta se o README deve abrir com um banner.** Podes dar a tua própria imagem, pedir um SVG desenhado pela skill (com versões clara e escura, mostradas para aprovares antes de usar) ou não ter banner. O banner fica por cima do título e adapta-se ao tema claro ou escuro. (#2)

##### implement-change

- **Passa a creditar [@michelgomessilva](https://github.com/michelgomessilva).** A skill ganhou uma secção de créditos. (#2)

##### Manutenção

- **O markdown das skills deixa de ter quebras a meio dos parágrafos.** Cada parágrafo, ponto de lista ou linha de tabela fica numa só linha, e o guia de estilo do `create-readme` deixa de pedir quebras às ~110 colunas. O `create-readme`, o `create-agents-md` e o `implement-change` passam a dizer esta regra. (#2)
- **Cada plugin tem o seu próprio README.** O README da raiz fica com o essencial, e as descrições completas das skills do dev-tools passam para o README do plugin. (#2)

#### 1.0.0 (2026-09-29)

Primeira versão publicada do `dev-tools`, que nasce da divisão do plugin único em três (`git-workflow`, `dev-tools` e `knowledge-base`).

- **Atenção:** as skills passam a levar o nome do plugin à frente. Por exemplo, `/git-workflow:commit-push` em vez de `/ai-skills:<skill>`. O marketplace apontava para a raiz do repositório, o que o Claude Desktop não conseguia adicionar.
- **`clean-architecture`:** cria um projeto novo com a estrutura de Clean Architecture (Domain, Application, Infrastructure, Api e, se for preciso, CrossCutting), ou audita e reorganiza um projeto existente, em qualquer stack. Pergunta primeiro as decisões estruturais e só mexe nos ficheiros depois de aprovares o plano.
- **`create-readme`:** escreve ou reescreve o `README.md` de um projeto a partir do modelo da casa, adaptado ao tipo de projeto. Investiga o repositório primeiro, só documenta o que os ficheiros provam e mostra o rascunho completo antes de escrever.
- **`implement-change`:** implementa uma feature, um bugfix ou um hotfix de ponta a ponta e deixa o registo escrito. Aceita o pedido em qualquer formato, investiga, escreve o plano antes de tocar em código, espera a tua aprovação, implementa, corre a verificação do próprio projeto e fecha com um `RESULT.md` que diz o que realmente aconteceu.
- **`write-tests`:** escreve testes unitários e de integração em qualquer linguagem. Pergunta primeiro o que testar e a que nível, deteta o que o projeto já usa, escreve o mínimo de testes que prova o comportamento e corre-os para provar que passam.

### project-docs
#### 1.1.0 (2026-12-17)

O plugin passa a instalar-se também no Codex, no Cursor, no Antigravity e no Hermes, além do Claude Code.

##### Instalação

- **Instala-se no Codex, no Cursor, no Antigravity e no Hermes.** O plugin traz agora os manifestos que cada um destes agentes lê, sempre com a mesma versão do Claude Code. Os passos para cada agente estão no README da raiz. (#40)

##### Todas as skills

- **Funcionam fora do Claude Code.** No fim de cada skill há uma secção, *Other harnesses*, que diz que ferramenta usar em cada agente no lugar das do Claude Code: perguntas, subagentes, continuar um agente e chamar outra skill. No Claude Code nada muda. (#40)

#### 1.0.1 (2026-12-12)

Pequena correção: a descrição da skill `docs-tree` fica dentro do limite de 1024 caracteres.

- **A descrição da `docs-tree` deixa de ser cortada.** Fica abaixo dos 1024 caracteres, o limite que o claude.ai aceita. (#25)

#### 1.0.0 (2026-11-14)

Primeira versão publicada do `project-docs`, com três skills para a documentação técnica de um projeto: criá-la a partir do código, mantê-la em dia e registar as decisões de arquitetura.

- **`docs-tree`:** gera a árvore de documentação técnica persistente do projeto a partir do próprio código: arquitetura (diagramas, decisões, fluxo de dados), especificação técnica, desenvolvimento e operação, com o índice e o histórico de alterações. A árvore é uma ilustração, sem prefixos numéricos, e nunca substitui uma árvore que já exista. Espera a tua aprovação antes de escrever e guarda o registo de factos fora do repositório. (#18)
- **`update-docs`:** põe a documentação em dia depois de uma mudança, atualizando só as secções que a mudança tocou, a partir de um módulo ou de uma funcionalidade que indiques ou da diferença da branch atual. Conta também o trabalho ainda por guardar no git e deixa de se contradizer nas diferenças só de testes. (#18)
- **`create-adr`:** cria um registo de decisão de arquitetura (ADR) na pasta de ADRs do próprio repositório, numerado a seguir aos existentes e acrescentado ao índice. Segue o nome dos ficheiros, os estados e o formato do índice que o repositório já usa, e ignora as pastas de knowledge base ao procurar ADRs. (#18)

### knowledge-base
#### 2.5.0 (2026-12-17)

O plugin passa a instalar-se também no Codex, no Cursor, no Antigravity e no Hermes, além do Claude Code.

##### Instalação

- **Instala-se no Codex, no Cursor, no Antigravity e no Hermes.** O plugin traz agora os manifestos que cada um destes agentes lê, sempre com a mesma versão do Claude Code. Os passos para cada agente estão no README da raiz. (#40)

##### Todas as skills

- **Funcionam fora do Claude Code.** No fim de cada skill há uma secção, *Other harnesses*, que diz que ferramenta usar em cada agente no lugar das do Claude Code: perguntas, subagentes, continuar um agente e chamar outra skill. No Claude Code nada muda. (#40)

#### 2.4.3 (2026-12-13)

A skill `dashboard` volta a ser reconhecida: o Claude Code já lê a sua descrição e chama-a quando pedes o dashboard.

- **A skill `dashboard` carrega outra vez com o nome e a descrição.** Um `: ` no meio da descrição partia o cabeçalho da skill, e o Claude Code carregava-a sem nenhum dos seus campos, por isso não a chamava sozinho quando pedias o dashboard. A descrição está agora entre aspas.

#### 2.4.2 (2026-12-01)

A ligação do dashboard à pasta da KB deixa de falhar em silêncio: quando algo corre mal, a página diz o que aconteceu e o que fazer.

- **O botão que liga o dashboard à pasta da KB mostra sempre os erros.** Antes, cancelar o segundo pedido de permissão do navegador não dava qualquer aviso, e um problema a guardar a pasta impedia a contagem do `raw/`. A página pede agora só acesso de leitura, mantém a pasta durante a visita mesmo quando o navegador não a consegue memorizar, mostra o erro durante uns segundos e diz qual foi a pasta escolhida quando é a errada. (#23)
- **O aviso de contagem desatualizada diz como o limpar.** (#23)
- **A skill explica o passo da junção do `raw/` e porque é que o navegador volta a pedir permissão em cada visita.** Quando o navegador não guarda a pasta, a contagem só volta depois de escolheres a pasta outra vez, e a skill passa a dizê-lo. (#23)

#### 2.4.1 (2026-11-19)

A página de Outputs do dashboard fica mais arrumada: o que vem de áreas arquivadas fica recolhido, e as linhas de material já não se desfazem quando o tipo tem um nome comprido.

- **Os outputs das áreas arquivadas ficam num grupo "Arquivo", fechado por defeito, no fim da página de Outputs.** Antes apareciam misturados com o trabalho atual. O grupo abre sozinho quando pesquisas ou filtras por uma área arquivada. (#21)
- **As linhas de material com um tipo comprido passam a ser legíveis.** O título ficava com tão pouca largura que se partia letra a letra. A etiqueta do tipo tem agora um limite, as linhas podem quebrar e o título passa para a linha seguinte quando não cabe. (#21)
- **A skill e o README descrevem o grupo "Arquivo".** (#21)

#### 2.4.0 (2026-11-19)

O dashboard separa os trabalhos a entregar dos exames: um relatório ou um projeto com data de entrega deixa de ser tratado como se fosse um exame.

- **As entregas de trabalhos aparecem à parte dos exames.** Antes, uma área de projeto pedia a data do exame e propunha mapear exames antigos. Cada entrega tem agora um título e uma ou mais datas (marcos), pode pertencer a uma área e indicar uma pasta, e aparece numa secção própria na visão geral e na página da área. (#20)
- **O primeiro cartão passa a ser o "próximo evento".** É o mais próximo entre o próximo exame e a próxima entrega, e o contador do menu usa a próxima entrega quando não há exames. Quando uma entrega está a menos de 14 dias, o dashboard propõe preparar essa entrega. (#20)
- **As áreas sem exames deixam de pedir a data do exame.** Uma área marcada como `no_exams` salta o cartão da data do exame e os passos de exames, pede as datas das entregas e deixa de assumir a nota de aprovação de 9,5. O mesmo vale para as áreas sem dados de estudo. (#20)
- **A skill e o README descrevem as entregas e as áreas sem exames.** O README mostra também capturas de ecrã atualizadas, com o mapa de ritmo que ocupa o cartão todo, o cartão do próximo evento, a secção das entregas e a nota de aprovação com as regras do exame. (#20)

#### 2.3.3 (2026-11-19)

O cartão de saúde da wiki passa a contar tudo o que está em falta, e o `wiki-lint` deixa de confundir uma fonte que mudou de nome com uma fonte que foi apagada.

##### wiki-lint

- **O `wiki-lint` distingue uma fonte renomeada de uma fonte removida.** Antes, uma linha do manifesto cujo ficheiro tinha saído do `raw/` aparecia só como "em falta". Agora procura primeiro um ficheiro com o mesmo nome e, se o encontra, propõe apontar a linha para o novo sítio. Quando a fonte foi mesmo removida, lista os artigos que a citam e oferece-se para apagar só a linha ou para correr a remoção do `compile-wiki`. Pára se o `raw/` parecer desmontado. (#19)

##### dashboard

- **O cartão de saúde da wiki mostra as notas da caixa de entrada dentro do cartão.** A marca de "tudo bem" ocupava o cartão inteiro e empurrava as notas para fora. (#19)
- **O cartão deixa de dizer que está tudo bem quando o manifesto tem linhas sem ficheiro.** As fontes que saíram do `raw/` mas continuam no manifesto passam a contar na saúde da wiki. (#19)

#### 2.3.2 (2026-11-12)

O dashboard deixa de perguntar a nota de aprovação de cada UC.

- **A nota de aprovação é 9,5 em 20, por defeito.** O dashboard pedia-a em todas as UC, mas a nota de aprovação é igual; só o mínimo para o exame isolado pode variar. O cartão "nota de aprovação não definida" desapareceu, a etiqueta passa a "nota de aprovação" e o mínimo do exame, definido em `pass_rules`, aparece ao lado, como "Regras". Se uma UC tiver a sua própria nota de aprovação, é essa que vale. (#14)

#### 2.3.1 (2026-11-12)

As fontes deixam de aparecer como pendentes por engano, e o dashboard ajusta o seu aspeto ao conteúdo.

##### compile-wiki

- **O manifesto das fontes tem uma linha por ficheiro do `raw/`, com o caminho completo.** O `compile-wiki` aceitava linhas com vários ficheiros ou padrões, mas o dashboard só reconhecia as fontes pelo caminho completo, por isso os restantes ficheiros contavam como pendentes. As regras do `compile-wiki`, o modelo do `sources.md` e o `wiki-lint` dizem agora todos o mesmo. As linhas antigas continuam a ser contadas bem, e o `wiki-lint` assinala-as como um problema de formato, mas verifica na mesma os caminhos que elas indicam. (#13)

##### dashboard

- **Uma linha do manifesto com um padrão (como `*.pdf`) só marca ficheiros da pasta dessa linha.** Antes, o padrão apanhava os PDF de todas as pastas de todas as UC e marcava-os como compilados. (#13)
- **O mapa de ritmo ocupa o cartão todo.** Antes tinha células de tamanho fixo encostadas à esquerda e deixava a maior parte de um cartão largo vazia. Agora mede o cartão, mostra tantas semanas quantas cabem e ajusta-se quando mudas o tamanho da janela. (#13)
- **Os cartões de exames partilham a linha quando são poucos.** Os cartões de itens em falta ganham um fundo com cor, e uma wiki saudável mostra uma marca de verificação grande e animada em vez de uma etiqueta pequena. (#13)

#### 2.3.0 (2026-11-12)

Chega a skill `dashboard`: um `dashboard.html` na raiz da KB, que se abre com um duplo clique, funciona sem internet e mostra como vai o estudo.

##### dashboard

- **A KB de investigação ganha um `dashboard.html`.** A página abre com um duplo clique, funciona offline, tem o aspeto do Syntraq e menus: visão geral, uma página por UC, fontes, wiki, outputs e atividade. (#10)
- **O dashboard conta tudo a partir dos ficheiros da KB.** Compara o `raw/` com o `sources.md`, vê a saúde da wiki, a caixa de entrada de notas, os outputs, os planos riscados e as notas. A skill só decide o que significa cada pasta, regista-o nas definições do dashboard e não faz perguntas. (#10)
- **O dashboard mantém-se atualizado sozinho.** O `compile-wiki`, o `wiki-lint`, o `capture-note` e o `adr-new` registam o que fizeram, e a página reflete-o sem voltares a correr a skill. (#10)
- **No Chrome ou no Edge, a página liga-se à pasta da KB.** Conta o `raw/` ao vivo e guarda o tema nas definições. O README do plugin mostra capturas de ecrã de uma KB de demonstração com dados fictícios. (#10)
- **Uma KB sem exames, planos ou material de estudo deixa de mostrar as partes de estudo.** Antes, qualquer output contava como material de estudo e uma KB só com temas e fontes mostrava "Próximo exame: sem data" e chamava "cursos" às áreas. Agora o dashboard só trata a KB como de estudo quando há exames, planos, temas, tentativas ou material de estudo, e o menu passa a dizer "Áreas". Corrige também o singular em alguns próximos passos. (#10)
- **O dashboard aguenta melhor pastas ligadas e execuções em simultâneo.** Ignora ciclos de ligações entre pastas, escreve os dados de forma a que a página nunca leia um ficheiro a meio, e duas execuções de uma skill no mesmo segundo já não colidem. A página recalcula o dia de hoje a cada atualização, e um separador deixado aberto depois da meia-noite continua certo. (#10)
- **Os nomes das UC nos planos casam só com palavras inteiras.** Por exemplo, "SO" já não casa com "resolver". As regras de aprovação aparecem antes da primeira tentativa, e as UC arquivadas continuam acessíveis na navegação compacta. (#10)

##### compile-wiki

- **O `compile-wiki` regista a hora da compilação, ao minuto, no `sources.md`.** A coluna "Last compiled" passa a ter o formato `AAAA-MM-DDTHH:MM`, para que uma fonte editada mais tarde no mesmo dia apareça como alterada. As linhas antigas, só com a data, continuam a ser comparadas por dia e ganham a hora na próxima compilação. O dashboard lê os dois formatos. (#10)

#### 2.2.0 (2026-11-11)

A KB deixa de impor pastas de outputs com nomes fixos e acompanha as reorganizações que fazes no `raw/`.

##### compile-wiki

- **O `compile-wiki` acompanha uma reorganização do `raw/`.** Distingue um ficheiro que mudou de sítio de um ficheiro apagado e, depois de confirmares, move em conjunto as áreas da `wiki/`, das `notes/` e dos `outputs/`, corrigindo os links, o manifesto e os índices. (#9)

##### knowledge-base

- **As pastas de finalidade dos `outputs/` deixam de ter nomes fixos.** Os nomes fixos para estudo, entregas e respostas já não vêm impostos: cada skill cria a sua pasta, na língua da KB, e regista-a no `outputs/README.md`. (#9)

##### wiki-lint

- **O `wiki-lint` assinala as áreas que já não correspondem ao `raw/`.** Um sinal de que o `raw/` foi reorganizado, a resolver com o `compile-wiki`. (#9)

#### 2.1.4 (2026-10-30)

O código que guardas no `raw/` deixa de ser resumido na wiki como se fosse uma fonte.

##### compile-wiki

- **O código no `raw/` é tratado como referência, não como fonte a compilar.** Num KB de investigação, um repositório clonado, scripts ou uma pasta de projeto no `raw/` apareciam como fontes pendentes e eram resumidos na wiki. O `compile-wiki` salta agora esse código e deixa-o fora do `wiki/sources.md`, mas continua a poder citar um excerto no artigo do conceito que ele ilustra. A regra está também nos modelos que a KB nova recebe, para que as sessões de perguntas e respostas a sigam. O modo code não muda. (#5)

##### Manutenção

- O plugin ganha um README próprio, com a descrição de cada skill em secções que se abrem, e o README diz agora que o `raw/` só existe no modo research e que o modo code é alimentado pelas notas e pelo histórico git do repositório. (#5)

#### 2.1.3 (2026-10-17)

O `wiki-lint` verifica melhor os outputs e as fontes, e todo o markdown que as skills escrevem deixa de ter quebras de linha a meio dos parágrafos.

##### wiki-lint

- **O `wiki-lint` valida os estados dos outputs pelos que o `outputs/README.md` indica, na língua da KB.** Antes usava uma lista fixa. (#1)
- **Uma pasta indexada como um todo conta como uma só entrada.** O trabalho em `work/<nome>/`, cada peça de material de estudo e a pasta de progresso já não são assinalados como ficheiros sem índice. (#1)
- **O `wiki-lint` ignora texto com ar de link dentro de código.** Verifica cada caminho, pasta ou padrão de uma linha do `sources.md` (um padrão só falha quando não encontra nada, e as vírgulas dentro de nomes mantêm-se), e as linhas que não consegue ler aparecem como "não verificadas" e não como "em falta". (#1)

##### adr-new

- **O `adr-new` escreve os títulos do ADR na língua da KB.** (#1)

##### compile-wiki

- **O `compile-wiki` põe um artigo novo na área da wiki que corresponde ao sítio da fonte no `raw/`.** Pergunta quando isso não é claro. (#1)
- **O markdown deixa de levar quebras de linha a meio do parágrafo.** O `compile-wiki`, o `capture-note` e o `adr-new` escrevem um parágrafo por linha, e o mesmo vale para o guia da KB e os restantes modelos. Os blocos de código e as tabelas mantêm as suas quebras. (#1)

##### knowledge-base

- **O material de estudo para imprimir pode conter a matéria.** O material de estudo existe para ser impresso e estudado, por isso a regra de que os outputs não repetem a wiki não se aplica a ele. É sempre derivado da wiki e nunca é promovido para dentro dela por inteiro, e o `wiki-lint` deixa de o assinalar como duplicação. (#1)
- **Cada peça de material de estudo fica na sua pasta, com o nome do âmbito e sem data.** A pasta guarda a versão mais recente, e o número da versão e a data vêm impressos no documento. (#1)

#### 2.0.0 (2026-10-16)

A KB de investigação passa a ter a wiki como única fonte de verdade: as notas funcionam como caixa de entrada, os outputs dividem-se por finalidade e nada assume que a pasta usa git.

**Atenção:** o `compile-wiki` só lê agora as notas pendentes do nível de topo de `notes/` e move as compiladas para subpastas, e o formato de `outputs/` mudou. As KB que já tens têm de ser migradas.

##### knowledge-base

- **As notas pendentes ficam à vista numa caixa de entrada.** As notas por compilar ficam no topo de `notes/` e cada uma passa para `notes/<área>/` (ou `notes/compiled/`) depois de compilada, citada pelo caminho do arquivo.
- **Há dois tipos de nota novos.** A decisão (usada pelo `adr-new`) e a mensagem, para o que um professor, um perito ou um colega disse, com o autor indicado em `from:`.
- **Os outputs dividem-se por finalidade.** Em `outputs/<área>/` há pastas para estudo, entregas, respostas e trabalho versionado, em pastas `vN/` com um histórico no README. O índice tem uma linha curta por output, e a origem de cada um passa para o cabeçalho do próprio ficheiro.
- **Os outputs ligam à wiki em vez de a repetir.** Promover um output para a wiki acrescenta só o que é novo.
- **O `raw/` deixa de ter regras de estrutura ou de nomes.**
- **Nada assume que a pasta é um repositório git.** Não há `.gitignore` automático, e o modo research nunca mexe no git.
- **Todos os modelos que a skill copia são escritos na língua da KB.**

##### compile-wiki

- **O `compile-wiki` lê só as notas pendentes do topo de `notes/` e arruma as compiladas.** Cada nota compilada passa para a sua subpasta e a wiki cita-a pelo caminho do arquivo.

##### wiki-lint

- **O `wiki-lint` assinala duplicação entre `outputs/` e a wiki, notas fora do sítio e outputs fora da estrutura.**

##### resume

- **O `resume` lê a caixa de entrada.** Conta só as notas pendentes do topo de `notes/`, mostra as notas do tipo pergunta como perguntas em aberto e as do tipo mensagem como respostas ainda por incorporar, e usa as subpastas como arquivo para o contexto recente.

#### 1.3.0 (2026-10-03)

O `AGENTS.md` da KB manda a IA não partir o markdown em linhas curtas.

- **O `AGENTS.md` gerado tem uma regra "Writing markdown".** Pede um parágrafo ou um item de lista por linha, sem quebras manuais aos 80 ou 100 caracteres: o editor ou o visualizador ajusta a largura, e as quebras manuais só enchem as diferenças de ruído e estragam o aspeto noutros ecrãs. Os próprios modelos de `AGENTS.md` passam a estar escritos sem quebras.

#### 1.2.0 (2026-10-01)

Os `outputs/` da KB passam a estar arrumados por área e com um índice.

##### knowledge-base

- **Os `outputs/` seguem as áreas que a wiki já usa.** Antes era uma pasta onde tudo se despejava. Agora há um segundo nível quando a `wiki/` ou o `raw/` têm subdivisões (um desafio, por exemplo), e os conjuntos de ficheiros relacionados (um script, um diagrama e os dados) ficam juntos numa pasta própria.
- **Cada output tem uma linha numa tabela do `outputs/README.md`.** Diz o tipo, o objetivo, em que se baseia e se foi promovido para a wiki.
- **A estrutura não é fixa.** Antes de acrescentar o que quer que seja, a IA olha para a organização atual e, quando fica ambígua, reorganiza e atualiza a tabela.

##### wiki-lint

- **O `wiki-lint` assinala outputs sem linha na tabela, linhas desatualizadas e pastas ambíguas.**

#### 1.1.0 (2026-10-01)

A KB nova passa a trazer um `AGENTS.md`, para que qualquer IA responda a partir da wiki.

- **A skill `knowledge-base` escreve também um `AGENTS.md`.** O `KB_GUIDE.md` só ajuda uma IA que já sabe que a KB existe; o `AGENTS.md` é o ficheiro de instruções que as várias ferramentas leem (o Claude Code usa-o quando não há `CLAUDE.md`). Diz à IA para partir da `wiki/` e só abrir o `raw/` (ou, no modo code, o código, as notas e o git) quando precisa da formulação exata, de números ou de imagens, e para não inventar: quando a KB não tem resposta, pode pesquisar online ou responder com conhecimento geral, mas tem de dizer que não se baseia nas fontes.
- **O `AGENTS.md` nunca substitui um que já exista.** O bloco fica entre marcadores `kb:start` e `kb:end`. Se o repositório tem um `CLAUDE.md`, a skill oferece-se para lhe acrescentar uma linha `@AGENTS.md`, para que o Claude Code o continue a ler.

#### 1.0.0 (2026-09-29)

Primeira versão publicada do `knowledge-base`: o plugin passa a existir à parte, com as skills que montam e mantêm uma knowledge base pessoal, escrita pela IA em markdown para ler no Obsidian.

**Atenção:** as skills passam a ter o nome do plugin à frente, por exemplo `/knowledge-base:compile-wiki`, em vez de `/ai-skills:<skill>`.

##### knowledge-base

- **Cria a estrutura de uma knowledge base pessoal.** Há dois modos: research, no estilo Karpathy, com fontes em `raw/` e uma wiki compilada, e code, mais leve, com uma `wiki/` alimentada por notas e pelo histórico git de um repositório. Pode ligar-se a um vault geral partilhado.

##### compile-wiki

- **Compila e atualiza a `wiki/`.** No modo research resume as fontes em artigos por conceito; no modo code junta as notas, os commits, as issues e os pull requests em artigos de decisão e de subsistema, e regenera sempre a `wiki/Estrutura.md` com a estrutura do projeto e o modelo de domínio. Liga os artigos entre si e mantém o `wiki/index.md` atual.

##### capture-note

- **Grava uma nota solta, depressa.** Escreves o pensamento agora, com o cabeçalho certo, e o `compile-wiki` organiza-o depois.

##### adr-new

- **Cria um registo de decisão de arquitetura (ADR).** Segue a forma Contexto, Decisão e Consequências, numa nota pronta para o `compile-wiki` a juntar à wiki.

##### resume

- **Dá um resumo para retomar um projeto parado.** Mostra a estrutura atual, as notas e decisões recentes e a atividade recente no git, incluindo as alterações por gravar. Só lê, nunca altera a KB nem o repositório.

##### wiki-lint

- **Verifica a saúde da wiki.** Procura links partidos, artigos fora do `wiki/index.md`, referências a ficheiros ou decisões que já não existem e entradas do manifesto sem ficheiro. Mostra o que encontrou e pergunta antes de corrigir.

### study
#### 1.4.0 (2026-12-17)

O plugin passa a instalar-se também no Codex, no Cursor, no Antigravity e no Hermes, além do Claude Code.

##### Instalação

- **Instala-se no Codex, no Cursor, no Antigravity e no Hermes.** O plugin traz agora os manifestos que cada um destes agentes lê, sempre com a mesma versão do Claude Code. Os passos para cada agente estão no README da raiz. (#40)

##### Todas as skills

- **Funcionam fora do Claude Code.** No fim de cada skill há uma secção, *Other harnesses*, que diz que ferramenta usar em cada agente no lugar das do Claude Code: perguntas, subagentes, continuar um agente e chamar outra skill. No Claude Code nada muda. (#40)

#### 1.3.5 (2026-12-12)

O `coverage-check` passa a usar por defeito um modelo mais económico nas verificações.

- **O `coverage-check` corre agora os seus verificadores com o Sonnet por defeito.** Estes verificadores só leem o documento e dizem o que falta, por isso um modelo mais barato chega e depende menos do que já sabe de cor. As novas verificações usam o mesmo modelo, e o preenchimento das lacunas continua na tua sessão. (#24)

#### 1.3.4 (2026-11-19)

As datas de entrega de trabalhos deixam de ser registadas como exames.

- **O `study-plan` e o `exam-map` já não gravam a data de um projeto como se fosse uma época de exame.** O plano de estudo e o mapa de exames escreviam datas nos exames da cadeira, por isso a entrega de um trabalho podia aparecer como exame. As entregas vão agora para o ficheiro de entregas da base de conhecimento, e nas áreas marcadas como sem exames não se grava nada de exames nem se aplica a nota mínima de 9,5 por defeito. (#20)

#### 1.3.3 (2026-11-12)

A nota mínima de aprovação passa a estar explicada: 9,5 valores, numa escala de 0 a 20, salvo indicação em contrário.

- **O `exam-map` só regista uma nota de aprovação diferente quando as regras da cadeira a indicam.** Sem essa indicação, vale a nota por defeito de 9,5, e uma nota mínima só no exame fica registada à parte. (#14)

#### 1.3.2 (2026-11-12)

O `exam-map` passa a dizer como escrever a coluna da fonte na lista de fontes.

- **O `exam-map` escreve agora uma linha por ficheiro de `raw/`, com o caminho completo.** Antes, nem o modelo da lista de fontes nem o `exam-map` diziam como preencher essa coluna, e a regra do `compile-wiki` não era seguida de forma igual nas três. (#13)

#### 1.3.1 (2026-11-12)

As descrições de duas skills passam a caber no limite do claude.ai.

- **As descrições do `exam-sheet` e do `study-summary` já não são cortadas no claude.ai.** O claude.ai corta qualquer descrição com mais de 1024 caracteres, e o validador do marketplace avisa nesse caso. (#12)

#### 1.3.0 (2026-11-12)

As skills de estudo passam a alimentar o dashboard da base de conhecimento, para a página de cada cadeira mostrar datas de exame, prioridades e notas sem teres de o reconstruir à mão.

##### exam-map

- **O `exam-map` regista as datas dos exames e, quando as regras da cadeira o dizem, a escala, a nota mínima e as regras de aprovação.** Quando a base de conhecimento tem um dashboard, a skill regista cada execução e mantém atualizado um pequeno ficheiro por cadeira. A nota de aprovação nunca é assumida: um mínimo só num componente fica nas regras de aprovação, não na nota de aprovação. (#10)

##### correct-attempt

- **O `correct-attempt` mantém o dashboard em dia com o teu progresso.** Cada correção atualiza o registo de progresso da cadeira, e a página dessa cadeira mostra os temas, os estados e as notas. (#10)

##### quiz

- **O `quiz` mantém o dashboard em dia com o teu progresso.** Cada sessão atualiza o registo de progresso da cadeira, tal como as correções. (#10)

##### study-plan

- **O `study-plan` envia as datas do plano para o dashboard e junta o plano às definições do dashboard.** Ao atualizar um plano, só substitui as datas que ele próprio tinha escrito e as épocas que volta a datar. Mantém as datas de outros planos e as que tu indicaste. (#10)

##### Manutenção

- **Uma correção que dás explicitamente prevalece.** Se disseres que o exame mudou para dia 20, essa data substitui a que tinhas dado antes. Um valor dado por ti continua a nunca ser trocado por algo que uma skill encontrou ou deduziu. (#10)

#### 1.2.0 (2026-11-11)

Três skills novas, `teach`, `exam-sheet` e `coverage-check`, e um `study-summary` que acaba a confirmar que o resumo chega para os exames.

##### teach

- **O `teach` explica um tema no chat como o professor da cadeira.** Dá a matéria em pequenos blocos, com uma pergunta de verificação a seguir a cada um. (#9)

##### exam-sheet

- **O `exam-sheet` escreve uma folha de consulta densa, a duas colunas e em letra pequena.** Tem um número de páginas definido e mostra uma amostra do aspeto final antes de escrever. (#9)

##### coverage-check

- **O `coverage-check` verifica se um documento chega para responder aos exames antigos.** Um agente que não viu mais nada tenta os exames usando só o documento, e as lacunas que encontra são preenchidas a partir da base de conhecimento. (#9)

##### study-summary

- **O resumo deixa de trazer as fontes e termina agora com o `coverage-check`.** O documento fica mais limpo para imprimir e é testado contra os exames antes de ser entregue. (#9)

##### Manutenção

- **O gerador de Word e PDF aceita um novo formato de folha (`layout: sheet`)**, com colunas, tamanho de letra, margens e orientação à escolha, sem capa nem índice. (#9)
- **As skills de estudo encontram a pasta de estudo através de uma regra partilhada**, em vez de um nome fixo. (#9)

#### 1.1.1 (2026-11-11)

A descrição do `study-plan` fica mais curta, para caber no limite do claude.ai.

- **A descrição do `study-plan` já não é cortada no claude.ai.** Esse site corta as descrições com mais de 1024 caracteres e retira os sinais `<` e `>`, e as skills carregadas perdiam os exemplos de frases que as ativam. A descrição ficou abaixo de 950 caracteres e mantém as frases de ativação. (#6)

#### 1.1.0 (2026-10-23)

O `study-summary` entrega agora o resumo limpo em Word e PDF, com figuras e diagramas, e o `study-plan` deixa-te escolher para onde vai o plano.

##### study-summary

- **O resumo traz só a matéria, e a informação sobre exames passa para um mapeamento à parte.** Os pesos, o "sai em X de N exames", as caixas de exame e a autoavaliação enchiam o documento. Ficam num ficheiro markdown que liga cada tema às perguntas reais e à sua secção no resumo. O resumo é entregue só em `.docx` e `.pdf`, e sem o pandoc só se produz o mapeamento. (#4)
- **O resumo pode ter gráficos e diagramas.** Os blocos Mermaid são desenhados e metidos como figuras, com a largura escolhida automaticamente para se lerem bem, e a skill recorta figuras dos PDF de `raw/`. As tabelas ficam centradas, com grelha, cabeçalho a cores e linhas alternadas. (#4)
- **Um resumo novo só aparece depois de o Word e o PDF terem sido bem gerados.** Se a geração falhar, nunca fica um mapeamento novo ao lado de um resumo antigo, e um diagrama que bloqueie deixa de prender a geração mais de dois minutos. (#4)

##### study-plan

- **O `study-plan` pergunta sempre onde queres o plano:** no calendário, num ficheiro `.ics` ou em lado nenhum, e não cria nada sem um sim. (#4)
- **Podes pôr o plano numa página do Notion.** A skill segue as instruções da página-mãe, lembra-se dela no `KB_GUIDE.md` e todas as tarefas são caixas de seleção, no markdown e no Notion. (#4)
- **Dizes o que não fizeste ou o que fizeste a mais e o plano reajusta-se.** O modo de atualização junta o que marcaste no markdown e no Notion, passa o trabalho para dias livres, mostra as mudanças e escreve a versão seguinte. (#4)

#### 1.0.2 (2026-10-18)

Correções ao `correct-attempt`, ao `study-summary` e ao `study-plan`.

##### correct-attempt

- **A correção fica só em markdown e já não duplica os teus originais.** O ficheiro é copiado para junto da correção apenas quando a base de conhecimento ainda não o tem. Se já existir, a correção aponta para ele. (#3)
- **A correção lê-se bem no Obsidian.** Os avisos aparecem como caixas de aviso do Obsidian, em vez de texto em bruto. (#3)

##### study-summary

- **O resumo vai buscar a `raw/` o que falta na wiki**, incluindo o que as perguntas dos exames pedem, e só diz que falta algo quando nem a `raw/` o tem. As observações sobre o próprio documento (lacunas, desacordos entre fontes, de onde veio uma pergunta) vão para uma caixa de nota, e não no texto corrido. (#3)
- **Em Word e PDF, cada secção principal começa numa página nova e nada é cortado a meio da página.** Parágrafos, blocos de código, caixas e tabelas curtas ficam inteiros. As tabelas maiores quebram entre linhas e repetem o cabeçalho. (#3)

##### study-plan

- **O `study-plan` pergunta como estudas** (mais leitura ou exercícios, por que ordem, como são as sessões, como revês), em vez de assumir uma forma, e guarda a resposta para os replaneamentos. Os exames antigos ficam agendados do mais velho para o mais recente, e o plano fica só em markdown. (#3)

#### 1.0.1 (2026-10-17)

Primeira versão publicada do plugin `study`: oito skills de estudo que trabalham sobre a tua base de conhecimento, com a matéria em `wiki/` e os exames e fichas em `raw/`.

##### exam-map

- **O `exam-map` transforma os exames antigos da cadeira em conhecimento na wiki.** Encontra exames, testes e soluções em `raw/` sem exigir uma estrutura, e na primeira vez pede-te que confirmes a lista. Classifica cada pergunta pelos temas da wiki e escreve um artigo de exames (formato, peso de cada tema, ranking, tendências, tipos de pergunta, repetições, estilo do professor, prioridades) mais um catálogo de perguntas. Corre só sobre os exames novos. Quando o texto extraído e a imagem da página discordam num símbolo ou número, vale a imagem. Dois exames do mesmo tipo no mesmo ano letivo ficam com uma letra a seguir ao ano, sem mudar os identificadores já atribuídos. (#1)

##### study-summary

- **O `study-summary` escreve resumos completos e imprimíveis de uma cadeira, de um bloco ou de alguns temas.** Cada tema ocupa espaço em proporção ao seu peso nos exames, com exemplos resolvidos e erros comuns. Mostra o esquema para aprovares, e o gerador cria Word e PDF, com equações, código realçado, índice e caixas. Os resumos têm uma só pasta por âmbito, sem data no nome, e a versão e a data estão na capa e em cada rodapé. Pergunta antes de instalar o pandoc, se faltar. (#1)
- **O Word e o PDF saem mais leves e com as caixas bem formatadas.** Listas dentro das caixas mantêm o sombreado, as secções não obrigam a páginas meio vazias, e o PDF de um resumo passou de 4,4 MB para 0,45 MB ao trocar os emojis por símbolos simples. (#1)

##### mock-exam

- **O `mock-exam` cria simulados que imitam os exames reais da cadeira.** Segue o formato, a duração, as cotações e o estilo do professor, com temas escolhidos pelo peso e pela tendência, e perguntas a que se responde só com a base de conhecimento. Podem ser perguntas novas, variantes das reais ou uma compilação de perguntas antigas, nunca cópias disfarçadas. Mostra o plano do exame para aprovares. O enunciado não dá pistas, e as soluções trazem respostas modelo, critérios, erros que fazem perder pontos e a base de cada pergunta. Cálculos e código são verificados a correr, e o resto fica marcado como não verificado. (#1)

##### solve-exam

- **O `solve-exam` resolve um exame, uma ficha ou uma pergunta como a cadeira o faria.** Usa os métodos, a notação e o nível da cadeira, e cita a fonte de cada resposta. Para cada pergunta diz o que escrever no exame, no tamanho certo para as cotações e o tempo, com o raciocínio passo a passo e o que provavelmente dá pontos. Segue a resolução oficial quando está em `raw/` e diz onde discorda, e assinala o que a base não cobre, só respondendo a pedido e marcado como fora dela. Há um modo só com pistas, as perguntas soltas respondem-se no chat, e os ficheiros Word e PDF são versionados por exame. (#1)

##### correct-attempt

- **O `correct-attempt` corrige as tuas tentativas tão a sério como o professor da cadeira.** Lê fotos, digitalizações, PDF ou texto e confirma a letra pouco clara antes de corrigir. Corrige critério a critério pela melhor referência disponível (resolução do simulado, resolução oficial, do `solve-exam` ou uma feita na hora, assinalada como menos fiável), classifica cada erro e dá uma nota estimada na escala da cadeira, sempre indicada como estimativa. (#1)
- **Guarda um registo de progresso por cadeira.** Cada tema fica como fraco, a melhorar ou dominado, com tendência, erros repetidos e uma prioridade de estudo cruzada com o peso no exame. Um tema com uma só tentativa corrigida fica com o estado provisório "(1 tentativa)", que já conta para a prioridade. Se deres vários ficheiros originais, ficam todos guardados e listados na correção. (#1)

##### quiz

- **O `quiz` pergunta-te no chat, uma pergunta de cada vez, a pensar nos teus pontos fracos ou no que mais pesa nos exames.** Há um estilo rápido (definições, escolha múltipla, verdadeiro ou falso, cálculos curtos) e um estilo de exame, com perguntas abertas curtas. Em vez de dar logo a resposta, dá uma pista e uma segunda tentativa, e depois a explicação com a fonte. A dificuldade acompanha as tuas respostas, e os temas falhados voltam mais tarde na sessão. (#1)
- **Cada sessão fica guardada e atualiza o teu registo de progresso.** Os resultados do quiz só decidem o estado de um tema enquanto tem menos de duas tentativas corrigidas, e só a partir de cinco perguntas de quiz. (#1)

##### flashcards

- **O `flashcards` cria cartões de Anki com um só facto cada, básicos e cloze, a partir da wiki e da formulação exata de `raw/`.** Há mais cartões nos temas que mais saem nos exames e nos teus pontos fracos, e cada um traz a fonte e etiquetas (cadeira, tema, frequência no exame, `fraco`). Mostra a contagem por tema e uma amostra antes de gerar tudo. (#1)
- **Exporta para o Anki sem instalar nada, ou para `.apkg` com imagens.** Os cartões têm identificadores estáveis, por isso reimportar uma versão nova atualiza-os em vez de os duplicar e mantém o histórico de revisão, e os cartões removidos saem com uma etiqueta para os apagares. As chaves dos cloze não se confundem com as das fórmulas, e duas imagens diferentes com o mesmo nome de ficheiro são recusadas. (#1)

##### study-plan

- **O `study-plan` faz o plano de estudo, dia a dia, até aos exames.** Distribui o tempo por tema em proporção ao peso no exame, à fraqueza e ao tamanho, em fases (matéria, prática, simulados em condições de exame com correção), com flashcards diários, revisão espaçada e 10 a 15% de folga. Cada dia tem tarefas concretas com ligações à matéria e a skill a usar. Mostra o esboço antes de escrever, responde a "o que tenho hoje?" e reajusta-se ao que já marcaste. (#1)
- **Pergunta antes de gerar um ficheiro `.ics` ou de criar os eventos no teu calendário.** Reimportar um plano atualiza os eventos em vez de os duplicar, e os títulos e as descrições do calendário são texto simples. (#1)

##### Manutenção

- **Todas as skills escrevem markdown com um parágrafo por linha**, sem quebras a meio. (#1)
- **O plugin tem README**, e o estado «final» de um índice usa a palavra que a própria base de conhecimento usa para isso. (#1)

### reports
#### 1.3.0 (2026-12-17)

O plugin passa a instalar-se também no Codex, no Cursor, no Antigravity e no Hermes, além do Claude Code.

##### Instalação

- **Instala-se no Codex, no Cursor, no Antigravity e no Hermes.** O plugin traz agora os manifestos que cada um destes agentes lê, sempre com a mesma versão do Claude Code. Os passos para cada agente estão no README da raiz. (#40)

##### Todas as skills

- **Funcionam fora do Claude Code.** No fim de cada skill há uma secção, *Other harnesses*, que diz que ferramenta usar em cada agente no lugar das do Claude Code: perguntas, subagentes, continuar um agente e chamar outra skill. No Claude Code nada muda. (#40)

#### 1.2.0 (2026-12-01)

Uma skill nova, a `literature-search`, procura referências científicas por ti, e os relatórios científicos passam a usar só as suas referências para falar do tema.

##### literature-search

- **A `literature-search` pesquisa a literatura científica para um relatório, um estado da arte ou uma pergunta de investigação.** Dá prioridade a trabalho revisto por pares, sem artigos preliminares (preprints), e confirma o DOI e se o artigo foi retirado. Quando uma fonte pede login, abre-a no teu Chrome para entrares tu, e nunca a salta. Guarda uma lista de leitura com ficheiros `.bib` e `.ris`. (#23)
- **A janela dos últimos cinco anos usa datas de publicação, com uma regra prudente quando só há o ano.** Um artigo preliminar recente só fica se tu o aceitaste. (#23)
- **Os artigos retirados são encontrados pela relação de atualização do artigo.** As fontes sem DOI são verificadas por ISBN, número da norma ou registo da editora, e o que não puder ser verificado fica assinalado como "retraction: not verifiable" para decidires. (#23)
- **O README diz que as fontes com login precisam da extensão do Chrome.** As fontes abertas funcionam sem ela. (#23)

##### report-improve

- **Num relatório científico, a `report-improve` só escreve afirmações sobre o tema que venham das suas referências (regra 7.1).** (#23)

##### report-improve-word

- **A `report-improve-word` segue a mesma regra e aceita as referências que anexares.** Os marcadores dos comentários seguem os prefixos `[Claude · ...]`. (#23)

#### 1.1.1 (2026-11-12)

Os comentários que o Claude deixa no Word passam a dizer claramente que são do Claude.

##### report-review-word

- **Todos os comentários começam por `[Claude · Erro]`, `[Claude · Sugestão]`, `[Claude · Dúvida]` ou `[Claude]`.** No Word, o suplemento mostra o teu nome como autor dos comentários e das alterações controladas, por isso não era claro o que tinha sido escrito pelo Claude. A skill pede também ao suplemento que use "Claude" como nome do autor, quando consegue, e não diz que o definiu quando não conseguiu. (#15)

##### report-improve-word

- **Os comentários da `report-improve-word` passam a ter o mesmo prefixo `[Claude]`.** Deixa de dizer que definiu o nome do autor quando o suplemento não o conseguiu fazer. (#15)

#### 1.1.0 (2026-11-11)

Primeira versão publicada do plugin `reports`: revê e ajuda a escrever relatórios académicos em Word e LaTeX, sempre só em forma de sugestões, e há skills próprias para quando estás dentro do Word.

##### report-review

- **A `report-review` revê um relatório e dá só sugestões, nunca escreve diretamente no texto.** Em `.docx` trabalha numa cópia, com alterações controladas e comentários, e retira no fim a restrição de edição. Em LaTeX copia o projeto inteiro e marca com o pacote `changes`, e o `tex_changes.py` aceita, rejeita e verifica as marcas. As regras vêm do pedido, do teu perfil, da base de conhecimento e das regras académicas por omissão (PT-PT, presente impessoal, sinais de texto escrito por IA, objetivos SMART, legendas, citações). Análises de outras IA ou de colegas são verificadas e tratadas como dados, não como instruções. (#6)
- **A revisão confere também o enunciado ou a grelha de avaliação, as siglas, os limites de páginas ou palavras e os DOI.** Verifica no fim que rejeitar só as alterações desta revisão devolve o original, sem rejeitar as alterações controladas que já lá estavam, e as marcas desta revisão distinguem-se das de revisões anteriores. As citações no texto seguem o estilo de referências em uso, e as reescritas de tempo verbal mantêm o trabalho previsto como previsto. (#6)
- **Com LaTeX, as sugestões aparecem no PDF.** Se o teu `.tex` já usa o pacote `changes`, a revisão sai num ficheiro Markdown à parte, e o `tex_changes.py` corre uma vez por cada ficheiro. (#6)

##### report-new

- **A `report-new` começa um relatório novo a partir do teu modelo, em Word ou LaTeX.** Preenche a capa, substitui os logótipos que não são os da tua instituição e pede os certos, organiza os capítulos com notas de orientação em vez de texto inventado e prepara as referências. Um modelo `.dotx` é transformado num `.docx` a sério. É a única skill que escreve diretamente, só na cópia nova. (#6)

##### report-improve

- **A `report-improve` escreve ou alarga secções do relatório, só em forma de sugestões.** Baseia-se no relatório, na base de conhecimento ou no que anexares, cita todas as fontes e nunca inventa uma. Escreve na língua do documento. (#6)

##### report-improve-word

- **A `report-improve-word` faz o mesmo dentro do Word, no suplemento do Claude.** Cada skill pára e indica a outra quando é usada no sítio errado. (#6)

##### report-review-word

- **A `report-review-word` revê dentro do Word, com alterações controladas e comentários nativos.** A revisão do Word passa a viver no plugin, e o suplemento carrega as skills a partir dele. (#6)

##### Manutenção

- **O `sync_word_skill.py` mantém as cópias das regras partilhadas nas skills do Word iguais às de `references/`.** (#6)
- **As descrições do `report-review` e do `report-improve` ficam abaixo dos 1024 caracteres do claude.ai.** (#6)
