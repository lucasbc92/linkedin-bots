# linkedin-bots

🇺🇸 [English](#english) | 🇧🇷 [Português (Brasil)](#português-brasil)

## English

### Documentation

- Everything written for readers is in English and Brazilian Portuguese, with the
  same content: the README, the guides in `docs/`, this file, and the
  descriptions on GitHub (releases, pull requests, issues and the repository's
  own). Change both languages together.
- In a file, the languages go under `## English` and `## Português (Brasil)`,
  with the line of flags and links above below the title. Keep the names next to
  the flags: Windows may show a flag as two letters.
- In a description on GitHub, they go under `# 🇺🇸 English` and
  `# 🇧🇷 Português (Brasil)`, without links between them: release pages have no
  heading anchors.
- In English only: specs and plans in `docs/design/`, commit messages, and
  comments in the code.

### Tests

- Run `python -m pytest` and `lint-imports` before every commit. Never use
  `unittest`: only pytest loads the fixture that keeps tests off the real data.
- Never run `connect`, `message` or `withdraw` against a browser as a check. They
  attach to the user's logged-in Chrome and act on real people.
- A new or changed LinkedIn selector needs a test against the saved HTML in
  `tests/fixtures/`.

### Messages and personal data

- The repository is public. Contacts, logs and the user's own messages stay in
  the data directory (`%LOCALAPPDATA%\linkedin-bots` on Windows).
- The messages in `installer/` are sent under other people's names, so they may
  only say what is true of any developer.

### Releases

- Bump `pyproject.toml` on `main`, wait for CI to pass, then push an annotated
  `v*` tag. The release workflow leaves a draft with the installer and the
  executable: check both files, then publish it.
- To try installer changes first, run `release.yml` on a branch without a tag. It
  builds and tests, and publishes nothing.
- Pushing, merging and publishing need the user's confirmation.

## Português (Brasil)

### Documentação

- Tudo o que é escrito para leitores fica em inglês e português do Brasil, com o
  mesmo conteúdo: o README, os guias em `docs/`, este arquivo e as descrições no
  GitHub (releases, pull requests, issues e a do próprio repositório). Mude os
  dois idiomas juntos.
- Num arquivo, os idiomas ficam em `## English` e `## Português (Brasil)`, com a
  linha de bandeiras e links acima logo abaixo do título. Mantenha os nomes ao
  lado das bandeiras: o Windows pode mostrar uma bandeira como duas letras.
- Numa descrição no GitHub, eles ficam em `# 🇺🇸 English` e
  `# 🇧🇷 Português (Brasil)`, sem links entre eles: as páginas de release não têm
  âncoras nos títulos.
- Só em inglês: specs e planos em `docs/design/`, mensagens de commit e
  comentários no código.

### Testes

- Rode `python -m pytest` e `lint-imports` antes de cada commit. Nunca use o
  `unittest`: só o pytest carrega a fixture que mantém os testes longe dos dados
  reais.
- Nunca rode `connect`, `message` ou `withdraw` contra um navegador como teste.
  Eles se conectam ao Chrome logado do usuário e agem sobre pessoas reais.
- Um seletor do LinkedIn novo ou alterado precisa de um teste contra o HTML salvo
  em `tests/fixtures/`.

### Mensagens e dados pessoais

- O repositório é público. Contatos, logs e as mensagens do próprio usuário ficam
  na pasta de dados (`%LOCALAPPDATA%\linkedin-bots` no Windows).
- As mensagens em `installer/` são enviadas em nome de outras pessoas, então só
  podem dizer o que vale para qualquer dev.

### Releases

- Suba a versão no `pyproject.toml` no `main`, espere o CI passar e envie uma tag
  anotada `v*`. O workflow de release deixa um rascunho com o instalador e o
  executável: confira os dois arquivos e então publique.
- Para testar mudanças no instalador antes, rode o `release.yml` num branch, sem
  tag. Ele gera e testa, e não publica nada.
- Push, merge e publicação precisam da confirmação do usuário.
