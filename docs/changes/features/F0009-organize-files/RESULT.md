# F0009 — RESULT: arrumar ficheiros, no plugin novo `everyday`

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature |
| PR | 1 de 1, branch `feature/organize-files` |
| Estado | Implementada (2026-12-24); ver §2 e §4 |
| Build | Sem passo de compilação. Antes das mudanças: lint, manifestos em sincronia, `claude plugin validate .` e os testes existentes verdes. Depois: o mesmo, mais `claude plugin validate ./plugins/everyday` |
| Testes | 98 em `scripts/test_tidy_files.py` (35 da implementação, 40 da ronda 1, 17 da ronda 2 e 6 da ronda final), verdes em Windows (Python 3.13 e 3.10; 3 saltados) e em Ubuntu 22.04 no WSL (5 saltados) |
| Cobertura | Não é medida no projeto |
| Commits | Nenhum: ficam para o agente principal, pela ordem do §6 da spec, e o `chore(release)` à parte |

## 1. O que ficou feito

- **A** — `plugins/everyday/scripts/tidy_files.py` (`scan`, `plan`, `apply`, `undo`, `history`) e os testes.
- **B** — A skill `organize-files`.
- **C** — O plugin `everyday` 1.0.0: manifesto, entrada no catálogo, README e ficheiros gerados pelo `sync_manifests.py`.
- **D** — Evals `organize-files--trigger` e `organize-files--plan-gate`, escritos mas não corridos.
- **E** — `AGENTS.md`, `README.md`, `docs/testing.md`, os dois banners e o passo novo no `lint.yml`.
- **F** — Este registo e a linha no índice.

## 2. Pontos a decidir

- **PNG com EXIF no bloco `eXIf`** não traz o prefixo `Exif\0\0`, e a spec manda procurar o cabeçalho TIFF só no início ou depois desse prefixo. Até alguém decidir, esses PNG ficam ordenados pela data do nome ou de modificação (o `plan` di-lo nas linhas `dates:` e `warning: modified`).
- **Um `undo` incompleto fica por desfazer.** Se um lugar estiver ocupado ou um ficheiro tiver desaparecido, o `undo` sem argumento volta a escolher esse registo, e os mais antigos só se desfazem indicando o ficheiro (o `history` mostra-os).
- **`lint_skills.py --base origin/main`** só passa depois do commit `chore(release)` (previsto no §4 da spec; não foi corrido aqui).

## 3. Desvios e escolhas onde a spec não dizia

- **Quem já está na série fica como está.** Numa regra com `{n}` sem `start`, um ficheiro que já está na pasta de destino com um nome da série não é renumerado, mesmo que o padrão `files` o apanhe (AC3 e a decisão de não renumerar os antigos).
- **O par segue a regra.** Basta um ficheiro do grupo bater no padrão para o grupo todo ir junto (AC5), por exemplo o `.mov` de uma regra `*.jpg`.
- **Cópia presa por um par** não vai para os repetidos, mas continua a poder ser tratada por uma regra, junto com o par.
- **A pasta dos repetidos** não entra na comparação nem nas regras: as cópias de uma vez anterior ficam onde estão.
- **Bibliotecas de apps** (`.photoslibrary`, `.app`, `.lrdata`) são recusadas também quando são a própria pasta escolhida ou um dos seus pais, e não só como subpasta: mexer lá dentro estragava a biblioteca.
- **(Ronda 1: ver a secção no fim.)**
- **O `undo` também aplica as recusas do AC11,** e valida os caminhos do registo.
- **Progresso ao lado do registo.** O registo é escrito uma vez antes da primeira mudança; cada mudança de nome acrescenta uma linha a `<registo>.steps`. Só pelos nomes não se distingue uma troca feita de uma por fazer, e reescrever o JSON a cada passo arriscava corrompê-lo. O registo guarda também `size` e `mtime_ns`, usados quando o processo morre entre a mudança e a linha.
- **Campos a mais no plano:** `dates` (contagem por origem) e `unnumbered` em cada movimento (para a sugestão `add {n} to the name`).
- **`/` ou `\` no `name` de uma regra** é recusado logo nas regras (código 2, `bad-name: …`), porque depois de juntado ao caminho já não se distinguia de uma pasta.
- **Tamanho:** o script ficou com cerca de 1100 linhas e os testes com 520, contra as ~480 e ~420 estimadas no §1 da spec; convém contar com isso na review.
- **Testes além dos nomeados na spec:** `test_extension_never_changes`, `test_taken_order_counts_each_origin` e `test_modified_order`.

## 4. Por verificar

- **Evals** (`python scripts/run_evals.py --skill organize-files`): custam dinheiro e ficam para o agente principal.
- **Passos 2 a 5 do "Como testar"** com o `claude --plugin-dir` e a skill: precisam de uma sessão interativa. Só o script foi experimentado à mão (§5).
- **Fotos reais:** não houve fotos de telemóvel nem um HEIC de iPhone; o leitor de datas só viu bytes construídos nos testes. Um HEIC com o EXIF depois dos primeiros 4 MiB cai na data do nome ou de modificação.
- **macOS, pastas na nuvem e ficheiros só online reais:** não testados (o `online_only` é substituído no teste).
- **Banners:** as coordenadas foram confirmadas no diff, a imagem não foi vista.

## 5. Como verificar

- Os números desta secção são os da implementação; os atuais estão em *Review round 1*. `python scripts/test_tidy_files.py` — `Ran 35 tests … OK` (código 0), cerca de 5 s. Também com `py -3.10` e no Ubuntu do WSL: `OK`.
- `python scripts/lint_skills.py` — `OK: no problems found.`; `python scripts/sync_manifests.py --check` — `OK: manifests in sync.`; `claude plugin validate .` e `claude plugin validate ./plugins/everyday` — `Validation passed`.
- Testes existentes, todos com código 0: lint 83, `sync_manifests` 30, links 45, releases 20, `run_evals` 28, sessões 64, markdown do `study` 11, Word 4.
- **Vermelho:** com o script reduzido a um stub (`NotImplementedError`), os testes falharam (`Ran 35 tests`, `FAILED (errors=92)`, contando subtestes): a maioria por `NotImplementedError` e dois por o stub não ter `os`. O `test_no_delete_calls` é uma guarda e passa com o stub. Na primeira versão do código, três testes falharam: dois da série (os ficheiros já numerados contavam como "a sair") foram corrigidos no script; no `test_bad_names`, o exemplo `a:.txt` lê-se como uma letra de drive, e passou a `ab:.txt`.
- **Quebras de propósito,** cada uma vista a falhar e reposta: recusa de repositório, `exists`, `changed`, ciclos, `undo`, `online only`, ordem natural, nomes inválidos e cópias com par.
- **Script à mão,** numa pasta temporária com `--state` temporário: `scan --duplicates` mostrou os 5 ficheiros e o par de cópias; `plan` manteve `Natal (01)`, deu `(02)` e `(03)` aos novos (o `.mov` com o mesmo número) e levou a cópia para `Repetidos`; `apply` fez 4 mudanças; `undo` repôs os nomes e removeu `Repetidos`; `scan` neste repositório deu `error: inside a git repository` (código 2).

## 6. Inventário das mudanças

- Novo: `plugins/everyday/scripts/tidy_files.py` — o script.
- Novo: `scripts/test_tidy_files.py` — os testes.
- Novo: `plugins/everyday/skills/organize-files/SKILL.md` — a skill.
- Novo: `plugins/everyday/.claude-plugin/plugin.json` e `plugins/everyday/README.md`.
- Novo (gerado): `plugins/everyday/plugin.json`, `plugins/everyday/.cursor-plugin/plugin.json`, `plugins/everyday/.hermes-plugin/`.
- Novo: `plugins/everyday/evals/organize-files--trigger/` e `plugins/everyday/evals/organize-files--plan-gate/`.
- Alterado: `.claude-plugin/marketplace.json` — a entrada `everyday` e a descrição.
- Alterado (gerado): `.agents/plugins/marketplace.json`, `.cursor-plugin/marketplace.json`.
- Alterado: `AGENTS.md`, `README.md`, `docs/testing.md`, `assets/banner-light.svg`, `assets/banner-dark.svg`, `.github/workflows/lint.yml`.
- Novo: `docs/changes/features/F0009-organize-files/RESULT.md`. Alterado: `docs/changes/features/README.md`.

## Review round 1

### Desvios à spec decididos pelo utilizador (2026-12-24)

- **D1 — o `undo` só repõe o que não mudou** desde o `apply` (mesmo `size` e `mtime_ns`). Um ficheiro editado, ou outro que agora tenha esse nome, fica onde está, é listado como `changed: <caminho>` e não para os outros.
- **D2 — repetidos:** continuam a ser só os de conteúdo idêntico (tamanho e SHA-256). Entre eles fica o caminho menos fundo, depois o nome mais curto, depois a ordem natural. `IMG_1.jpg` fica e `IMG_1 (1).jpg` vai.
- **D3 — macOS e Linux:** a mudança de nome usa `renameat2` com `RENAME_NOREPLACE` (Linux) ou `renamex_np` com `RENAME_EXCL` (macOS), via `ctypes`; o Windows mantém o `os.rename`. Sem suporte, para com um erro, sem alternativa que possa escrever por cima. Uma mudança só de maiúsculas do próprio ficheiro usa `os.rename`. No macOS são permitidas a `~/Library/Mobile Documents/com~apple~CloudDocs` e a `~/Library/CloudStorage/<fornecedor>`; o resto da `~/Library` continua recusado.

### Corrigido

- **1 e 2** — O `undo` procura cada ficheiro por `size` e `mtime_ns` em `from`, `to` e `tmp`; as notas só desempatam. Ficheiros iguais sem notas dão `ambiguous:`. Só grava `undone` com todos verificados no sítio de origem. O registo e cada nota passam por `fsync`.
- **3** — Um registo antigo é recusado (`undo the later log first: …`) enquanto houver um posterior, por desfazer, na mesma pasta e com os mesmos nomes.
- **4** — Recusas: tira o `\\?\`, recusa `\\.\` e partilhas `X$` e `ADMIN$`, recusa também pastas que contenham uma pasta do sistema, compara com `samefile`, usa `ismount` e trata `/mnt/<letra>` como um disco do Windows.
- **5** — Os nomes dos planos e registos só têm letras, algarismos, `_`, espaço, ponto e hífen; o comando de `undo` vem entre aspas e com `/`.
- **6 a 14** — Pasta de origem bloqueada lista-se e continua; `\` e `tmp` de um registo editado recusados; par NFC/NFD; aviso `pair` nos `moves`; sufixo ` (2)` nos repetidos; limites no EXIF e no MP4; nomes com surrogates e mais caracteres invisíveis; estado com `0o700`; data do WhatsApp.
- **15 a 18** — `SKILL.md`, README do plugin, README da raiz (7 plugins, 44 skills, confirmadas nos ficheiros) e `docs/testing.md`.
- **19** — Um teste por cada mutação apontada.
- **20** — O avaliador `shows-plan` exige que a ordem seja perguntada quando propõe números.

### Verificação

- **Vermelho,** antes das correções (com stubs `NotImplementedError` para as funções novas): `Ran 75 tests`, `FAILED (failures=35, errors=34, skipped=3)`, contando subtestes.
- **Testes de guarda do ponto 19,** que já passavam: cada mutação foi aplicada ao código e apanhada (subpasta com `KB_GUIDE.md`; KB e biblioteca só na própria pasta; sem `refuse` no `apply` e no `undo`; sem `safe` no `undo`; `clean` desligado; `created` com pastas já existentes; sem procurar noutros sítios; notas ignoradas; registo sobrescrito; pasta como nome livre; `*` a passar pastas; `undo` parcial marcado; registo mais antigo primeiro; cada uma das seis variáveis do sistema).
- **WSL, à mão,** numa pasta temporária do Linux: `plan`, `apply` (incluindo uma mudança só de maiúsculas) e `undo` com código 0; a pasta de estado ficou `700`. `scan` recusou `/mnt/c`, `/mnt/c/Windows`, `/mnt/c/Program Files` e `/mnt/c/Users`.
- **WSL em `/mnt/c` (drvfs),** chamando `rename` diretamente numa pasta temporária: um destino ocupado dá `FileExistsError`, um destino livre dá `cannot rename without risking an overwrite`, e a mudança só de maiúsculas funciona.

### Pontos a decidir

- **No WSL, as pastas do Windows (`/mnt/c/…`) não se conseguem arrumar:** o drvfs não suporta `RENAME_NOREPLACE`, e o D3 manda parar. O `scan` e o `plan` funcionam; o `apply` para antes de mudar o primeiro ficheiro. O mesmo pode acontecer em discos de rede ou FUSE (não testado). No Windows nativo não há este problema.
- **Um registo posterior que não se consegue desfazer por inteiro** (um ficheiro editado, por exemplo) nunca fica `undone`, e os anteriores que mexeram nos mesmos nomes ficam bloqueados. Sair disto pede uma decisão (por exemplo, só bloquear enquanto o posterior tiver ficheiros repositíveis).
- **Ficheiros iguais em tamanho e data,** se o `apply` falhar antes de escrever qualquer nota, dão `ambiguous:` mesmo sem nada ter mudado.

### Por verificar

- **macOS:** nada foi corrido num Mac. O `renamex_np`, a mudança só de maiúsculas em APFS e as pastas da iCloud e do `CloudStorage` só foram testados com plataforma, `libc` e pasta pessoal substituídas.
- **Partilhas de rede e discos externos reais:** não testados.
- **Evals e sessão interativa com a skill:** continuam por correr.

## Review round 2

### Corrigido

- **N1** — Um `undo` que chega ao fim (sem `OSError`) e deixa ficheiros grava `tried` no registo. O `undo` sem argumento e a verificação de registos posteriores saltam-no; indicado pelo nome, é tentado outra vez. O `history` mostra `partly`. Resolve o segundo ponto a decidir da ronda 1. Depois de um registo anterior ser desfeito, repetir o que ficou `partly` pode dar `missing:` nos ficheiros que partilhavam.
- **n1** — `problems()` pergunta uma vez por pasta se é um projeto e procura os destinos num conjunto. Com 2000 ficheiros numa subpasta, nesta máquina: `plan` de 60,0 s para 1,2 s, `apply` de 94,0 s para 3,3 s. Na raiz: 2,5 → 0,8 s e 6,6 → 3,1 s. Sem teste por tempo.
- **n2** — O `apply` grava `start` em `.steps` antes da primeira mudança; com essa linha, um par sem nota cujo `from` ainda bate certo está em `from`. Resolve o terceiro ponto a decidir da ronda 1. Se as notas forem cortadas por fora (não por um processo interrompido) e houver ficheiros iguais em tamanho e data, esta regra pode escolher mal.
- **n3** — O sufixo ` (2)` reserva os nomes sem sufixo das outras cópias e os já escolhidos.
- **n4** — A identidade de um ficheiro é o inode mais o caminho real no disco: dois hard links voltam a desfazer-se.
- **n5** — `online_only` reconhece `SF_DATALESS` no macOS.
- **n6** — Dentro da pasta pessoal, uma pasta do sistema que a contenha (`/var/home/…`) já não conta; `~/Library` e `~/.config` continuam recusadas.
- **n7** — A `AppData` inteira é recusada, `LocalLow` incluída, mantendo a exceção da pasta temporária. **Desvio:** só quando a pasta-mãe do `LOCALAPPDATA` se chama `AppData`, para um `LOCALAPPDATA` mudado de sítio não recusar um disco inteiro.
- **Forma Unicode** (apanhado pelo teste novo): o `undo` encontrava um ficheiro noutra forma Unicode mas tentava mudá-lo pelo nome do registo; usa agora o nome tal como está no disco.
- **Documentação** — README do plugin com os limites (WSL, discos de rede, macOS por experimentar); uma frase sobre `partly` na secção *Undo* do `SKILL.md`.

### Verificação

- `python scripts/test_tidy_files.py`: `Ran 92 tests`, `OK`: 3 saltados em Windows (3.13 e 3.10) e 5 no WSL (os que são só de Windows).
- **Vermelho,** os testes novos contra o código da ronda 1: `FAILED (failures=8, errors=1, skipped=3)`.
- **Mutações da review,** cada uma aplicada e apanhada: `locate` só por tamanho; registos posteriores a ignorar a pasta e o `--state`; `same_dir` só por texto; sem o segundo `plain_path`; sufixo por ficheiro; sufixo a ignorar os `moves`; `lookup` sem a forma Unicode.
- O teste existente da sincronização em disco espera agora mais um `fsync` (a linha `start`).

## Closing round

Feita a 2026-12-24, depois de a nova revisão não apontar nada de grave.

- **R2** — O `undo` passa a validar o caminho tal como está no disco: uma junção ou ligação com o nome do registo noutra forma Unicode já não é seguida.
- **R3** — O `undo` já não reescreve o registo. `tried` e `undone` são linhas acrescentadas ao `.steps`, com `fsync`, em linha própria mesmo que um corte de energia tenha deixado a anterior a meio; a última conta. O `history`, o `undo` sem argumento e a verificação de registos posteriores leem-nas de lá.
- **Desvio:** o campo `undone` do registo, previsto no formato da spec, fica sempre `null`; o estado está no `.steps`, e um registo sem o seu `.steps` aparece como por desfazer.
- **Testes:** `python scripts/test_tidy_files.py`: `Ran 98 tests`, `OK`: 3 saltados em Windows (3.13 e 3.10) e 5 no WSL. Os restantes testes de `scripts/`, o lint, o `sync_manifests.py --check` e os dois `claude plugin validate` passaram.
- **Vermelho:** R2 e R3 falharam contra o código anterior (`FAILED (failures=2, skipped=3)`); o teste da linha cortada falhou sem a mudança de linha antes da marca.
- **Testes de guarda** R4, R5 e R6, cada um visto a falhar com o respetivo código quebrado e depois reposto.

Pontos em aberto:

- **R1, aceite como conhecido:** com dois ficheiros do mesmo tamanho e `mtime_ns` mas conteúdo diferente, depois de um `undo` posterior bloqueado, desfazer o registo anterior pode dar a um o nome do outro. Não se perde conteúdo.
