# Histórico de versões — study

Mudanças de cada versão do plugin `study`, da mais recente para a mais antiga.

## 1.4.0 (2026-12-17)

O plugin passa a instalar-se também no Codex, no Cursor, no Antigravity e no Hermes, além do Claude Code.

### Instalação

- **Instala-se no Codex, no Cursor, no Antigravity e no Hermes.** O plugin traz agora os manifestos que cada um destes agentes lê, sempre com a mesma versão do Claude Code. Os passos para cada agente estão no README da raiz. (#40)

### Todas as skills

- **Funcionam fora do Claude Code.** No fim de cada skill há uma secção, *Other harnesses*, que diz que ferramenta usar em cada agente no lugar das do Claude Code: perguntas, subagentes, continuar um agente e chamar outra skill. No Claude Code nada muda. (#40)

## 1.3.5 (2026-12-12)

O `coverage-check` passa a usar por defeito um modelo mais económico nas verificações.

- **O `coverage-check` corre agora os seus verificadores com o Sonnet por defeito.** Estes verificadores só leem o documento e dizem o que falta, por isso um modelo mais barato chega e depende menos do que já sabe de cor. As novas verificações usam o mesmo modelo, e o preenchimento das lacunas continua na tua sessão. (#24)

## 1.3.4 (2026-11-19)

As datas de entrega de trabalhos deixam de ser registadas como exames.

- **O `study-plan` e o `exam-map` já não gravam a data de um projeto como se fosse uma época de exame.** O plano de estudo e o mapa de exames escreviam datas nos exames da cadeira, por isso a entrega de um trabalho podia aparecer como exame. As entregas vão agora para o ficheiro de entregas da base de conhecimento, e nas áreas marcadas como sem exames não se grava nada de exames nem se aplica a nota mínima de 9,5 por defeito. (#20)

## 1.3.3 (2026-11-12)

A nota mínima de aprovação passa a estar explicada: 9,5 valores, numa escala de 0 a 20, salvo indicação em contrário.

- **O `exam-map` só regista uma nota de aprovação diferente quando as regras da cadeira a indicam.** Sem essa indicação, vale a nota por defeito de 9,5, e uma nota mínima só no exame fica registada à parte. (#14)

## 1.3.2 (2026-11-12)

O `exam-map` passa a dizer como escrever a coluna da fonte na lista de fontes.

- **O `exam-map` escreve agora uma linha por ficheiro de `raw/`, com o caminho completo.** Antes, nem o modelo da lista de fontes nem o `exam-map` diziam como preencher essa coluna, e a regra do `compile-wiki` não era seguida de forma igual nas três. (#13)

## 1.3.1 (2026-11-12)

As descrições de duas skills passam a caber no limite do claude.ai.

- **As descrições do `exam-sheet` e do `study-summary` já não são cortadas no claude.ai.** O claude.ai corta qualquer descrição com mais de 1024 caracteres, e o validador do marketplace avisa nesse caso. (#12)

## 1.3.0 (2026-11-12)

As skills de estudo passam a alimentar o dashboard da base de conhecimento, para a página de cada cadeira mostrar datas de exame, prioridades e notas sem teres de o reconstruir à mão.

### exam-map

- **O `exam-map` regista as datas dos exames e, quando as regras da cadeira o dizem, a escala, a nota mínima e as regras de aprovação.** Quando a base de conhecimento tem um dashboard, a skill regista cada execução e mantém atualizado um pequeno ficheiro por cadeira. A nota de aprovação nunca é assumida: um mínimo só num componente fica nas regras de aprovação, não na nota de aprovação. (#10)

### correct-attempt

- **O `correct-attempt` mantém o dashboard em dia com o teu progresso.** Cada correção atualiza o registo de progresso da cadeira, e a página dessa cadeira mostra os temas, os estados e as notas. (#10)

### quiz

- **O `quiz` mantém o dashboard em dia com o teu progresso.** Cada sessão atualiza o registo de progresso da cadeira, tal como as correções. (#10)

### study-plan

- **O `study-plan` envia as datas do plano para o dashboard e junta o plano às definições do dashboard.** Ao atualizar um plano, só substitui as datas que ele próprio tinha escrito e as épocas que volta a datar. Mantém as datas de outros planos e as que tu indicaste. (#10)

### Manutenção

- **Uma correção que dás explicitamente prevalece.** Se disseres que o exame mudou para dia 20, essa data substitui a que tinhas dado antes. Um valor dado por ti continua a nunca ser trocado por algo que uma skill encontrou ou deduziu. (#10)

## 1.2.0 (2026-11-11)

Três skills novas, `teach`, `exam-sheet` e `coverage-check`, e um `study-summary` que acaba a confirmar que o resumo chega para os exames.

### teach

- **O `teach` explica um tema no chat como o professor da cadeira.** Dá a matéria em pequenos blocos, com uma pergunta de verificação a seguir a cada um. (#9)

### exam-sheet

- **O `exam-sheet` escreve uma folha de consulta densa, a duas colunas e em letra pequena.** Tem um número de páginas definido e mostra uma amostra do aspeto final antes de escrever. (#9)

### coverage-check

- **O `coverage-check` verifica se um documento chega para responder aos exames antigos.** Um agente que não viu mais nada tenta os exames usando só o documento, e as lacunas que encontra são preenchidas a partir da base de conhecimento. (#9)

### study-summary

- **O resumo deixa de trazer as fontes e termina agora com o `coverage-check`.** O documento fica mais limpo para imprimir e é testado contra os exames antes de ser entregue. (#9)

### Manutenção

- **O gerador de Word e PDF aceita um novo formato de folha (`layout: sheet`)**, com colunas, tamanho de letra, margens e orientação à escolha, sem capa nem índice. (#9)
- **As skills de estudo encontram a pasta de estudo através de uma regra partilhada**, em vez de um nome fixo. (#9)

## 1.1.1 (2026-11-11)

A descrição do `study-plan` fica mais curta, para caber no limite do claude.ai.

- **A descrição do `study-plan` já não é cortada no claude.ai.** Esse site corta as descrições com mais de 1024 caracteres e retira os sinais `<` e `>`, e as skills carregadas perdiam os exemplos de frases que as ativam. A descrição ficou abaixo de 950 caracteres e mantém as frases de ativação. (#6)

## 1.1.0 (2026-10-23)

O `study-summary` entrega agora o resumo limpo em Word e PDF, com figuras e diagramas, e o `study-plan` deixa-te escolher para onde vai o plano.

### study-summary

- **O resumo traz só a matéria, e a informação sobre exames passa para um mapeamento à parte.** Os pesos, o "sai em X de N exames", as caixas de exame e a autoavaliação enchiam o documento. Ficam num ficheiro markdown que liga cada tema às perguntas reais e à sua secção no resumo. O resumo é entregue só em `.docx` e `.pdf`, e sem o pandoc só se produz o mapeamento. (#4)
- **O resumo pode ter gráficos e diagramas.** Os blocos Mermaid são desenhados e metidos como figuras, com a largura escolhida automaticamente para se lerem bem, e a skill recorta figuras dos PDF de `raw/`. As tabelas ficam centradas, com grelha, cabeçalho a cores e linhas alternadas. (#4)
- **Um resumo novo só aparece depois de o Word e o PDF terem sido bem gerados.** Se a geração falhar, nunca fica um mapeamento novo ao lado de um resumo antigo, e um diagrama que bloqueie deixa de prender a geração mais de dois minutos. (#4)

### study-plan

- **O `study-plan` pergunta sempre onde queres o plano:** no calendário, num ficheiro `.ics` ou em lado nenhum, e não cria nada sem um sim. (#4)
- **Podes pôr o plano numa página do Notion.** A skill segue as instruções da página-mãe, lembra-se dela no `KB_GUIDE.md` e todas as tarefas são caixas de seleção, no markdown e no Notion. (#4)
- **Dizes o que não fizeste ou o que fizeste a mais e o plano reajusta-se.** O modo de atualização junta o que marcaste no markdown e no Notion, passa o trabalho para dias livres, mostra as mudanças e escreve a versão seguinte. (#4)

## 1.0.2 (2026-10-18)

Correções ao `correct-attempt`, ao `study-summary` e ao `study-plan`.

### correct-attempt

- **A correção fica só em markdown e já não duplica os teus originais.** O ficheiro é copiado para junto da correção apenas quando a base de conhecimento ainda não o tem. Se já existir, a correção aponta para ele. (#3)
- **A correção lê-se bem no Obsidian.** Os avisos aparecem como caixas de aviso do Obsidian, em vez de texto em bruto. (#3)

### study-summary

- **O resumo vai buscar a `raw/` o que falta na wiki**, incluindo o que as perguntas dos exames pedem, e só diz que falta algo quando nem a `raw/` o tem. As observações sobre o próprio documento (lacunas, desacordos entre fontes, de onde veio uma pergunta) vão para uma caixa de nota, e não no texto corrido. (#3)
- **Em Word e PDF, cada secção principal começa numa página nova e nada é cortado a meio da página.** Parágrafos, blocos de código, caixas e tabelas curtas ficam inteiros. As tabelas maiores quebram entre linhas e repetem o cabeçalho. (#3)

### study-plan

- **O `study-plan` pergunta como estudas** (mais leitura ou exercícios, por que ordem, como são as sessões, como revês), em vez de assumir uma forma, e guarda a resposta para os replaneamentos. Os exames antigos ficam agendados do mais velho para o mais recente, e o plano fica só em markdown. (#3)

## 1.0.1 (2026-10-17)

Primeira versão publicada do plugin `study`: oito skills de estudo que trabalham sobre a tua base de conhecimento, com a matéria em `wiki/` e os exames e fichas em `raw/`.

### exam-map

- **O `exam-map` transforma os exames antigos da cadeira em conhecimento na wiki.** Encontra exames, testes e soluções em `raw/` sem exigir uma estrutura, e na primeira vez pede-te que confirmes a lista. Classifica cada pergunta pelos temas da wiki e escreve um artigo de exames (formato, peso de cada tema, ranking, tendências, tipos de pergunta, repetições, estilo do professor, prioridades) mais um catálogo de perguntas. Corre só sobre os exames novos. Quando o texto extraído e a imagem da página discordam num símbolo ou número, vale a imagem. Dois exames do mesmo tipo no mesmo ano letivo ficam com uma letra a seguir ao ano, sem mudar os identificadores já atribuídos. (#1)

### study-summary

- **O `study-summary` escreve resumos completos e imprimíveis de uma cadeira, de um bloco ou de alguns temas.** Cada tema ocupa espaço em proporção ao seu peso nos exames, com exemplos resolvidos e erros comuns. Mostra o esquema para aprovares, e o gerador cria Word e PDF, com equações, código realçado, índice e caixas. Os resumos têm uma só pasta por âmbito, sem data no nome, e a versão e a data estão na capa e em cada rodapé. Pergunta antes de instalar o pandoc, se faltar. (#1)
- **O Word e o PDF saem mais leves e com as caixas bem formatadas.** Listas dentro das caixas mantêm o sombreado, as secções não obrigam a páginas meio vazias, e o PDF de um resumo passou de 4,4 MB para 0,45 MB ao trocar os emojis por símbolos simples. (#1)

### mock-exam

- **O `mock-exam` cria simulados que imitam os exames reais da cadeira.** Segue o formato, a duração, as cotações e o estilo do professor, com temas escolhidos pelo peso e pela tendência, e perguntas a que se responde só com a base de conhecimento. Podem ser perguntas novas, variantes das reais ou uma compilação de perguntas antigas, nunca cópias disfarçadas. Mostra o plano do exame para aprovares. O enunciado não dá pistas, e as soluções trazem respostas modelo, critérios, erros que fazem perder pontos e a base de cada pergunta. Cálculos e código são verificados a correr, e o resto fica marcado como não verificado. (#1)

### solve-exam

- **O `solve-exam` resolve um exame, uma ficha ou uma pergunta como a cadeira o faria.** Usa os métodos, a notação e o nível da cadeira, e cita a fonte de cada resposta. Para cada pergunta diz o que escrever no exame, no tamanho certo para as cotações e o tempo, com o raciocínio passo a passo e o que provavelmente dá pontos. Segue a resolução oficial quando está em `raw/` e diz onde discorda, e assinala o que a base não cobre, só respondendo a pedido e marcado como fora dela. Há um modo só com pistas, as perguntas soltas respondem-se no chat, e os ficheiros Word e PDF são versionados por exame. (#1)

### correct-attempt

- **O `correct-attempt` corrige as tuas tentativas tão a sério como o professor da cadeira.** Lê fotos, digitalizações, PDF ou texto e confirma a letra pouco clara antes de corrigir. Corrige critério a critério pela melhor referência disponível (resolução do simulado, resolução oficial, do `solve-exam` ou uma feita na hora, assinalada como menos fiável), classifica cada erro e dá uma nota estimada na escala da cadeira, sempre indicada como estimativa. (#1)
- **Guarda um registo de progresso por cadeira.** Cada tema fica como fraco, a melhorar ou dominado, com tendência, erros repetidos e uma prioridade de estudo cruzada com o peso no exame. Um tema com uma só tentativa corrigida fica com o estado provisório "(1 tentativa)", que já conta para a prioridade. Se deres vários ficheiros originais, ficam todos guardados e listados na correção. (#1)

### quiz

- **O `quiz` pergunta-te no chat, uma pergunta de cada vez, a pensar nos teus pontos fracos ou no que mais pesa nos exames.** Há um estilo rápido (definições, escolha múltipla, verdadeiro ou falso, cálculos curtos) e um estilo de exame, com perguntas abertas curtas. Em vez de dar logo a resposta, dá uma pista e uma segunda tentativa, e depois a explicação com a fonte. A dificuldade acompanha as tuas respostas, e os temas falhados voltam mais tarde na sessão. (#1)
- **Cada sessão fica guardada e atualiza o teu registo de progresso.** Os resultados do quiz só decidem o estado de um tema enquanto tem menos de duas tentativas corrigidas, e só a partir de cinco perguntas de quiz. (#1)

### flashcards

- **O `flashcards` cria cartões de Anki com um só facto cada, básicos e cloze, a partir da wiki e da formulação exata de `raw/`.** Há mais cartões nos temas que mais saem nos exames e nos teus pontos fracos, e cada um traz a fonte e etiquetas (cadeira, tema, frequência no exame, `fraco`). Mostra a contagem por tema e uma amostra antes de gerar tudo. (#1)
- **Exporta para o Anki sem instalar nada, ou para `.apkg` com imagens.** Os cartões têm identificadores estáveis, por isso reimportar uma versão nova atualiza-os em vez de os duplicar e mantém o histórico de revisão, e os cartões removidos saem com uma etiqueta para os apagares. As chaves dos cloze não se confundem com as das fórmulas, e duas imagens diferentes com o mesmo nome de ficheiro são recusadas. (#1)

### study-plan

- **O `study-plan` faz o plano de estudo, dia a dia, até aos exames.** Distribui o tempo por tema em proporção ao peso no exame, à fraqueza e ao tamanho, em fases (matéria, prática, simulados em condições de exame com correção), com flashcards diários, revisão espaçada e 10 a 15% de folga. Cada dia tem tarefas concretas com ligações à matéria e a skill a usar. Mostra o esboço antes de escrever, responde a "o que tenho hoje?" e reajusta-se ao que já marcaste. (#1)
- **Pergunta antes de gerar um ficheiro `.ics` ou de criar os eventos no teu calendário.** Reimportar um plano atualiza os eventos em vez de os duplicar, e os títulos e as descrições do calendário são texto simples. (#1)

### Manutenção

- **Todas as skills escrevem markdown com um parágrafo por linha**, sem quebras a meio. (#1)
- **O plugin tem README**, e o estado «final» de um índice usa a palavra que a própria base de conhecimento usa para isso. (#1)
