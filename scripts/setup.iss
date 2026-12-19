[Setup]
SetupIconFile=..\WAS.ico
AppId=WAS77WAS.GameTranslator
AppName=WAS Game Translator
AppVersion={#BuildVersion}
AppPublisher=WAS77WAS
DefaultDirName={localappdata}\Programs\WAS Game Translator
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\packages
DisableDirPage=yes
DisableProgramGroupPage=yes
#ifdef Offline
OutputBaseFilename=WAS-Game-Translator-Full-Offline
Compression=lzma2/normal
#else
OutputBaseFilename=WAS-Game-Translator-Setup
Compression=lzma2/fast
#endif
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\WAS.exe
CloseApplications=yes
[Files]
Source: "..\dist\WAS\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
#ifdef Offline
Source: "..\dist\offline\*"; DestDir: "{localappdata}\WAS-Game-Translator\models"; Flags: recursesubdirs createallsubdirs ignoreversion uninsneveruninstall onlyifdoesntexist
#endif
[Icons]
Name: "{userdesktop}\WAS Game Translator"; Filename: "{app}\WAS.exe"
Name: "{userprograms}\WAS Game Translator"; Filename: "{app}\WAS.exe"
[Run]
Filename: "{app}\WAS.exe"; Description: "Open WAS Game Translator"; Flags: nowait postinstall skipifsilent
