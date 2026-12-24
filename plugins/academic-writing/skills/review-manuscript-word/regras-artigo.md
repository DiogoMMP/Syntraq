# Regras de artigo científico

Regras por omissão para escrever e rever um artigo científico: conferência, revista, ou trabalho de cadeira pedido em formato de artigo. Juntam-se às de `regras-academicas.md`. Onde as duas se contradizem, num artigo valem estas. A precedência é a mesma: primeiro o que o utilizador pede, depois o perfil (orientador, docentes, curso), depois a base de conhecimento, e só então estas regras.

**Quando se aplicam.** O utilizador fala em artigo, paper ou conferência, o enunciado pede um artigo, ou o documento usa um modelo de atas ou de revista (por exemplo `llncs`, `IEEEtran`, `acmart`, `elsarticle`). Um relatório de estágio ou uma tese com referências científicas não é um artigo: fica com a estrutura das regras académicas. Se não der para perceber, perguntar.

## 1. Formato, língua e limites

- O modelo da conferência ou da revista manda: classe ou estilos, níveis de título, margens, tamanho de letra e estilo das referências não se mudam para ganhar espaço.
- No LNCS da Springer: resumo de 150 a 250 palavras, palavras-chave a seguir, só dois níveis de título numerados, legenda da tabela por cima e da figura por baixo, gráficos vetoriais em vez de imagens rasterizadas, referências numeradas entre parênteses retos. Com o `splncs04` a lista sai por ordem alfabética e não por ordem de citação: não é um erro.
- **No máximo 12 páginas, obrigatório.** Conta o artigo inteiro, com figuras, tabelas e referências. Só outro limite dado pelo enunciado, pela conferência ou pelo utilizador o substitui. Passar do limite é um `[Erro]`, e nenhuma entrega sai acima dele sem o dizer logo no início do resumo, com os cortes propostos. Num artigo cheio, cada frase nova paga-se com um corte noutro sítio: medir o número de páginas antes e depois.
- Um artigo não tem anexos. O que serve só para repetir as experiências pode ir como material suplementar. O que é preciso para perceber o artigo fica no corpo.
- Num artigo em inglês, "we" e o passado para descrever as experiências feitas são correntes e não se marcam como erro. O que se verifica é a coerência. Em português mantém-se a regra impessoal e no presente.
- **A declaração de utilização de IA está sempre no artigo**, como última subsecção da introdução, mesmo que seja a única, salvo se o modelo ou o enunciado a puserem noutro sítio. A falta dela é um `[Erro]`. As ferramentas e os usos são ditos pelo utilizador, nunca inventados: o que não se sabe fica como `[Dúvida]`.
- **Autores**: num trabalho de cadeira, número de aluno, email institucional e a escola na afiliação. O ORCID só entra se for pedido.
- **Tabelas e figuras ficam fixas junto do texto que as refere** (em LaTeX, `[H]` do pacote `float`), desde que caibam sem passar do limite de páginas. Quando não couberem, ficam flutuantes.

## 2. Estrutura

1. **Título, autores, resumo e palavras-chave.** O resumo diz o problema, a abordagem e os resultados principais com números.
2. **Introdução.** O problema e porque é atual, os objetivos, as contribuições e um parágrafo com a organização do artigo. Fecha com a declaração de utilização de IA. **Os objetivos fazem parte do texto corrido, sem uma subsecção própria.** Tirar a subsecção não é tirar os objetivos: passam para a introdução. O cronograma de um relatório não entra num artigo.
3. **Estado da arte** (secção 4).
4. **Abordagem proposta.** Uma figura com a arquitetura ou o fluxo, e texto que explica as ligações: o que sai de cada passo e onde entra a seguir, não só a lista dos passos.
5. **Uma secção por componente da solução**, com os métodos usados, as decisões e o motivo de cada uma.
6. **Dados, experiências e resultados** (secções 6 e 7).
7. **Conclusão e trabalho futuro. É obrigatória**, mesmo num artigo cheio: um ou dois parágrafos com a resposta aos objetivos, as limitações e o trabalho futuro. Não repete o resumo e não traz resultados novos.

## 3. Títulos de secções, subsecções e parágrafos

- **Cada título percebe-se sozinho.** Quem lê só o índice sabe do que trata a secção. "Assignment" não diz nada: atribuição de quê, a quem? "Assigning Alerts to Analysts" diz. O mesmo para "Método", "Modelo", "Resultados 2" ou "Dados".
- **Título académico**, com os nomes habituais da área: "Estado da Arte" ou "Trabalho Relacionado" ("State of the Art", "Related Work"), "Abordagem Proposta", "Experiências e Resultados", "Conclusões e Trabalho Futuro". Não trocar um destes nomes por outro equivalente que o autor já escolheu.
- **O artigo não é organizado pelas cadeiras nem pelo enunciado.** Os nomes das unidades curriculares, dos passos do enunciado ou da equipa não entram em títulos, legendas, etiquetas das figuras nem texto. Uma secção chama-se pelo que faz no problema: em vez do nome da cadeira de aprendizagem automática, "Malware Classification and Model Ageing".
- Mudado um título, atualizar o parágrafo da organização do artigo, as referências cruzadas e as figuras que o repetem.

## 4. Estado da arte

- **Referências recentes.** A maior parte tem menos de cinco anos, para mostrar que o problema é atual. As mais antigas são só as canónicas, como o trabalho que introduz um método usado. Na revisão, contar quantas estão dentro e fora da janela e listar as que estão fora sem razão para isso.
- **Sem pré-publicações.** Para cada preprint (arXiv e semelhantes), procurar a versão publicada em revista ou conferência e citar essa. Um preprint antigo sem versão publicada sai. Um recente fica só se o utilizador aceitar.
- **Uma técnica de cada vez.** O texto organiza-se por técnica ou família de técnicas, não por artigo lido nem por ordem de data, com uma subsecção ou um parágrafo com título para cada uma.
- **Cada técnica responde a quatro perguntas:** o que é, quem a usou num problema semelhante, porque a escolheu segundo o próprio artigo, e onde entra (ou porque não entra) neste trabalho.
- **As fontes justificam as decisões.** Cada método escolhido na solução tem no estado da arte um trabalho que o sustenta, e um trabalho que não serve para nada no artigo sai. Mais vale poucas fontes bem usadas do que muitas citadas de passagem.
- **Tabelas comparativas organizadas por método, uma por área.** Se o trabalho junta áreas diferentes (por exemplo aprendizagem automática e planeamento), cada área tem a sua tabela, em vez de uma tabela geral com um artigo por linha. Colunas úteis: método, para que serve, trabalhos que o usam, dados, resultado reportado, vantagens e limitações, uso neste trabalho. Resultados obtidos em dados diferentes não se comparam diretamente, e a legenda ou o texto diz isso.
- **Fecha com o que falta.** O que a literatura deixa em aberto, as linhas de trabalho futuro que os artigos apontam, e a lacuna que este trabalho ocupa. Cada lacuna vem das referências lidas (regra 7.1 das regras académicas), nunca de "não há nenhum trabalho sobre" sem prova.

## 5. Equilíbrio

- Quando o artigo junta duas áreas ou serve duas cadeiras, o espaço divide-se por igual entre elas, salvo se o enunciado ou os docentes disserem outra coisa. Conta-se o estado da arte, os métodos, os dados e os resultados de cada uma, em páginas ou palavras por secção, e diz-se o rácio.
- Cada área tem os seus dados, as suas tabelas e os seus resultados identificados. O texto mostra também onde se ligam: o que uma produz e a outra usa.
- **O estado da arte é a prioridade e a maior secção.** Num trabalho de cadeira, a referência é cerca de dois terços para o estado da arte e um terço para a solução e os resultados. Medir e dizer o valor. É uma referência e não um limite, e outra proporção dada pelos docentes ou pela conferência substitui-a. Quando falta espaço, corta-se primeiro noutro sítio, mas nunca se tira uma secção obrigatória.

## 6. Dados

- Secção ou subsecção própria e curta, em geral dentro das experiências, **separada por área ou por tarefa** quando há mais do que uma.
- Uma tabela com cada fonte: origem com citação, tamanho, período, para que tarefa serve.
- **Uma figura que mostre como são os dados**: proporção das classes, distribuição no tempo, por categoria ou por origem. Vários gráficos pequenos juntam-se numa só figura com painéis (a), (b) e (c), em vez de uma figura para cada um.
- O protocolo diz como se dividem treino, validação e teste, o que garante que o teste não entra em nenhuma escolha, e o que foi filtrado.

## 7. Resultados

- **As métricas de todos os modelos ou métodos comparados**, e não só do melhor, numa tabela com os mesmos dados de teste e uma linha de base simples. As configurações testadas dizem-se em número, com a escolhida identificada.
- **Pelo menos uma figura de resultados** quando mostra o que a tabela não mostra: matriz de confusão, curva ROC ou precisão-recall, evolução no tempo, comparação de custos. Os modelos comparados aparecem juntos, com os mesmos eixos.
- A métrica é explicada pelo problema: com classes desequilibradas, a exatidão sozinha não chega.
- **Cada número do artigo é confirmado no ficheiro de resultados** (CSV, notebook, registo da execução), incluindo os do resumo, da introdução e da conclusão. Um número sem origem é uma `[Dúvida]`.
- Valores assumidos (custos, horas, pesos) são declarados como tal, com análise de sensibilidade quando mudam a conclusão.
- Os resultados são discutidos: o que explicam, onde falham, e como se comparam com o estado da arte.

## 8. Figuras e tabelas num artigo

- Um gráfico de dados ou de resultados é gerado a partir dos ficheiros reais, com um script guardado. Nunca é desenhado à mão nem com valores estimados.
- Formato vetorial (PDF, EPS ou SVG), com letra legível no tamanho em que é impresso.
- A legenda explica cada painel, e a figura percebe-se sem ler o texto todo.
- O mesmo número não aparece numa tabela, numa figura e no texto. Fica onde se lê melhor, e o texto diz o que significa.

## 9. O que verificar num artigo

A seguir à `checklist.md`, por esta ordem, com a contagem por ponto:

1. **Limite e formato**: páginas usadas contra o máximo (12 por omissão), tamanho do resumo, níveis de título, sem anexos, dados dos autores.
2. **Introdução**: objetivos presentes e em texto corrido, contribuições, organização do artigo certa, declaração de utilização de IA no fim.
3. **Títulos**: cada um percebe-se sozinho, é académico e não tem nomes de cadeiras. O mesmo em legendas e figuras.
4. **Referências**: quantas dentro da janela de cinco anos, canónicas justificadas, preprints por trocar.
5. **Estado da arte**: separado por técnica, uma tabela por método em cada área, cada decisão da solução sustentada, lacunas e trabalho futuro no fim.
6. **Equilíbrio**: o rácio entre áreas e a parte do estado da arte, em páginas ou palavras.
7. **Dados**: separados por área, com tabela, figura e protocolo.
8. **Resultados**: métricas de todos os métodos comparados, linha de base, figura, e os números confirmados nos ficheiros.
9. **Conclusão**: existe, com um ou dois parágrafos, e responde aos objetivos.

Uma falta nos pontos 2, 3, 5, 7, 8 ou 9 é uma `[Sugestão]` com o texto ou o título proposto sempre que o material existir, e uma `[Dúvida]` quando só o utilizador o tem.
