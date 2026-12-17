# Histórico de versões — knowledge-base

Mudanças de cada versão do plugin `knowledge-base`, da mais recente para a mais antiga.

## 2.5.0 (2026-12-17)

O plugin passa a instalar-se também no Codex, no Cursor, no Antigravity e no Hermes, além do Claude Code.

### Instalação

- **Instala-se no Codex, no Cursor, no Antigravity e no Hermes.** O plugin traz agora os manifestos que cada um destes agentes lê, sempre com a mesma versão do Claude Code. Os passos para cada agente estão no README da raiz. (#40)

### Todas as skills

- **Funcionam fora do Claude Code.** No fim de cada skill há uma secção, *Other harnesses*, que diz que ferramenta usar em cada agente no lugar das do Claude Code: perguntas, subagentes, continuar um agente e chamar outra skill. No Claude Code nada muda. (#40)

## 2.4.3 (2026-12-13)

A skill `dashboard` volta a ser reconhecida: o Claude Code já lê a sua descrição e chama-a quando pedes o dashboard.

- **A skill `dashboard` carrega outra vez com o nome e a descrição.** Um `: ` no meio da descrição partia o cabeçalho da skill, e o Claude Code carregava-a sem nenhum dos seus campos, por isso não a chamava sozinho quando pedias o dashboard. A descrição está agora entre aspas.

## 2.4.2 (2026-12-01)

A ligação do dashboard à pasta da KB deixa de falhar em silêncio: quando algo corre mal, a página diz o que aconteceu e o que fazer.

- **O botão que liga o dashboard à pasta da KB mostra sempre os erros.** Antes, cancelar o segundo pedido de permissão do navegador não dava qualquer aviso, e um problema a guardar a pasta impedia a contagem do `raw/`. A página pede agora só acesso de leitura, mantém a pasta durante a visita mesmo quando o navegador não a consegue memorizar, mostra o erro durante uns segundos e diz qual foi a pasta escolhida quando é a errada. (#23)
- **O aviso de contagem desatualizada diz como o limpar.** (#23)
- **A skill explica o passo da junção do `raw/` e porque é que o navegador volta a pedir permissão em cada visita.** Quando o navegador não guarda a pasta, a contagem só volta depois de escolheres a pasta outra vez, e a skill passa a dizê-lo. (#23)

## 2.4.1 (2026-11-19)

A página de Outputs do dashboard fica mais arrumada: o que vem de áreas arquivadas fica recolhido, e as linhas de material já não se desfazem quando o tipo tem um nome comprido.

- **Os outputs das áreas arquivadas ficam num grupo "Arquivo", fechado por defeito, no fim da página de Outputs.** Antes apareciam misturados com o trabalho atual. O grupo abre sozinho quando pesquisas ou filtras por uma área arquivada. (#21)
- **As linhas de material com um tipo comprido passam a ser legíveis.** O título ficava com tão pouca largura que se partia letra a letra. A etiqueta do tipo tem agora um limite, as linhas podem quebrar e o título passa para a linha seguinte quando não cabe. (#21)
- **A skill e o README descrevem o grupo "Arquivo".** (#21)

## 2.4.0 (2026-11-19)

O dashboard separa os trabalhos a entregar dos exames: um relatório ou um projeto com data de entrega deixa de ser tratado como se fosse um exame.

- **As entregas de trabalhos aparecem à parte dos exames.** Antes, uma área de projeto pedia a data do exame e propunha mapear exames antigos. Cada entrega tem agora um título e uma ou mais datas (marcos), pode pertencer a uma área e indicar uma pasta, e aparece numa secção própria na visão geral e na página da área. (#20)
- **O primeiro cartão passa a ser o "próximo evento".** É o mais próximo entre o próximo exame e a próxima entrega, e o contador do menu usa a próxima entrega quando não há exames. Quando uma entrega está a menos de 14 dias, o dashboard propõe preparar essa entrega. (#20)
- **As áreas sem exames deixam de pedir a data do exame.** Uma área marcada como `no_exams` salta o cartão da data do exame e os passos de exames, pede as datas das entregas e deixa de assumir a nota de aprovação de 9,5. O mesmo vale para as áreas sem dados de estudo. (#20)
- **A skill e o README descrevem as entregas e as áreas sem exames.** O README mostra também capturas de ecrã atualizadas, com o mapa de ritmo que ocupa o cartão todo, o cartão do próximo evento, a secção das entregas e a nota de aprovação com as regras do exame. (#20)

## 2.3.3 (2026-11-19)

O cartão de saúde da wiki passa a contar tudo o que está em falta, e o `wiki-lint` deixa de confundir uma fonte que mudou de nome com uma fonte que foi apagada.

### wiki-lint

- **O `wiki-lint` distingue uma fonte renomeada de uma fonte removida.** Antes, uma linha do manifesto cujo ficheiro tinha saído do `raw/` aparecia só como "em falta". Agora procura primeiro um ficheiro com o mesmo nome e, se o encontra, propõe apontar a linha para o novo sítio. Quando a fonte foi mesmo removida, lista os artigos que a citam e oferece-se para apagar só a linha ou para correr a remoção do `compile-wiki`. Pára se o `raw/` parecer desmontado. (#19)

### dashboard

- **O cartão de saúde da wiki mostra as notas da caixa de entrada dentro do cartão.** A marca de "tudo bem" ocupava o cartão inteiro e empurrava as notas para fora. (#19)
- **O cartão deixa de dizer que está tudo bem quando o manifesto tem linhas sem ficheiro.** As fontes que saíram do `raw/` mas continuam no manifesto passam a contar na saúde da wiki. (#19)

## 2.3.2 (2026-11-12)

O dashboard deixa de perguntar a nota de aprovação de cada UC.

- **A nota de aprovação é 9,5 em 20, por defeito.** O dashboard pedia-a em todas as UC, mas a nota de aprovação é igual; só o mínimo para o exame isolado pode variar. O cartão "nota de aprovação não definida" desapareceu, a etiqueta passa a "nota de aprovação" e o mínimo do exame, definido em `pass_rules`, aparece ao lado, como "Regras". Se uma UC tiver a sua própria nota de aprovação, é essa que vale. (#14)

## 2.3.1 (2026-11-12)

As fontes deixam de aparecer como pendentes por engano, e o dashboard ajusta o seu aspeto ao conteúdo.

### compile-wiki

- **O manifesto das fontes tem uma linha por ficheiro do `raw/`, com o caminho completo.** O `compile-wiki` aceitava linhas com vários ficheiros ou padrões, mas o dashboard só reconhecia as fontes pelo caminho completo, por isso os restantes ficheiros contavam como pendentes. As regras do `compile-wiki`, o modelo do `sources.md` e o `wiki-lint` dizem agora todos o mesmo. As linhas antigas continuam a ser contadas bem, e o `wiki-lint` assinala-as como um problema de formato, mas verifica na mesma os caminhos que elas indicam. (#13)

### dashboard

- **Uma linha do manifesto com um padrão (como `*.pdf`) só marca ficheiros da pasta dessa linha.** Antes, o padrão apanhava os PDF de todas as pastas de todas as UC e marcava-os como compilados. (#13)
- **O mapa de ritmo ocupa o cartão todo.** Antes tinha células de tamanho fixo encostadas à esquerda e deixava a maior parte de um cartão largo vazia. Agora mede o cartão, mostra tantas semanas quantas cabem e ajusta-se quando mudas o tamanho da janela. (#13)
- **Os cartões de exames partilham a linha quando são poucos.** Os cartões de itens em falta ganham um fundo com cor, e uma wiki saudável mostra uma marca de verificação grande e animada em vez de uma etiqueta pequena. (#13)

## 2.3.0 (2026-11-12)

Chega a skill `dashboard`: um `dashboard.html` na raiz da KB, que se abre com um duplo clique, funciona sem internet e mostra como vai o estudo.

### dashboard

- **A KB de investigação ganha um `dashboard.html`.** A página abre com um duplo clique, funciona offline, tem o aspeto do Syntraq e menus: visão geral, uma página por UC, fontes, wiki, outputs e atividade. (#10)
- **O dashboard conta tudo a partir dos ficheiros da KB.** Compara o `raw/` com o `sources.md`, vê a saúde da wiki, a caixa de entrada de notas, os outputs, os planos riscados e as notas. A skill só decide o que significa cada pasta, regista-o nas definições do dashboard e não faz perguntas. (#10)
- **O dashboard mantém-se atualizado sozinho.** O `compile-wiki`, o `wiki-lint`, o `capture-note` e o `adr-new` registam o que fizeram, e a página reflete-o sem voltares a correr a skill. (#10)
- **No Chrome ou no Edge, a página liga-se à pasta da KB.** Conta o `raw/` ao vivo e guarda o tema nas definições. O README do plugin mostra capturas de ecrã de uma KB de demonstração com dados fictícios. (#10)
- **Uma KB sem exames, planos ou material de estudo deixa de mostrar as partes de estudo.** Antes, qualquer output contava como material de estudo e uma KB só com temas e fontes mostrava "Próximo exame: sem data" e chamava "cursos" às áreas. Agora o dashboard só trata a KB como de estudo quando há exames, planos, temas, tentativas ou material de estudo, e o menu passa a dizer "Áreas". Corrige também o singular em alguns próximos passos. (#10)
- **O dashboard aguenta melhor pastas ligadas e execuções em simultâneo.** Ignora ciclos de ligações entre pastas, escreve os dados de forma a que a página nunca leia um ficheiro a meio, e duas execuções de uma skill no mesmo segundo já não colidem. A página recalcula o dia de hoje a cada atualização, e um separador deixado aberto depois da meia-noite continua certo. (#10)
- **Os nomes das UC nos planos casam só com palavras inteiras.** Por exemplo, "SO" já não casa com "resolver". As regras de aprovação aparecem antes da primeira tentativa, e as UC arquivadas continuam acessíveis na navegação compacta. (#10)

### compile-wiki

- **O `compile-wiki` regista a hora da compilação, ao minuto, no `sources.md`.** A coluna "Last compiled" passa a ter o formato `AAAA-MM-DDTHH:MM`, para que uma fonte editada mais tarde no mesmo dia apareça como alterada. As linhas antigas, só com a data, continuam a ser comparadas por dia e ganham a hora na próxima compilação. O dashboard lê os dois formatos. (#10)

## 2.2.0 (2026-11-11)

A KB deixa de impor pastas de outputs com nomes fixos e acompanha as reorganizações que fazes no `raw/`.

### compile-wiki

- **O `compile-wiki` acompanha uma reorganização do `raw/`.** Distingue um ficheiro que mudou de sítio de um ficheiro apagado e, depois de confirmares, move em conjunto as áreas da `wiki/`, das `notes/` e dos `outputs/`, corrigindo os links, o manifesto e os índices. (#9)

### knowledge-base

- **As pastas de finalidade dos `outputs/` deixam de ter nomes fixos.** Os nomes fixos para estudo, entregas e respostas já não vêm impostos: cada skill cria a sua pasta, na língua da KB, e regista-a no `outputs/README.md`. (#9)

### wiki-lint

- **O `wiki-lint` assinala as áreas que já não correspondem ao `raw/`.** Um sinal de que o `raw/` foi reorganizado, a resolver com o `compile-wiki`. (#9)

## 2.1.4 (2026-10-30)

O código que guardas no `raw/` deixa de ser resumido na wiki como se fosse uma fonte.

### compile-wiki

- **O código no `raw/` é tratado como referência, não como fonte a compilar.** Num KB de investigação, um repositório clonado, scripts ou uma pasta de projeto no `raw/` apareciam como fontes pendentes e eram resumidos na wiki. O `compile-wiki` salta agora esse código e deixa-o fora do `wiki/sources.md`, mas continua a poder citar um excerto no artigo do conceito que ele ilustra. A regra está também nos modelos que a KB nova recebe, para que as sessões de perguntas e respostas a sigam. O modo code não muda. (#5)

### Manutenção

- O plugin ganha um README próprio, com a descrição de cada skill em secções que se abrem, e o README diz agora que o `raw/` só existe no modo research e que o modo code é alimentado pelas notas e pelo histórico git do repositório. (#5)

## 2.1.3 (2026-10-17)

O `wiki-lint` verifica melhor os outputs e as fontes, e todo o markdown que as skills escrevem deixa de ter quebras de linha a meio dos parágrafos.

### wiki-lint

- **O `wiki-lint` valida os estados dos outputs pelos que o `outputs/README.md` indica, na língua da KB.** Antes usava uma lista fixa. (#1)
- **Uma pasta indexada como um todo conta como uma só entrada.** O trabalho em `work/<nome>/`, cada peça de material de estudo e a pasta de progresso já não são assinalados como ficheiros sem índice. (#1)
- **O `wiki-lint` ignora texto com ar de link dentro de código.** Verifica cada caminho, pasta ou padrão de uma linha do `sources.md` (um padrão só falha quando não encontra nada, e as vírgulas dentro de nomes mantêm-se), e as linhas que não consegue ler aparecem como "não verificadas" e não como "em falta". (#1)

### adr-new

- **O `adr-new` escreve os títulos do ADR na língua da KB.** (#1)

### compile-wiki

- **O `compile-wiki` põe um artigo novo na área da wiki que corresponde ao sítio da fonte no `raw/`.** Pergunta quando isso não é claro. (#1)
- **O markdown deixa de levar quebras de linha a meio do parágrafo.** O `compile-wiki`, o `capture-note` e o `adr-new` escrevem um parágrafo por linha, e o mesmo vale para o guia da KB e os restantes modelos. Os blocos de código e as tabelas mantêm as suas quebras. (#1)

### knowledge-base

- **O material de estudo para imprimir pode conter a matéria.** O material de estudo existe para ser impresso e estudado, por isso a regra de que os outputs não repetem a wiki não se aplica a ele. É sempre derivado da wiki e nunca é promovido para dentro dela por inteiro, e o `wiki-lint` deixa de o assinalar como duplicação. (#1)
- **Cada peça de material de estudo fica na sua pasta, com o nome do âmbito e sem data.** A pasta guarda a versão mais recente, e o número da versão e a data vêm impressos no documento. (#1)

## 2.0.0 (2026-10-16)

A KB de investigação passa a ter a wiki como única fonte de verdade: as notas funcionam como caixa de entrada, os outputs dividem-se por finalidade e nada assume que a pasta usa git.

**Atenção:** o `compile-wiki` só lê agora as notas pendentes do nível de topo de `notes/` e move as compiladas para subpastas, e o formato de `outputs/` mudou. As KB que já tens têm de ser migradas.

### knowledge-base

- **As notas pendentes ficam à vista numa caixa de entrada.** As notas por compilar ficam no topo de `notes/` e cada uma passa para `notes/<área>/` (ou `notes/compiled/`) depois de compilada, citada pelo caminho do arquivo.
- **Há dois tipos de nota novos.** A decisão (usada pelo `adr-new`) e a mensagem, para o que um professor, um perito ou um colega disse, com o autor indicado em `from:`.
- **Os outputs dividem-se por finalidade.** Em `outputs/<área>/` há pastas para estudo, entregas, respostas e trabalho versionado, em pastas `vN/` com um histórico no README. O índice tem uma linha curta por output, e a origem de cada um passa para o cabeçalho do próprio ficheiro.
- **Os outputs ligam à wiki em vez de a repetir.** Promover um output para a wiki acrescenta só o que é novo.
- **O `raw/` deixa de ter regras de estrutura ou de nomes.**
- **Nada assume que a pasta é um repositório git.** Não há `.gitignore` automático, e o modo research nunca mexe no git.
- **Todos os modelos que a skill copia são escritos na língua da KB.**

### compile-wiki

- **O `compile-wiki` lê só as notas pendentes do topo de `notes/` e arruma as compiladas.** Cada nota compilada passa para a sua subpasta e a wiki cita-a pelo caminho do arquivo.

### wiki-lint

- **O `wiki-lint` assinala duplicação entre `outputs/` e a wiki, notas fora do sítio e outputs fora da estrutura.**

### resume

- **O `resume` lê a caixa de entrada.** Conta só as notas pendentes do topo de `notes/`, mostra as notas do tipo pergunta como perguntas em aberto e as do tipo mensagem como respostas ainda por incorporar, e usa as subpastas como arquivo para o contexto recente.

## 1.3.0 (2026-10-03)

O `AGENTS.md` da KB manda a IA não partir o markdown em linhas curtas.

- **O `AGENTS.md` gerado tem uma regra "Writing markdown".** Pede um parágrafo ou um item de lista por linha, sem quebras manuais aos 80 ou 100 caracteres: o editor ou o visualizador ajusta a largura, e as quebras manuais só enchem as diferenças de ruído e estragam o aspeto noutros ecrãs. Os próprios modelos de `AGENTS.md` passam a estar escritos sem quebras.

## 1.2.0 (2026-10-01)

Os `outputs/` da KB passam a estar arrumados por área e com um índice.

### knowledge-base

- **Os `outputs/` seguem as áreas que a wiki já usa.** Antes era uma pasta onde tudo se despejava. Agora há um segundo nível quando a `wiki/` ou o `raw/` têm subdivisões (um desafio, por exemplo), e os conjuntos de ficheiros relacionados (um script, um diagrama e os dados) ficam juntos numa pasta própria.
- **Cada output tem uma linha numa tabela do `outputs/README.md`.** Diz o tipo, o objetivo, em que se baseia e se foi promovido para a wiki.
- **A estrutura não é fixa.** Antes de acrescentar o que quer que seja, a IA olha para a organização atual e, quando fica ambígua, reorganiza e atualiza a tabela.

### wiki-lint

- **O `wiki-lint` assinala outputs sem linha na tabela, linhas desatualizadas e pastas ambíguas.**

## 1.1.0 (2026-10-01)

A KB nova passa a trazer um `AGENTS.md`, para que qualquer IA responda a partir da wiki.

- **A skill `knowledge-base` escreve também um `AGENTS.md`.** O `KB_GUIDE.md` só ajuda uma IA que já sabe que a KB existe; o `AGENTS.md` é o ficheiro de instruções que as várias ferramentas leem (o Claude Code usa-o quando não há `CLAUDE.md`). Diz à IA para partir da `wiki/` e só abrir o `raw/` (ou, no modo code, o código, as notas e o git) quando precisa da formulação exata, de números ou de imagens, e para não inventar: quando a KB não tem resposta, pode pesquisar online ou responder com conhecimento geral, mas tem de dizer que não se baseia nas fontes.
- **O `AGENTS.md` nunca substitui um que já exista.** O bloco fica entre marcadores `kb:start` e `kb:end`. Se o repositório tem um `CLAUDE.md`, a skill oferece-se para lhe acrescentar uma linha `@AGENTS.md`, para que o Claude Code o continue a ler.

## 1.0.0 (2026-09-29)

Primeira versão publicada do `knowledge-base`: o plugin passa a existir à parte, com as skills que montam e mantêm uma knowledge base pessoal, escrita pela IA em markdown para ler no Obsidian.

**Atenção:** as skills passam a ter o nome do plugin à frente, por exemplo `/knowledge-base:compile-wiki`, em vez de `/ai-skills:<skill>`.

### knowledge-base

- **Cria a estrutura de uma knowledge base pessoal.** Há dois modos: research, no estilo Karpathy, com fontes em `raw/` e uma wiki compilada, e code, mais leve, com uma `wiki/` alimentada por notas e pelo histórico git de um repositório. Pode ligar-se a um vault geral partilhado.

### compile-wiki

- **Compila e atualiza a `wiki/`.** No modo research resume as fontes em artigos por conceito; no modo code junta as notas, os commits, as issues e os pull requests em artigos de decisão e de subsistema, e regenera sempre a `wiki/Estrutura.md` com a estrutura do projeto e o modelo de domínio. Liga os artigos entre si e mantém o `wiki/index.md` atual.

### capture-note

- **Grava uma nota solta, depressa.** Escreves o pensamento agora, com o cabeçalho certo, e o `compile-wiki` organiza-o depois.

### adr-new

- **Cria um registo de decisão de arquitetura (ADR).** Segue a forma Contexto, Decisão e Consequências, numa nota pronta para o `compile-wiki` a juntar à wiki.

### resume

- **Dá um resumo para retomar um projeto parado.** Mostra a estrutura atual, as notas e decisões recentes e a atividade recente no git, incluindo as alterações por gravar. Só lê, nunca altera a KB nem o repositório.

### wiki-lint

- **Verifica a saúde da wiki.** Procura links partidos, artigos fora do `wiki/index.md`, referências a ficheiros ou decisões que já não existem e entradas do manifesto sem ficheiro. Mostra o que encontrou e pergunta antes de corrigir.
