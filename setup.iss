[Setup]
AppId=APK Analyzer
AppName=QNIC APK Analyzer
AppVersion=1.37.1
AppPublisher=Nikhil Choudhary
DefaultDirName={autopf}\QNIC APK Analyzer
DefaultGroupName=QNIC APK Analyzer
OutputDir=Output
OutputBaseFilename=QNIC_APK_Analyzer_Setup_1.37.1
SetupIconFile=assets\QNIC.ico
UninstallDisplayIcon={app}\APKAnalyzer.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Tasks]
Name: "desktopicon"; Description: "Create desktop icon"

[Files]
Source: "dist\APKAnalyzer\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\QNIC APK Analyzer"; Filename: "{app}\APKAnalyzer.exe"
Name: "{autodesktop}\QNIC APK Analyzer"; Filename: "{app}\APKAnalyzer.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\APKAnalyzer.exe"; Description: "Run QNIC APK Analyzer"; Flags: nowait postinstall skipifsilent
