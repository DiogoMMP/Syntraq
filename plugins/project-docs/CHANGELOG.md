# Histórico de versões — project-docs

Mudanças de cada versão do plugin `project-docs`, da mais recente para a mais antiga.

## 1.1.0 (2026-12-17)

O plugin passa a instalar-se também no Codex, no Cursor, no Antigravity e no Hermes, além do Claude Code.

### Instalação

- **Instala-se no Codex, no Cursor, no Antigravity e no Hermes.** O plugin traz agora os manifestos que cada um destes agentes lê, sempre com a mesma versão do Claude Code. Os passos para cada agente estão no README da raiz. (#40)

### Todas as skills

- **Funcionam fora do Claude Code.** No fim de cada skill há uma secção, *Other harnesses*, que diz que ferramenta usar em cada agente no lugar das do Claude Code: perguntas, subagentes, continuar um agente e chamar outra skill. No Claude Code nada muda. (#40)

## 1.0.1 (2026-12-12)

Pequena correção: a descrição da skill `docs-tree` fica dentro do limite de 1024 caracteres.

- **A descrição da `docs-tree` deixa de ser cortada.** Fica abaixo dos 1024 caracteres, o limite que o claude.ai aceita. (#25)

## 1.0.0 (2026-11-14)

Primeira versão publicada do `project-docs`, com três skills para a documentação técnica de um projeto: criá-la a partir do código, mantê-la em dia e registar as decisões de arquitetura.

- **`docs-tree`:** gera a árvore de documentação técnica persistente do projeto a partir do próprio código: arquitetura (diagramas, decisões, fluxo de dados), especificação técnica, desenvolvimento e operação, com o índice e o histórico de alterações. A árvore é uma ilustração, sem prefixos numéricos, e nunca substitui uma árvore que já exista. Espera a tua aprovação antes de escrever e guarda o registo de factos fora do repositório. (#18)
- **`update-docs`:** põe a documentação em dia depois de uma mudança, atualizando só as secções que a mudança tocou, a partir de um módulo ou de uma funcionalidade que indiques ou da diferença da branch atual. Conta também o trabalho ainda por guardar no git e deixa de se contradizer nas diferenças só de testes. (#18)
- **`create-adr`:** cria um registo de decisão de arquitetura (ADR) na pasta de ADRs do próprio repositório, numerado a seguir aos existentes e acrescentado ao índice. Segue o nome dos ficheiros, os estados e o formato do índice que o repositório já usa, e ignora as pastas de knowledge base ao procurar ADRs. (#18)
