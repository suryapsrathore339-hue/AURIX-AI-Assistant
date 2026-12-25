[Setup]
AppId=AURIX.PersonalExecutive
AppName=AURIX
AppVersion=1.0.0
AppPublisher=Kunwar Surya Pratap Singh Rathore
DefaultDirName={localappdata}\Programs\AURIX
DefaultGroupName=AURIX
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\release
OutputBaseFilename=AURIX_Setup_v1.0.0
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\AURIX.exe
CloseApplications=yes
RestartApplications=no

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"
Name: "startup"; Description: "Launch AURIX when Windows starts"; Flags: unchecked

[Files]
Source: "..\dist\AURIX\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\AURIX"; Filename: "{app}\AURIX.exe"; WorkingDir: "{app}"
Name: "{userdesktop}\AURIX"; Filename: "{app}\AURIX.exe"; WorkingDir: "{app}"; Tasks: desktopicon
Name: "{userstartup}\AURIX"; Filename: "{app}\AURIX.exe"; WorkingDir: "{app}"; Tasks: startup
Name: "{group}\Uninstall AURIX"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\AURIX.exe"; Description: "Launch AURIX"; WorkingDir: "{app}"; Flags: nowait postinstall skipifsilent
