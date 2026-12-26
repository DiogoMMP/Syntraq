# `everyday` — Dia a dia

[![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Feveryday%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](../../CHANGELOG.md)

Parte do [Syntraq](../../README.md) — *Power up your agents*.

Tarefas do dia a dia que não são código: arrumar os ficheiros de uma pasta (fotos, vídeos, digitalizações, faturas, transferências, material de uma cadeira), comparar produtos e serviços antes de comprar e avaliar o feedback que deram a um trabalho.

## Instalação

```text
/plugin marketplace add DiogoMMP/syntraq
/plugin install everyday@syntraq
```

Noutros agentes (Codex, Cursor, Antigravity, Hermes), vê a [Instalação no README da raiz](../../README.md#outros-agentes).

A `organize-files` e a `compare-products` precisam de Python 3.9 ou mais recente; não instalam mais nada. A `compare-products` precisa também de pesquisa web e de um browser que o agente possa usar.

## Skills

| Skill | O que faz |
| :--- | :--- |
| [`organize-files`](skills/organize-files/SKILL.md) | Arruma os ficheiros de uma pasta: nomes, numeração (`Natal (01)`), pastas e repetidos; mostra tudo antes, permite desfazer e nunca apaga |
| [`compare-products`](skills/compare-products/SKILL.md) | Compara produtos e serviços: escolhe modelos com fontes, vê os preços nas páginas das lojas e publica uma página que se atualiza; nunca compra |
| [`apply-feedback`](skills/apply-feedback/SKILL.md) | Avalia o feedback que deram a um trabalho, ponto por ponto, aplica só o que aprovares e regista o que foi decidido |

## Em detalhe

<details>
<summary><b><code>organize-files</code></b> — Arruma os ficheiros de uma pasta</summary>

Lê a pasta sem mexer em nada, diz o que encontrou e propõe um padrão a partir dos nomes que já existem. Quando há numeração, pergunta sempre a ordem (data em que a fotografia foi tirada, nome atual ou data de modificação) e continua a série onde ela parou. Uma fotografia e o seu vídeo, RAW ou ficheiro `.xmp` ficam com o mesmo nome. Pode criar pastas, mover e juntar as cópias exatas numa pasta à parte. Antes de mudar mostra antes → depois e espera um sim; depois, "desfaz a arrumação" repõe os nomes e as pastas dos ficheiros que não mudaram entretanto (os outros ficam como estão e são listados). Nunca apaga nem escreve por cima, e recusa repositórios de código, knowledge bases, projetos e pastas do sistema.

As mudanças são feitas por [`scripts/tidy_files.py`](scripts/tidy_files.py). Os planos e os registos, que têm nomes dos teus ficheiros, ficam em `~/.syntraq/organize-files/`, nunca na pasta arrumada.

**Limites:** no WSL não se conseguem arrumar pastas nos discos do Windows (`/mnt/c`), porque o sistema não garante que nada é escrito por cima: usa a skill a partir do Windows. O mesmo pode acontecer em alguns discos de rede. O suporte para macOS ainda não foi experimentado num Mac real.

→ [`SKILL.md`](skills/organize-files/SKILL.md)

</details>

<details>
<summary><b><code>compare-products</code></b> — Compara produtos e serviços em várias lojas</summary>

Pergunta só o que falta (uso, orçamento, indispensáveis), escolhe 3 a 5 modelos a partir de análises independentes quando não dizes qual, e lê cada preço na página da própria loja, com vendedor, portes, stock e hora. Recomenda um e publica uma página privada com a comparação; "atualiza a comparação" volta a ver os preços e mostra o que subiu, desceu ou desapareceu. Nos serviços compara planos pelo custo do primeiro ano. Nunca compra, põe no carrinho, inicia sessão nem escreve dados pessoais: dá o link.

As contas, o histórico e a página são feitos por [`scripts/compare_page.py`](scripts/compare_page.py), que não usa a rede. Os dados ficam em `~/.syntraq/compare-products/`. A lista base de lojas está em [`references/shops.md`](references/shops.md); para juntar ou tirar lojas, pede "junta a loja X" ou "tira a loja X", e fica em `~/.syntraq/compare-products/lojas.md`.

**Limites:** a Amazon.es só leva link, porque o seu `robots.txt` não deixa o agente abri-la; algumas lojas podem bloquear ou pedir um CAPTCHA, e ficam listadas como não vistas; os preços mudam, por isso vale a hora em que cada um foi visto.

→ [`SKILL.md`](skills/compare-products/SKILL.md)

</details>

<details>
<summary><b><code>apply-feedback</code></b> — Avalia e aplica feedback, ponto por ponto</summary>

Recebe o feedback de um professor, orientador, colega, cliente ou outra IA e verifica cada ponto no trabalho tal como está agora. Mostra todos numa tabela, com o veredicto (certo, em parte, errado, já feito, por confirmar ou contra uma decisão), a prova e a mudança proposta, e faz uma só pergunta: aplicar os recomendados, escolher pelos números ou não aplicar. Nada muda antes do sim e o original não se perde. Um relatório em Word ou LaTeX, com o `academic-writing` instalado, é marcado numa cópia pela `review-manuscript`. Regista o que foi aceite e recusado, para a ronda seguinte não o repetir: numa knowledge base de pesquisa, em `notes/` e `outputs/`; fora dela, num ficheiro ao lado do trabalho. No fim oferece um rascunho de resposta, que nunca envia.

**Limites:** os comentários de um pull request são da `address-review`, uma revisão de um relatório feita de raiz é da `review-manuscript` e a correção de um exame ou ficha é da `correct-attempt`. Não vai buscar o feedback ao email nem ao Teams. Um `.docx` ou `.pptx` que não consegue editar recebe uma lista com o sítio, o texto atual e o novo.

→ [`SKILL.md`](skills/apply-feedback/SKILL.md)

</details>

## Versões

As mudanças de cada versão estão no [CHANGELOG do Syntraq](../../CHANGELOG.md), em `### everyday X.Y.Z`.
