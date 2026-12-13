# F0002 — RESULT do PR 6 (fecho): o CHANGELOG passa a ser obrigatório

| Campo | Valor |
| :--- | :--- |
| Tipo | Feature (fecho do registo) |
| PR | 6 de 6 (fases 6.1 a 6.4), branch `feature/plugin-changelogs-6-close` (de `main`, HEAD `4b76073`) |
| Estado | Implementado (fases 6.1 a 6.4), por commitar (sem commit, push nem PR, como pedido) |
| Gate (com linha de base) | Linha de base medida antes de mexer: `python scripts/test_lint_skills.py` 64 testes OK (o spec regista 52 em `fcd811e`; os PRs 1 e 5 e o PR #34 acrescentaram testes); `python scripts/test_release_plugins.py` 8 testes OK; `python scripts/lint_skills.py` OK; `--base origin/main` OK. Depois: ver §5 |
| Testes | `test_lint_skills.py`: 64, nenhum novo; 1 renomeado (`test_changelog_absent_passes` → `test_changelog_missing_fails`, agora espera um problema) e 3 ajustados para montarem um CHANGELOG válido (`base_repo`, `test_main_exit_codes`, `test_main_output_sorted_with_summary`) |
| Commits | Nenhum (proibido). Plano do spec: o lint e os testes, depois `docs/releasing.md` e o fecho do registo |

Branches do F0002, todas de `main`: `feature/plugin-changelogs` (PR 1), `feature/plugin-changelogs-2-release-notes-skill` (PR 2), `feature/plugin-changelogs-3-knowledge-base` (PR 3), `feature/plugin-changelogs-4-study-reports` (PR 4), `feature/plugin-changelogs-5-dev-git-docs` (PR 5), `feature/plugin-changelogs-6-close` (PR 6).

## 1. O que foi fechado

- **L** — O CHANGELOG é obrigatório em todos os plugins:
  - **6.1** `check_changelogs` dá `plugins/<plugin>/CHANGELOG.md: [changelog] missing CHANGELOG.md: add one (format in docs/releasing.md)` (linha 0) a um plugin sem o ficheiro, em vez de o saltar;
  - **6.2** o passo 2 de *Como se lança*, em `docs/releasing.md`, diz que a `commit-push` escreve a secção com a `release-notes` quando sobe a versão, e que também se pode pedir à parte;
  - **6.3** a linha do F0002 em `docs/changes/features/README.md` passa a "implementada", com links para o README e os seis RESULT;
  - **6.4** (aprovada pelo utilizador, ver §3) um emblema da última versão de cada plugin nos READMEs.

## 2. Pontos que precisam de decisão

Factos observados pelo agente principal depois dos merges, registados sem mudar código:

- **(a) Tags e releases criadas.** Depois dos merges dos PRs 3 a 5, a Action `release` criou 49 tags e 49 GitHub Releases: as 48 versões do spec e a knowledge-base 2.4.3, vinda de um PR à parte (#34). `python scripts/release_plugins.py` na `main` diz "Nothing to release.". Consequência: o processo funcionou de ponta a ponta, incluindo o `GITHUB_TOKEN` com `contents: write` (o risco de §5 do spec). A partir daqui, cada versão nova com secção no CHANGELOG ganha tag e release no merge; uma versão sem secção deixa o lint a falhar antes de lá chegar.
- **(b) O GitHub marca `study-v1.3.5` como "Latest".** Todas as releases foram criadas com `--latest=false`, mas essa flag só impede que uma release seja promovida; quando nenhuma é, o GitHub escolhe a mais recente sozinho. O objetivo do spec (nenhuma release "Latest", porque o repositório tem seis plugins independentes) não se pode cumprir no GitHub. Consequência: a página do repositório mostra uma release de um só plugin como "Latest", o que pode enganar quem não vê que há seis. Cada plugin mostra a sua última versão com o emblema da fase 6.4 (filtrado pela sua tag), e a "Latest" que o GitHub escolhe sozinho fica como está. As releases continuam a poder filtrar-se pelo título `<plugin> X.Y.Z`.
- **(c) Uma corrida cancelada.** A corrida da Action para o merge do PR #32 foi cancelada pelo grupo de concorrência do GitHub (só fica uma corrida pendente por grupo). A corrida seguinte criou tudo, por isso nada se perdeu. Consequência: com merges seguidos, uma corrida pode ser cancelada, e a seguinte completa o que faltou porque o script só cria o que falta; se for a última, corre-se à mão em *Actions → release → Run workflow*.
- **A linha de base dos testes não é a do spec.** São 64 e não 52 (ver tabela). Consequência: nenhuma; só o número a comparar mudou.
- **O lint só passa depois deste RESULT existir.** O índice liga `RESULT-PR6.md` e a verificação de links recusa o índice enquanto o ficheiro não existir. Consequência: nenhuma depois de este ficheiro estar no disco (ver §5).

## 3. Desvios do plano aprovado

- **Passo 3 de "Como testar".** Em vez de apagar o CHANGELOG e repô-lo com `git checkout -- <file>`, movi `plugins/study/CHANGELOG.md` para fora do repositório e voltei a pô-lo no sítio. O resultado é o mesmo (o ficheiro não tem alterações no `git status`) e não toca no índice.
- **`base_repo` de `VersionTests`.** O spec manda acrescentar um CHANGELOG válido "aos testes que montam repositórios para outras verificações e chamam `main` ou `check_changelogs`". `test_main_base_runs_versions` usa `base_repo`, por isso acrescentei lá o CHANGELOG, para o teste continuar a medir só o problema `[versions]`. Os outros testes de `VersionTests` chamam `check_versions` e não são afetados.
- **Fase 6.4, fora do spec aprovado.** Aprovada pelo utilizador em 2026-12-13, depois do merge dos PRs 3 a 5. Razão: o GitHub só deixa uma release "Latest" por repositório, por isso, com seis plugins, não consegue marcar a última versão de cada um. A fase acrescenta, em cada `plugins/<p>/README.md`, o emblema `[![versão](https://img.shields.io/github/v/release/DiogoMMP/Syntraq?filter=<p>-v*&label=vers%C3%A3o)](https://github.com/DiogoMMP/Syntraq/releases?q=<p>-v&expanded=true)` numa linha própria logo abaixo do título, e o mesmo emblema no fim da linha de cada `### [`<p>`](…)` da secção *Plugins* do `README.md` da raiz; mais uma frase no passo 4 de *Como se lança*. Sem `display_name=release`, porque com o filtro deixa de encontrar release. O spec não foi editado.
- Nenhum outro desvio.

## 4. Ainda não verificado

- A primeira release feita depois de o CHANGELOG ser obrigatório (um `chore(release)` real, com a `commit-push` a chamar a `release-notes`): só se vê na próxima versão.
- O passo 4 de "Como testar" do PR 2 (`claude --plugin-dir ./plugins/git-workflow` a pedir "escreve as notas da versão 2.4.2 do knowledge-base"): precisa de uma sessão interativa; nenhum PR o correu.
- A revisão humana do texto dos CHANGELOGs (passo 3 do "Como testar" dos PRs 3 a 5): nenhum RESULT regista um revisor independente.
- O `git commit` com o hook de pre-commit e o CI em Linux e macOS: não corridos aqui.
- O emblema a renderizar no GitHub (o utilizador verificou-o: "versão: knowledge-base-v2.4.3" e "versão: study-v1.3.5"): só se vê no GitHub depois do merge.

## 5. Como correr a verificação

Todos na raiz do repositório, depois da última alteração:

- `python scripts/test_lint_skills.py` → `Ran 64 tests ... OK`. Prova que o lint exige o CHANGELOG (`test_changelog_missing_fails`) e que as outras verificações passam com um CHANGELOG válido.
- `python scripts/test_release_plugins.py` → `Ran 8 tests ... OK`. Prova que o script de releases não foi afetado.
- `python scripts/lint_skills.py` → `OK: no problems found.`, exit 0. Prova que os seis CHANGELOGs existem e passam, e que os links do índice resolvem (inclui este ficheiro).
- `python scripts/lint_skills.py --base origin/main` → `OK: no problems found.`, exit 0. Prova que o PR só muda `scripts/`, `docs/` e nenhum plugin, por isso não exige subir versões.
- `python scripts/release_plugins.py` → `Nothing to release.`, exit 0. Prova que não falta nenhuma tag.
- `claude plugin validate .` e `claude plugin validate ./plugins/<p>` para os seis plugins → `Validation passed`, exit 0.
- `--base origin/main` continua OK com os seis READMEs alterados, porque o README de um plugin está isento do salto de versão.

**"Como testar" do PR 6, o que se viu:**

1. `python scripts/test_lint_skills.py` → 64 testes OK.
2. `python scripts/lint_skills.py` → OK com os seis CHANGELOGs (exit 0, depois de este ficheiro existir).
3. Sem `plugins/study/CHANGELOG.md` (movido para fora do repositório), o lint deu `plugins/study/CHANGELOG.md: [changelog] missing CHANGELOG.md: add one (format in docs/releasing.md)` e, além disso, `plugins/study/README.md:146: [links] broken link: CHANGELOG.md` (o link que o PR 5 pôs no README). Ficheiro reposto: sem alterações no `git status`.

## 6. Inventário de alterações

- `scripts/lint_skills.py` — alterado: `check_changelogs` dá o problema `missing CHANGELOG.md` em vez de saltar o plugin sem CHANGELOG.
- `scripts/test_lint_skills.py` — alterado: `changelog_file()` novo; `test_changelog_absent_passes` passa a `test_changelog_missing_fails`; CHANGELOG válido em `base_repo`, `test_main_exit_codes` e `test_main_output_sorted_with_summary`.
- `docs/releasing.md` — alterado: a frase da `commit-push` e da `release-notes` no passo 2 e, na fase 6.4, a frase do emblema no passo 4.
- `README.md` (raiz) — alterado (6.4): o emblema no fim de cada um dos seis cabeçalhos de plugin.
- `plugins/{dev-tools,git-workflow,knowledge-base,project-docs,reports,study}/README.md` — alterados (6.4): o emblema abaixo do título.
- `docs/changes/features/README.md` — alterado: linha do F0002 "implementada", com links, branches e *Em aberto*.
- `docs/changes/features/F0002-plugin-changelogs-releases/RESULT-PR6.md` — novo, este ficheiro.
