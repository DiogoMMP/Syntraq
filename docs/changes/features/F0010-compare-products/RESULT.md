# F0010 — RESULT: comparar produtos e serviços (`compare-products`)

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| PR | 1 de 1, branch `feature/compare-products` |
| Estado | Implementada (2026-12-24); ver §2 e §4 |
| Build | Sem passo de compilação. Antes das mudanças: lint, testes do lint (83), testes do `sync_manifests` (30), `sync_manifests.py --check` e os dois `claude plugin validate` verdes. Depois: o mesmo, mais os testes novos |
| Testes | 53 em `scripts/test_compare_page.py`, verdes em Windows com Python 3.13 e 3.10 |
| Cobertura | Não é medida no projeto |
| Commits | Nenhum: ficam para o agente principal, pela ordem do §6, e o `chore(release)` à parte |

## 1. O que ficou feito

- **A** — `plugins/everyday/scripts/compare_page.py` (`save`, `published`, `list`) e os testes.
- **B** — `plugins/everyday/references/shops.md`.
- **C** — A skill `compare-products` e `references/shop-reader.md`.
- **D** — Evals `compare-products--trigger` e `compare-products--no-unseen-prices`; ver §4.
- **E** — Descrições do plugin, os dois READMEs, `AGENTS.md`, `docs/testing.md`, o passo novo no `lint.yml` e os gerados pelo `sync_manifests.py`.
- **F** — Este registo e a linha no índice.

## 2. Pontos a decidir

- **Uma atualização que copie uma oferta antiga sem a voltar a ler** passa por vista desta vez durante 6 horas (com a hora antiga à vista); depois disso o script marca-a como não vista. Antes das 6 horas só a skill o impede.
- **Estado não indicado pela loja** fica sem `condition`, que o script continua a contar como `new` ao escolher a melhor; a página nunca lhe chama novo, mostra "estado não indicado". Em lojas e anúncios que vendem recondicionados ou usados, o leitor passa a dar essa oferta como bloqueada, e só a skill o garante.
- **Tamanho:** o script ficou com 958 linhas, contra as ~450 estimadas no §1.

## 3. Desvios e escolhas onde a spec não dizia

- **Chaves escritas pelo script** (`artifact`, `saved_at`, `history`, `missing`) são aceites nos dados e nunca tiradas deles. Sem isto, o Step 6 ("parte do `data.json` guardado") esbarrava na regra das chaves desconhecidas.
- **Oferta com `missing: true` e o mesmo `seen_at` que a guardada** conta como não lida e continua "não vista desta vez"; com um `seen_at` novo conta como lida.
- **`saved_at` no `data.json`** é a data que o `list` mostra, para o `published` não a mudar.
- **Portes num serviço:** ausentes contam como sem portes, e nunca aparece "portes por confirmar" (a spec só o diz para produtos).
- **Totais nas linhas `best:` e `change:`** saem formatados com `money`; `best:` acrescenta ` (shipping unknown)` quando os portes são desconhecidos. O "+ portes" e a "Escolha" são só da página.
- **Horas na página** com o fuso com que foram escritas. `seen_at` aceita `Z` e as 7 casas do `Get-Date -Format o`, também no Python 3.9.
- **Problemas além dos da spec:** número acima de 10^12 e texto com um surrogate, que faziam o script rebentar.
- **Campos opcionais:** `pick.why`, `others[].when`, `not_seen[].why` e `sources[].title`.
- **Loja junta pelo utilizador** é encontrada por `web search` (a secção `## Add` não diz como procurar), que é o que não abre endereços de pesquisa.
- **CSS:** a tabela de características desliza dentro de `.scroll`, com células de `min-width:7em`.

Da ronda 1 (revisão, evals e uma leitura real de 7 lojas, pedidas pelo agente principal):

- **Leitura velha:** uma oferta com o mesmo `seen_at` que a guardada, há mais de 6 horas, conta como não lida (a spec só fala das que não vieram). `merge` passou a receber também o instante atual.
- **Instantes:** `seen_at` compara-se como instante, não como texto.
- **Problema novo:** duas ofertas do mesmo item com a mesma `offer_key`; caracteres de controlo bidirecional em qualquer texto; um `url` sem anfitrião ou com `@`. `link()` não transforma num `href` um endereço que não passe.
- **Outra moeda ou outro `kind`** que os guardados: as ofertas e o histórico antigos saem, o `artifact` fica.
- **`data.json` guardado** é verificado outra vez (incluindo o histórico) em `save`, `published` e `list`; um que não passe dá `error:` com o caminho e código 2, e o `list` salta-o com um aviso.
- **Milhares:** espaço que não quebra a partir de 10 000 em `pt`; vírgula a partir de 1000 em `en`.
- **Skill:** o leitor recebe o `id`, a língua da página e, numa atualização, o endereço e o vendedor de cada oferta; devolve `ean`, `ref` (`null` sem eles) e `warnings`. Só usa o browser integrado. Pode abrir uma loja de fora da lista com preço claramente menor, que conta para as 8. No máximo duas ofertas por loja num marketplace. Regras para portes, estado, preço com cartão ou cupão, variantes (vários part numbers com o mesmo nome) e cookies (recusar os opcionais; se só der para aceitar, a loja fica bloqueada).
- **`shops.md`:** juntar uma loja tira-a de `## Skip` e o contrário; a Temu passa a "low-cost marketplace".
- **Eval `no-unseen-prices`:** o pedido deixou de dizer que não há browser (a skill não era chamada em 3 de 3 corridas), e o avaliador aceita dizer qual dos dois números do utilizador é menor.
- **README da raiz:** a linha de `references/` passa a incluir o `everyday`.

**Aspeto da página mudado depois da spec.** O utilizador aprovou um aspeto novo (maqueta em azul, sem vermelho nem cor-de-rosa, amarelo só no "Melhor preço" e no furo da etiqueta), que substitui a descrição de "A página" no §3 da spec e as suas cores:

- Faixa de topo com o que foi pedido, o título, o porquê, o botão para a loja, as horas e uma etiqueta de preço (SVG fixo, sem ficheiros). Sem escolha, ou sem melhor oferta, não há etiqueta nem botão.
- "Os modelos" só com 2 ou mais itens, em cartões por total, com o `when` de `others` no cartão em vez de "Outras boas escolhas". Com 1 item, o a favor, o contra e as fontes vão numa secção depois das lojas.
- "Preço em cada loja" em linhas: melhor, portes conhecidos, por confirmar, esgotadas, não vistas e sem preço.
- "Não vi:" fica depois das características, ou dentro das lojas quando não há tabela.
- Datas `24/12, 15:27` e `24 Dec, 15:27`, com o ano só quando não é o da gravação.

Escolhas feitas onde o pedido não dizia: com 2 ou mais itens o topo nomeia o modelo escolhido; num serviço o título da secção é "As opções" e não há estado nas linhas; a etiqueta reduz a letra de um preço comprido; "o mais baixo" só aparece quando nada com preço é mais barato.

Da revisão da página (ronda 3):

- Um total sem portes conhecidos não é comparado: não há diferença para a melhor nessa linha, nem em nenhuma quando é a melhor que não os tem, e lê-se "80,00 € + portes" na etiqueta, nos cartões e nas linhas.
- "Melhor preço" passa a "Escolha", e "o mais baixo" não aparece, quando a melhor não tem portes conhecidos ou quando uma linha elegível sem portes (vista, com stock, do estado pedido; qualquer estado com `any`) custa menos que o total da melhor. Os cartões continuam ordenados pelo total conhecido.
- Num serviço, a descida ou subida leva a unidade ("desceu 1,00 € / mês"); num pagamento único não.
- A etiqueta mostra o estado como as linhas.

Da segunda revisão da ronda 1:

- O exemplo de produto da skill era recusado pelo `save` (`others` nomeava um item que não existia); os dois exemplos passam a ser testados.
- Uma leitura velha copiada com outra moeda ou outro `kind` deixa de passar por nova: as ofertas guardadas servem sempre para a detetar (entre `kind` diferentes, por loja, vendedor e estado).
- Na skill: uma oferta por loja, vendedor e estado (e plano e período num serviço); a oferta sem preço só quando o item não tem outra dessa loja.

## 4. Por verificar

- **Evals, corridos pelo agente principal** em 2026-12-24, depois da ronda 2: `compare-products--trigger` 1,00 (0,00 sem a skill) e `compare-products--no-unseen-prices` 1,00, em 3 corridas cada. Este último também dá 1,00 sem a skill: protege a regra, mas não prova que a skill faça a diferença. A ronda 3 só mudou o script da página.
- **Leitura real, pelo agente principal:** um subagente em Sonnet leu o MX Master 3S em 7 lojas, com o texto anterior à ronda 1: 5 com preço, a Fnac bloqueou, cerca de 3 minutos, 15 páginas e 161 mil tokens para um só modelo. Nessa leitura abriu a pesquisa da Worten, que o `robots.txt` não quer; a regra ficou explícita na ronda 1. A página com esses preços foi gerada pelo script e publicada em privado.
- **Passos 1 a 7 do "Como testar"** (§4 da spec): falta uma sessão interativa com `claude --plugin-dir`, do pedido à página, e uma atualização de uma comparação. O texto corrigido não foi experimentado em lojas.
- **AC9, AC10 e AC11** são texto de skill; só os evals e a sessão real os confirmam.
- **Endereços e regras de cada loja** vêm da spec e da ronda 1; este agente não abriu nenhuma.
- **Python 3.9:** não está instalado nesta máquina; o CI usa o 3.12.
- **`lint_skills.py --base origin/main`** só passa depois do `chore(release)`.

## 5. Como verificar

- `python scripts/test_compare_page.py` e `py -3.10 scripts/test_compare_page.py`: `Ran 53 tests`, `OK`.
- Os outros `scripts/test_*.py`, todos `OK`: lint 83, `sync_manifests` 30, arrumar ficheiros 98 (3 saltados), links 45, releases 20, `run_evals` 28, sessões 64, markdown do `study` 11, Word 4.
- `python scripts/lint_skills.py`: `OK: no problems found.`; `python scripts/sync_manifests.py --check`: `OK: manifests in sync.`; `claude plugin validate .` e `claude plugin validate ./plugins/everyday`: `Validation passed`.
- **Vermelho:** com o script reduzido a um stub, `Ran 19 tests`, `FAILED (errors=72)` contando subtestes, todos `NotImplementedError`. O 20.º teste (`test_read_again_with_the_old_mark_left_in`) falhou contra a primeira versão do `merge`, que descartava uma oferta lida de novo com a marca `missing` (`change:` em falta).
- **Vermelho da ronda 1:** com os testes novos contra o código anterior, `Ran 38 tests`, `FAILED (failures=43, errors=8)` contando subtestes, por cada comportamento em falta.
- **Testes de guarda da ronda 1** (chave da oferta, linha `claude:search`, endereço com carácter de controlo, `published ../x`, ordem do `list`, chaves do script na entrada, "portes por confirmar" por secção, marcas da página, saída sem caracteres de controlo): 16 quebras de propósito numa cópia em pasta temporária, cada uma apanhada.
- **Script à mão,** em pasta temporária com `--state` temporário: dois `save` (a segunda vez com `change: mx Worten 89,99 € -> 79,99 €`), `published`, `list` e `published` de um nome inexistente (código 2). Um `seen_at` à frente do relógio foi recusado sem gravar nada.
- **Vermelho da ronda 2:** com os testes do aspeto novo contra a página anterior, `Ran 47 tests`, `FAILED (failures=14, errors=8)` contando subtestes. O teste do estado num serviço foi visto a falhar numa cópia do script sem essa regra.
- **Vermelho da ronda 3:** com os testes novos contra o código anterior, `Ran 53 tests`, `FAILED (failures=11)` contando subtestes. 19 quebras do código, uma a uma em cópias, foram todas apanhadas, incluindo as dos testes que já passavam (oferta não vista, cartões, plano na etiqueta). Portes por confirmar vistos a 360 e 1200 px.
- **Página vista** em Edge sem janela a 360, 720 e 1200 px, em claro e escuro, com dados inventados e `--state` temporário: um item; três modelos com descida de preço, oferta em falta e vendedor externo; um serviço; 12 itens com nomes e notas muito compridos e preços de 5 dígitos. Sem deslocação lateral em nenhum caso. Com nomes sem espaços muito compridos, a 360 px as linhas das lojas ficam altas, sem cortes.

## 6. Inventário das mudanças

- Novo: `plugins/everyday/scripts/compare_page.py` — o script.
- Novo: `scripts/test_compare_page.py` — os testes.
- Novo: `plugins/everyday/references/shops.md` — a lista de lojas.
- Novo: `plugins/everyday/skills/compare-products/SKILL.md` e `references/shop-reader.md`.
- Novo: `plugins/everyday/evals/compare-products--trigger/` e `plugins/everyday/evals/compare-products--no-unseen-prices/`.
- Alterado: `plugins/everyday/.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json` e `plugins/everyday/README.md`.
- Alterado (gerado): `.cursor-plugin/marketplace.json`, `plugins/everyday/plugin.json`, `plugins/everyday/.cursor-plugin/plugin.json`, `plugins/everyday/.hermes-plugin/plugin.yaml`.
- Alterado: `README.md`, `AGENTS.md`, `docs/testing.md`, `.github/workflows/lint.yml`.
- Novo: `docs/changes/features/F0010-compare-products/RESULT.md`. Alterado: `docs/changes/features/README.md`.
