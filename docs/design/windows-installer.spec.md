# Windows installer

## Why

The released `.exe` already reads templates from `%LOCALAPPDATA%\linkedin-bots`
and saves its logs and data there, but a new user has to create that folder and
write the messages by hand. Until they do, `connect` sends the author's own
introduction, and `connect --java-devs` stops because its template isn't bundled.

The installer is for any developer: download, install, edit the messages, run.

## What it does

```
%LOCALAPPDATA%\linkedin-bots\
├── linkedin-bots.exe
├── connecting\templates\   message.txt, dev_message.txt
├── messaging\templates\    message.txt, dev_message.txt, generic_message.txt
└── logs, invitations and history, created by use
```

- Shortcuts to that folder on the desktop and in the Start menu.
- The folder goes on the user's PATH, so `linkedin-bots connect` works in any
  terminal. No administrator rights.
- Messages come in the language picked in the installer (English or Brazilian
  Portuguese) and say only what is true of any developer.
- Installing again replaces the executable and never a message that exists.
- Uninstalling removes the executable, the shortcuts and the PATH entry. The
  messages, the invitation ledger and the send history stay.
- The standalone `.exe` is still released, with the same English messages built in.

## Approaches

| Approach | Trade-off |
|---|---|
| **Inno Setup** (chosen) | Per-user install, upgrade and uninstaller included; already on GitHub's Windows runners. |
| Zip and a PowerShell script | No extra tool, but no uninstaller, and the execution policy gets in the way. |
| `linkedin-bots setup` command | Works on every OS, but the user still has to look after the downloaded file. |

## Not included

- Code signing: SmartScreen still warns on the first run.
- Starting Chrome with its debugging port: still done by hand, as in the README.

## Where it lives

- `installer/linkedin-bots.iss`: the installer script.
- `installer/en/`, `installer/pt-BR/`: the messages, laid out like the data folder.
- `.github/workflows/release.yml`: builds the executable and the installer, and
  tests both before attaching them to the release. Run by hand without a tag, it
  builds and tests only.
