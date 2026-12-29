# Windows installer

🇺🇸 [English](#english) | 🇧🇷 [Português (Brasil)](#português-brasil)

## English

### Why

The released `.exe` already reads templates from `%LOCALAPPDATA%\linkedin-bots`
and saves its logs and data there, but a new user has to create that folder and
write the messages by hand. Until they do, `connect` sends the author's own
introduction, and `connect --java-devs` stops because its template isn't bundled.

The installer is for any developer: download, install, edit the messages, run.

### What it does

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

### Approaches

| Approach | Trade-off |
|---|---|
| **Inno Setup** (chosen) | Per-user install, upgrade and uninstaller included; already on GitHub's Windows runners. |
| Zip and a PowerShell script | No extra tool, but no uninstaller, and the execution policy gets in the way. |
| `linkedin-bots setup` command | Works on every OS, but the user still has to look after the downloaded file. |

### Not included

- Code signing: SmartScreen still warns on the first run.
- Starting Chrome with its debugging port: still done by hand, as in the README.

### Where it lives

- `installer/linkedin-bots.iss`: the installer script.
- `installer/en/`, `installer/pt-BR/`: the messages, laid out like the data folder.
- `.github/workflows/release.yml`: builds the executable and the installer, and
  tests both before attaching them to the release. Run by hand without a tag, it
  builds and tests only.

## Português (Brasil)

### Por quê

O `.exe` publicado já lê os templates de `%LOCALAPPDATA%\linkedin-bots` e salva
ali os logs e os dados, mas quem está começando precisa criar essa pasta e
escrever as mensagens à mão. Enquanto não faz isso, o `connect` envia a
apresentação do próprio autor, e o `connect --java-devs` para porque o template
dele não vem embutido.

O instalador serve para qualquer dev: baixar, instalar, editar as mensagens e
usar.

### O que ele faz

```
%LOCALAPPDATA%\linkedin-bots\
├── linkedin-bots.exe
├── connecting\templates\   message.txt, dev_message.txt
├── messaging\templates\    message.txt, dev_message.txt, generic_message.txt
└── logs, convites e histórico, criados pelo uso
```

- Atalhos para essa pasta na área de trabalho e no Menu Iniciar.
- A pasta entra no PATH do usuário, então `linkedin-bots connect` funciona em
  qualquer terminal. Não precisa de permissão de administrador.
- As mensagens vêm no idioma escolhido no instalador (inglês ou português do
  Brasil) e só dizem o que vale para qualquer dev.
- Instalar de novo troca o executável e nunca uma mensagem que já existe.
- Desinstalar remove o executável, os atalhos e a entrada no PATH. As mensagens,
  o registro de convites e o histórico de envios ficam.
- O `.exe` avulso continua sendo publicado, com as mesmas mensagens em inglês
  embutidas.

### Alternativas

| Alternativa | O que pesa |
|---|---|
| **Inno Setup** (escolhida) | Instala por usuário e já traz atualização e desinstalador; já vem nas máquinas Windows do GitHub. |
| Zip com um script PowerShell | Dispensa outra ferramenta, mas não tem desinstalador, e a política de execução atrapalha. |
| Comando `linkedin-bots setup` | Funciona em qualquer sistema, mas a pessoa continua tendo que cuidar do arquivo baixado. |

### O que ficou de fora

- Assinatura de código: o SmartScreen ainda avisa na primeira execução.
- Abrir o Chrome com a porta de depuração: continua manual, como no README.

### Onde fica

- `installer/linkedin-bots.iss`: o script do instalador.
- `installer/en/`, `installer/pt-BR/`: as mensagens, organizadas como a pasta de
  dados.
- `.github/workflows/release.yml`: gera o executável e o instalador e testa os
  dois antes de anexá-los à release. Rodado à mão sem uma tag, só gera e testa.
