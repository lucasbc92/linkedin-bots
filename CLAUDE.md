# linkedin-bots

## Documentation

- The README and the guides in `docs/` are written in English and Brazilian
  Portuguese, with the same content. Change both languages in the same commit.
- Both languages go in one file, under `## English` and `## Português (Brasil)`,
  with this line below the title:
  `🇺🇸 [English](#english) | 🇧🇷 [Português (Brasil)](#português-brasil)`.
  Keep the names next to the flags: Windows may show a flag as two letters.
- Specs and plans in `docs/design/` are in English only.

## Tests

- Run `python -m pytest` and `lint-imports` before every commit. Never use
  `unittest`: only pytest loads the fixture that keeps tests off the real data.
- Never run `connect`, `message` or `withdraw` against a browser as a check. They
  attach to the user's logged-in Chrome and act on real people.
- A new or changed LinkedIn selector needs a test against the saved HTML in
  `tests/fixtures/`.

## Messages and personal data

- The repository is public. Contacts, logs and the user's own messages stay in
  the data directory (`%LOCALAPPDATA%\linkedin-bots` on Windows).
- The messages in `installer/` are sent under other people's names, so they may
  only say what is true of any developer.

## Releases

- Bump `pyproject.toml` on `main`, wait for CI to pass, then push an annotated
  `v*` tag. The release workflow leaves a draft with the installer and the
  executable: check both files, then publish it.
- Release notes on GitHub are bilingual, under `# 🇺🇸 English` and
  `# 🇧🇷 Português (Brasil)`. Links between the two don't work there: release
  pages have no heading anchors.
- To try installer changes first, run `release.yml` on a branch without a tag. It
  builds and tests, and publishes nothing.
- Pushing, merging and publishing need the user's confirmation.
