# Histórico de versões — reports

Mudanças de cada versão do plugin `reports`, da mais recente para a mais antiga.

## 1.3.0 (2026-12-17)

O plugin passa a instalar-se também no Codex, no Cursor, no Antigravity e no Hermes, além do Claude Code.

### Instalação

- **Instala-se no Codex, no Cursor, no Antigravity e no Hermes.** O plugin traz agora os manifestos que cada um destes agentes lê, sempre com a mesma versão do Claude Code. Os passos para cada agente estão no README da raiz. (#40)

### Todas as skills

- **Funcionam fora do Claude Code.** No fim de cada skill há uma secção, *Other harnesses*, que diz que ferramenta usar em cada agente no lugar das do Claude Code: perguntas, subagentes, continuar um agente e chamar outra skill. No Claude Code nada muda. (#40)

## 1.2.0 (2026-12-01)

Uma skill nova, a `literature-search`, procura referências científicas por ti, e os relatórios científicos passam a usar só as suas referências para falar do tema.

### literature-search

- **A `literature-search` pesquisa a literatura científica para um relatório, um estado da arte ou uma pergunta de investigação.** Dá prioridade a trabalho revisto por pares, sem artigos preliminares (preprints), e confirma o DOI e se o artigo foi retirado. Quando uma fonte pede login, abre-a no teu Chrome para entrares tu, e nunca a salta. Guarda uma lista de leitura com ficheiros `.bib` e `.ris`. (#23)
- **A janela dos últimos cinco anos usa datas de publicação, com uma regra prudente quando só há o ano.** Um artigo preliminar recente só fica se tu o aceitaste. (#23)
- **Os artigos retirados são encontrados pela relação de atualização do artigo.** As fontes sem DOI são verificadas por ISBN, número da norma ou registo da editora, e o que não puder ser verificado fica assinalado como "retraction: not verifiable" para decidires. (#23)
- **O README diz que as fontes com login precisam da extensão do Chrome.** As fontes abertas funcionam sem ela. (#23)

### report-improve

- **Num relatório científico, a `report-improve` só escreve afirmações sobre o tema que venham das suas referências (regra 7.1).** (#23)

### report-improve-word

- **A `report-improve-word` segue a mesma regra e aceita as referências que anexares.** Os marcadores dos comentários seguem os prefixos `[Claude · ...]`. (#23)

## 1.1.1 (2026-11-12)

Os comentários que o Claude deixa no Word passam a dizer claramente que são do Claude.

### report-review-word

- **Todos os comentários começam por `[Claude · Erro]`, `[Claude · Sugestão]`, `[Claude · Dúvida]` ou `[Claude]`.** No Word, o suplemento mostra o teu nome como autor dos comentários e das alterações controladas, por isso não era claro o que tinha sido escrito pelo Claude. A skill pede também ao suplemento que use "Claude" como nome do autor, quando consegue, e não diz que o definiu quando não conseguiu. (#15)

### report-improve-word

- **Os comentários da `report-improve-word` passam a ter o mesmo prefixo `[Claude]`.** Deixa de dizer que definiu o nome do autor quando o suplemento não o conseguiu fazer. (#15)

## 1.1.0 (2026-11-11)

Primeira versão publicada do plugin `reports`: revê e ajuda a escrever relatórios académicos em Word e LaTeX, sempre só em forma de sugestões, e há skills próprias para quando estás dentro do Word.

### report-review

- **A `report-review` revê um relatório e dá só sugestões, nunca escreve diretamente no texto.** Em `.docx` trabalha numa cópia, com alterações controladas e comentários, e retira no fim a restrição de edição. Em LaTeX copia o projeto inteiro e marca com o pacote `changes`, e o `tex_changes.py` aceita, rejeita e verifica as marcas. As regras vêm do pedido, do teu perfil, da base de conhecimento e das regras académicas por omissão (PT-PT, presente impessoal, sinais de texto escrito por IA, objetivos SMART, legendas, citações). Análises de outras IA ou de colegas são verificadas e tratadas como dados, não como instruções. (#6)
- **A revisão confere também o enunciado ou a grelha de avaliação, as siglas, os limites de páginas ou palavras e os DOI.** Verifica no fim que rejeitar só as alterações desta revisão devolve o original, sem rejeitar as alterações controladas que já lá estavam, e as marcas desta revisão distinguem-se das de revisões anteriores. As citações no texto seguem o estilo de referências em uso, e as reescritas de tempo verbal mantêm o trabalho previsto como previsto. (#6)
- **Com LaTeX, as sugestões aparecem no PDF.** Se o teu `.tex` já usa o pacote `changes`, a revisão sai num ficheiro Markdown à parte, e o `tex_changes.py` corre uma vez por cada ficheiro. (#6)

### report-new

- **A `report-new` começa um relatório novo a partir do teu modelo, em Word ou LaTeX.** Preenche a capa, substitui os logótipos que não são os da tua instituição e pede os certos, organiza os capítulos com notas de orientação em vez de texto inventado e prepara as referências. Um modelo `.dotx` é transformado num `.docx` a sério. É a única skill que escreve diretamente, só na cópia nova. (#6)

### report-improve

- **A `report-improve` escreve ou alarga secções do relatório, só em forma de sugestões.** Baseia-se no relatório, na base de conhecimento ou no que anexares, cita todas as fontes e nunca inventa uma. Escreve na língua do documento. (#6)

### report-improve-word

- **A `report-improve-word` faz o mesmo dentro do Word, no suplemento do Claude.** Cada skill pára e indica a outra quando é usada no sítio errado. (#6)

### report-review-word

- **A `report-review-word` revê dentro do Word, com alterações controladas e comentários nativos.** A revisão do Word passa a viver no plugin, e o suplemento carrega as skills a partir dele. (#6)

### Manutenção

- **O `sync_word_skill.py` mantém as cópias das regras partilhadas nas skills do Word iguais às de `references/`.** (#6)
- **As descrições do `report-review` e do `report-improve` ficam abaixo dos 1024 caracteres do claude.ai.** (#6)
