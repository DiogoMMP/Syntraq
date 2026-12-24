# `everyday` — Dia a dia

[![versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FDiogoMMP%2FSyntraq%2Fmain%2Fplugins%2Feveryday%2F.claude-plugin%2Fplugin.json&query=%24.version&label=vers%C3%A3o)](../../CHANGELOG.md)

Parte do [Syntraq](../../README.md) — *Power up your agents*.

Tarefas do dia a dia que não são código: por agora, arrumar os ficheiros de uma pasta (fotos, vídeos, digitalizações, faturas, transferências, material de uma cadeira).

## Instalação

```text
/plugin marketplace add DiogoMMP/syntraq
/plugin install everyday@syntraq
```

Noutros agentes (Codex, Cursor, Antigravity, Hermes), vê a [Instalação no README da raiz](../../README.md#outros-agentes).

Precisa de Python 3.9 ou mais recente; não instala mais nada.

## Skills

| Skill | O que faz |
| :--- | :--- |
| [`organize-files`](skills/organize-files/SKILL.md) | Arruma os ficheiros de uma pasta: nomes, numeração (`Natal (01)`), pastas e repetidos; mostra tudo antes, permite desfazer e nunca apaga |

## Em detalhe

<details>
<summary><b><code>organize-files</code></b> — Arruma os ficheiros de uma pasta</summary>

Lê a pasta sem mexer em nada, diz o que encontrou e propõe um padrão a partir dos nomes que já existem. Quando há numeração, pergunta sempre a ordem (data em que a fotografia foi tirada, nome atual ou data de modificação) e continua a série onde ela parou. Uma fotografia e o seu vídeo, RAW ou ficheiro `.xmp` ficam com o mesmo nome. Pode criar pastas, mover e juntar as cópias exatas numa pasta à parte. Antes de mudar mostra antes → depois e espera um sim; depois, "desfaz a arrumação" repõe os nomes e as pastas dos ficheiros que não mudaram entretanto (os outros ficam como estão e são listados). Nunca apaga nem escreve por cima, e recusa repositórios de código, knowledge bases, projetos e pastas do sistema.

As mudanças são feitas por [`scripts/tidy_files.py`](scripts/tidy_files.py). Os planos e os registos, que têm nomes dos teus ficheiros, ficam em `~/.syntraq/organize-files/`, nunca na pasta arrumada.

**Limites:** no WSL não se conseguem arrumar pastas nos discos do Windows (`/mnt/c`), porque o sistema não garante que nada é escrito por cima: usa a skill a partir do Windows. O mesmo pode acontecer em alguns discos de rede. O suporte para macOS ainda não foi experimentado num Mac real.

→ [`SKILL.md`](skills/organize-files/SKILL.md)

</details>

## Versões

As mudanças de cada versão estão no [CHANGELOG do Syntraq](../../CHANGELOG.md), em `### everyday X.Y.Z`.
