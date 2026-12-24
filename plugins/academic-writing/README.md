# `academic-writing` — Relatórios, teses e artigos científicos

[![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Facademic-writing%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](../../CHANGELOG.md)

Parte do [Syntraq](../../README.md) — *Power up your agents*.

Relatórios académicos (estágio, tese, trabalhos de cadeira) e artigos científicos, em Word ou LaTeX: começar a partir do teu template, escrever secções e rever. A regra de ouro: **nunca escrevem diretamente no teu texto**. Tudo chega como sugestão e comentário, e és tu a aceitar ou recusar. A única exceção é a `new-manuscript`, que escreve a capa e o esqueleto dos capítulos diretamente, mas só num documento novo criado a partir do template.

## Instalação

```text
/plugin marketplace add DiogoMMP/syntraq
/plugin install academic-writing@syntraq
```

Noutros agentes (Codex, Cursor, Antigravity, Hermes), vê a [Instalação no README da raiz](../../README.md#outros-agentes).

Este plugin chamava-se `reports`, e as skills `report-new`, `report-improve` e `report-review` são agora `new-manuscript`, `improve-manuscript` e `review-manuscript`. No Claude Code, quem o tinha instalado passa para o nome novo quando atualiza o marketplace; nos outros agentes, instala o `academic-writing` e remove o `reports`.

## Skills

| Skill | Onde usas | O que faz |
| :--- | :--- | :--- |
| [`new-manuscript`](skills/new-manuscript/SKILL.md) | Fora do Word | Começa um relatório ou um artigo a partir do teu template: capa, logos certos, esqueleto dos capítulos e referências |
| [`improve-manuscript`](skills/improve-manuscript/SKILL.md) | Fora do Word | Escreve ou desenvolve secções, como sugestão, a partir do relatório, da KB e dos ficheiros que indicares |
| [`improve-manuscript-word`](skills/improve-manuscript-word/SKILL.md) | Dentro do Word | O mesmo sobre o documento aberto (também preenche um template aberto no Word) |
| [`review-manuscript`](skills/review-manuscript/SKILL.md) | Fora do Word | Revê um `.docx` ou projeto LaTeX no disco, com a tua KB e perfil |
| [`review-manuscript-word`](skills/review-manuscript-word/SKILL.md) | Dentro do Word | Revê o documento aberto, por exemplo um ficheiro partilhado no Teams |
| [`literature-search`](skills/literature-search/SKILL.md) | Fora do Word | Pesquisa bibliográfica nas [fontes do plugin](references/fontes-pesquisa.md), com artigos recentes e publicados e DOIs confirmados |

**Qual uso?** Dentro do Word, as `-word`. Fora do Word (Claude Code ou Desktop), as outras: são as que veem a tua KB, o perfil, o template no disco e o LaTeX. Se usares a errada, ela diz-te qual é a certa.

**Fluxo típico:** `new-manuscript` para começar, `literature-search` para as fontes, `improve-manuscript` (ou `-word`) para escrever, `review-manuscript` (ou `-word`) antes de entregar.

**Artigos científicos:** quando o trabalho é um artigo, as skills juntam as [regras de artigo](references/regras-artigo.md): no máximo 12 páginas, declaração de utilização de IA, objetivos dentro da introdução e não numa subsecção, conclusão obrigatória, títulos que se percebem sozinhos e sem nomes de cadeiras, estado da arte por técnica com uma tabela de métodos por área, dados separados por área e com figura, métricas de todos os modelos comparados e equilíbrio entre as áreas. O que os teus docentes pedirem vale mais do que estas regras.

**Trabalhos científicos:** num artigo, estado da arte, tese ou relatório com referências científicas, tudo o que se diz sobre o tema vem só das referências, com citação. Nada do conhecimento geral do modelo; o que nenhuma referência cobre fica como `[Dúvida]` ([regra 7.1](references/regras-academicas.md)).

Todas usam a mesma [lista de verificações](references/checklist.md) e as mesmas [regras](references/regras-academicas.md). Só a `new-manuscript` escreve diretamente, e só num documento novo (capa e esqueleto); as outras só sugerem.

## `new-manuscript`

- Copia o teu template (`.docx`, `.dotx`, `.dotm`, `.docm` ou projeto LaTeX) para um ficheiro novo; o template não é alterado. As macros de um template Word ficam de fora.
- Para um artigo em LaTeX sem template teu, usa o [LNCS da Springer](skills/new-manuscript/templates/lncs/README.md) que vem no plugin, já com o esqueleto de um artigo. O de Word da Springer não vem incluído, porque não traz licença para o redistribuir: descarrega-o e indica o caminho.
- Preenche a capa e confirma os logos: se não forem da tua instituição e curso, retira-os e pede-te os certos.
- Põe os capítulos (do enunciado ou da estrutura típica) com notas `[A preencher]`, nunca texto inventado.
- Referências: pergunta o estilo (IEEE por omissão); com Mendeley deixa a bibliografia ao Mendeley Cite; em LaTeX prepara o `.bib`.

## `improve-manuscript`

- Introdução (problema, objetivos SMART, questões, cronograma, metodologia, uso ético de IA), estado da arte, mapeamento de requisitos, justificação técnica, conclusão, resumo, legendas.
- Tudo como sugestão numa cópia, com comentário a dizer em que se baseia. O que falta (números, datas, decisões) fica como `[Dúvida]`.
- Cada facto de uma fonte leva citação; nunca inventa fontes. Fontes novas para o estado da arte só como sugestão, com o DOI confirmado.

## `literature-search`

- Procura em todas as fontes de [`fontes-pesquisa.md`](references/fontes-pesquisa.md): primeiro as APIs abertas (OpenAlex, Semantic Scholar, Crossref, DBLP), depois Google Scholar, RCAAP, b-on, ResearchGate, WorldCat, IEEE Xplore, Elicit, Consensus e as da tua área.
- Prefere artigos dos últimos 5 anos, filtrando e ordenando por data ou indo além da primeira página. Artigos mais antigos só os canónicos, com a razão escrita.
- Evita preprints (arXiv e afins): procura a versão publicada; se é antigo e não há, fica de fora.
- Se um site pede login, abre-o no teu Chrome pela extensão e pede-te para entrar. Nunca salta o site, nunca escreve palavras-passe nem resolve CAPTCHAs.
- Pré-requisito para as fontes com login: a extensão Claude in Chrome ligada ao Claude. Sem ela (por exemplo em WSL, onde a integração não é suportada), a skill para na primeira fonte com login e pede-te para a ligar; as fontes abertas por API funcionam na mesma.
- Confirma cada DOI e se o artigo foi retratado, e anota o que cada artigo diz de facto. Guarda a lista de leitura com `.bib` e `.ris` (para o Mendeley ou Zotero).

## `review-manuscript`

- Funciona com **Word e LaTeX**. Trabalha sempre numa **cópia**; o original não é tocado.
  - `.docx`: alterações controladas e comentários, que aceitas ou recusas no Word.
  - LaTeX: copia o projeto inteiro e marca com o pacote `changes` (`\replaced`, `\added`, `\deleted`, `\comment`), que aparece a cores no PDF. Aceitas ou recusas todas as sugestões de um ficheiro com [`scripts/tex_changes.py`](scripts/tex_changes.py), corrido uma vez por cada ficheiro alterado, ou uma a uma à mão. Se o teu `.tex` já usar o pacote `changes`, a revisão sai num ficheiro `.revisao.md` à parte, para não misturar com as tuas marcas.
  - PDF: só leitura, com a revisão num ficheiro à parte.
- Regras, por esta ordem: o que pedes no momento, as regras do teu perfil (orientador, curso), o que encontra na tua base de conhecimento, e as [regras académicas por omissão](references/regras-academicas.md).
- Análises de outras IAs ou de colegas são verificadas contra o texto e entram como sugestão com a origem indicada. Nunca como ordem.
- No fim verifica que rejeitar tudo devolve o original e **desliga o "Restringir edição"**.
- Não inventa referências e nunca refere ficheiros locais teus.

## Perfil

Nada pessoal fica neste repositório. Instituição, curso, estilo de referências, template e regras do orientador ficam no teu `AGENTS.md` ou na tua base de conhecimento (chaves `academic-writing.<campo>`; as antigas `reports.<campo>` continuam a valer). Ver [`perfil.md`](references/perfil.md).

## `review-manuscript-word`

- Corre na extensão do Claude para Word, com a tua conta Claude, seja qual for a conta Microsoft do documento.
- Só vê o documento aberto: nada de KB nem disco. As regras do trabalho colam-se na mensagem.
- Alterações controladas e comentários nativos do Word.
- Não consegue desligar o "Restringir edição" por ti: lembra-te de o fazer em Rever, Restringir Edição, Parar Proteção.
- As skills `-word` são autónomas: têm cópias das regras e da lista na própria pasta. Depois de mudar algo em `references/`, corre `python plugins/academic-writing/scripts/sync_word_skill.py` (com `--check` só confirma).

## Versões

As mudanças de cada versão estão no [CHANGELOG do Syntraq](../../CHANGELOG.md), em `### academic-writing X.Y.Z` (até à 1.3.0, `### reports X.Y.Z`).
