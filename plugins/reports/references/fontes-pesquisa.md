# Fontes para pesquisa bibliográfica

Lista de sítios usada pela skill `literature-search`. A ordem conta: primeiro as fontes abertas, que dão volume e metadados fiáveis, depois os motores e as bases que pedem sessão, por fim as ferramentas que ajudam a descobrir artigos mas não são fonte de nada.

**Sessão iniciada.** Quando uma fonte pede login (b-on, IEEE com acesso institucional, ResearchGate, Elicit, Consensus, Scopus, Web of Science, ACM), abre-se no Chrome do utilizador pela extensão Claude in Chrome e pede-se ao utilizador que entre. A skill espera que ele diga que já entrou. Nunca se salta uma fonte por pedir login, nunca se escrevem palavras-passe e nunca se resolve um CAPTCHA: nesses casos o utilizador faz esse passo e a pesquisa continua a seguir.

**Colunas:** *Sessão* diz se é preciso login; *Quando* diz se a fonte é sempre usada ou só para certas áreas.

## 1. Fontes abertas com API (sem login)

São as primeiras a usar: devolvem metadados estruturados, filtram por ano e por tipo, e servem para confirmar DOIs.

| Fonte | Endereço | Sessão | Quando | Para quê |
| :--- | :--- | :--- | :--- | :--- |
| OpenAlex | https://openalex.org (API: https://api.openalex.org/works) | Não | Sempre | Índice aberto com centenas de milhões de trabalhos. Filtros `publication_year:>AAAA`, `type:article`, `is_retracted:false`, ordenação por `cited_by_count` ou `publication_date` |
| Semantic Scholar | https://www.semanticscholar.org (API: https://api.semanticscholar.org/graph/v1/paper/search) | Não | Sempre | Pesquisa com filtro de ano (`year=2021-`) e de tipo (`publicationTypes=JournalArticle,Conference`); os `externalIds` ligam um preprint do arXiv à versão publicada (DOI, DBLP) |
| Crossref | https://search.crossref.org (API: https://api.crossref.org/works) | Não | Sempre | Confirmar que o DOI existe e que título, autores, ano e revista batem certo; ver retratações (no registo do próprio artigo, a relação `updated-by` com tipo `retraction`, `withdrawal` ou `removal`; o campo `update-to` está na nota de retratação, não no artigo retratado) |
| DBLP | https://dblp.org (API: https://dblp.org/search/publ/api) | Não | Informática | Bibliografia de informática por conferência e revista; mostra se um preprint foi publicado e onde |
| Unpaywall | https://unpaywall.org (API: https://api.unpaywall.org/v2/DOI) | Não | Sempre | Encontrar uma versão de acesso aberto legal de um artigo com DOI |
| CORE | https://core.ac.uk | Não | Sempre | Texto integral de repositórios de acesso aberto |
| DOAJ | https://doaj.org | Não | Sempre | Revistas de acesso aberto com revisão por pares; útil para confirmar que uma revista aberta é séria |

## 2. Motores e bases indicados pelo utilizador

| Fonte | Endereço | Sessão | Quando | Para quê |
| :--- | :--- | :--- | :--- | :--- |
| Google Scholar | https://scholar.google.com/schhp?hl=pt-PT | Não (pode pedir CAPTCHA) | Sempre | Cobertura mais larga. Usar "Desde AAAA" (parâmetro `as_ylo=AAAA`) e ver para lá da primeira página, porque o topo é dominado por artigos antigos muito citados. "Ordenar por data" (`scisbd=1`) só mostra o último ano |
| RCAAP | https://www.rcaap.pt | Não | Sempre | Repositórios científicos de acesso aberto de Portugal: teses, dissertações e artigos de autores portugueses, com texto integral |
| b-on | https://www.b-on.pt | Sim (login institucional) | Sempre | Biblioteca do conhecimento online: texto integral de editoras (IEEE, ACM, Elsevier, Springer, entre outras) e Web of Science, através da instituição |
| ResearchGate | https://www.researchgate.net | Sim, para ler texto integral | Sempre | Texto integral partilhado pelos autores e perfis de investigadores. Confirmar sempre a versão publicada (DOI) e não a versão carregada |
| WorldCat | https://search.worldcat.org/pt | Não | Livros | Livros e obras de referência, e em que biblioteca existem |
| IEEE Xplore | https://ieeexplore.ieee.org | Sim, para texto integral (acesso institucional, também via b-on) | Engenharia e informática | Revistas e conferências IEEE; filtros de ano e de tipo (Journals, Conferences) na barra lateral |
| Elicit | https://elicit.com | Sim | Sempre | Assistente de IA que encontra artigos e extrai dados. Só para descobrir: cada artigo que devolve é confirmado na origem e o resumo dele nunca é usado como conteúdo |
| Consensus | https://consensus.app | Sim | Sempre | Motor de IA que responde com artigos. Mesma regra que o Elicit: descobrir, nunca citar o resumo |

## 3. Outras bases académicas

| Fonte | Endereço | Sessão | Quando | Para quê |
| :--- | :--- | :--- | :--- | :--- |
| ACM Digital Library | https://dl.acm.org | Sim, para alguns textos (acesso institucional) | Informática | Revistas e conferências ACM. Grande parte já está em acesso aberto |
| Scopus | https://www.scopus.com | Sim (acesso institucional) | Se a instituição tiver | Índice com filtros finos, métricas de citação e de revista |
| Web of Science | https://www.webofscience.com | Sim (acesso institucional, via b-on) | Se a instituição tiver | Índice com revistas selecionadas e fator de impacto |
| ScienceDirect | https://www.sciencedirect.com | Sim, para texto integral | Conforme a área | Revistas Elsevier |
| SpringerLink | https://link.springer.com | Sim, para texto integral | Conforme a área | Revistas, livros e atas Springer (incluindo LNCS) |
| SciELO | https://scielo.org | Não | Trabalhos em português ou espanhol | Revistas de acesso aberto da Ibero-América e de Portugal |
| PubMed | https://pubmed.ncbi.nlm.nih.gov | Não | Saúde e ciências da vida | Literatura biomédica; filtro de ano e de tipo de artigo |
| BASE | https://www.base-search.net | Não | Sempre | Motor sobre milhares de repositórios académicos, com filtro de acesso aberto |
| The Lens | https://www.lens.org | Não para pesquisar | Conforme a área | Artigos e patentes ligados; útil em engenharia |

## 4. Ferramentas de descoberta por citações

Servem para seguir as citações a partir de um artigo bom ("quem cita este artigo, e quem ele cita") e encontrar trabalhos recentes da mesma linha. Nenhuma é fonte: o artigo encontrado confirma-se sempre na origem.

| Ferramenta | Endereço | Sessão | Para quê |
| :--- | :--- | :--- | :--- |
| Connected Papers | https://www.connectedpapers.com | Sim (plano gratuito com poucos grafos por mês) | Grafo de artigos semelhantes a um artigo de partida; "Derivative works" mostra os mais recentes |
| ResearchRabbit | https://www.researchrabbit.ai | Sim (conta gratuita) | Coleções e mapas de citações, com sugestões de trabalhos posteriores |
| Litmaps | https://www.litmaps.com | Sim (plano gratuito limitado) | Mapa de citações ao longo do tempo; alerta quando sai um artigo novo da linha |
| scite | https://scite.ai | Sim (pago, ou pela instituição) | Mostra se as citações a um artigo o apoiam ou o contestam |

## 5. Verificar antes de usar

| Ferramenta | Endereço | Para quê |
| :--- | :--- | :--- |
| doi.org | https://doi.org | O DOI resolve e aponta para o artigo certo |
| Retraction Watch | https://retractiondatabase.org | O artigo não foi retratado (também visível pela API do Crossref) |

## Preprints a evitar

arXiv, TechRxiv, SSRN, bioRxiv, medRxiv, Preprints.org, Research Square e outros servidores de preprints não passaram por revisão por pares. Um preprint encontrado leva sempre à procura da versão publicada (pelos `externalIds` do Semantic Scholar, pelo DBLP, pelo Crossref ou pelo título exato). Se é antigo, é provável que exista publicado; se não existe, é provável que não tenha passado e fica de fora.
