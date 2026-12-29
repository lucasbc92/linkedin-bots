; The Windows installer, built by .github/workflows/release.yml:
;   ISCC /DAppVersion=2.5.0 /DExe=C:\path\to\linkedin-bots.exe installer\linkedin-bots.iss
;
; It installs into the bots' own data folder (see
; src/linkedin_bots/shared/infrastructure/paths.py), next to the user's
; messages, invitation ledger and send history. Those are never overwritten
; by an upgrade nor removed by the uninstaller.

[Setup]
AppId={{0E7C5C0B-6B0B-4E0B-9C39-5D1B7F0B2A64}
AppName=linkedin-bots
AppVersion={#AppVersion}
AppPublisherURL=https://github.com/lucasbc92/linkedin-bots
DefaultDirName={localappdata}\linkedin-bots
DisableDirPage=yes
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ChangesEnvironment=yes
ShowLanguageDialog=yes
UninstallFilesDir={app}\uninstall
UninstallDisplayIcon={app}\linkedin-bots.exe
OutputBaseFilename=linkedin-bots-{#AppVersion}-setup
OutputDir=..\dist
WizardStyle=modern

[Languages]
Name: "en"; MessagesFile: "compiler:Default.isl"
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[CustomMessages]
en.AddToPath=Add linkedin-bots to the PATH, to run it in any terminal
ptbr.AddToPath=Adicionar o linkedin-bots ao PATH, para usar em qualquer terminal

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"
Name: "path"; Description: "{cm:AddToPath}"

[Files]
Source: "{#Exe}"; DestDir: "{app}"; DestName: "linkedin-bots.exe"; Flags: ignoreversion
Source: "en\*"; DestDir: "{app}"; Languages: en; Flags: recursesubdirs onlyifdoesntexist uninsneveruninstall
Source: "pt-BR\*"; DestDir: "{app}"; Languages: ptbr; Flags: recursesubdirs onlyifdoesntexist uninsneveruninstall

[Icons]
Name: "{autoprograms}\linkedin-bots"; Filename: "{app}"
Name: "{autodesktop}\linkedin-bots"; Filename: "{app}"; Tasks: desktopicon

[Code]
const
  EnvironmentKey = 'Environment';

{ The user's PATH, unexpanded. False when it exists but cannot be read, so it
  is never replaced by a PATH holding nothing but our folder. }
function ReadUserPath(var Path: string): Boolean;
begin
  Path := '';
  Result := not RegValueExists(HKCU, EnvironmentKey, 'Path')
    or RegQueryStringValue(HKCU, EnvironmentKey, 'Path', Path);
end;

procedure AddToUserPath(Folder: string);
var
  Path: string;
begin
  if not ReadUserPath(Path) then
    exit;
  if Pos(';' + Lowercase(Folder) + ';', ';' + Lowercase(Path) + ';') > 0 then
    exit;
  if (Path <> '') and (Path[Length(Path)] <> ';') then
    Path := Path + ';';
  RegWriteExpandStringValue(HKCU, EnvironmentKey, 'Path', Path + Folder);
end;

procedure RemoveFromUserPath(Folder: string);
var
  Path: string;
  Start: Integer;
begin
  if not ReadUserPath(Path) then
    exit;
  Start := Pos(';' + Lowercase(Folder) + ';', ';' + Lowercase(Path) + ';');
  if Start = 0 then
    exit;
  { Start also indexes the folder in Path itself, whose leading ';' is not there. }
  Delete(Path, Start, Length(Folder) + 1);
  if (Start > Length(Path)) and (Path <> '') and (Path[Length(Path)] = ';') then
    Delete(Path, Length(Path), 1);
  RegWriteExpandStringValue(HKCU, EnvironmentKey, 'Path', Path);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep = ssPostInstall) and WizardIsTaskSelected('path') then
    AddToUserPath(ExpandConstant('{app}'));
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
    RemoveFromUserPath(ExpandConstant('{app}'));
end;
