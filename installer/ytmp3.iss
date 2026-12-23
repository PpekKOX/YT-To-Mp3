[Setup]
AppName=YTMP3
AppVersion=0.3.0
DefaultDirName={autopf}\YTMP3
DisableDirPage=yes
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
ArchiveExtraction=full
WizardStyle=modern
SetupIconFile=installer\icon.ico
UninstallDisplayIcon={uninstallexe}
SourceDir=..
OutputDir=dist
OutputBaseFilename=YTMP3-Setup
InfoAfterFile=installer\next-steps.txt

[InstallDelete]
Type: filesandordirs; Name: "{app}\host"

[Files]
Source: "extension\*"; DestDir: "{app}\extension"; Flags: recursesubdirs ignoreversion
Source: "host\*.py"; DestDir: "{app}\host"; Flags: ignoreversion
Source: "host\com.ytmp3.host.json"; DestDir: "{app}\host"; Flags: ignoreversion
Source: "installer\host.bat"; DestDir: "{app}\host"; Flags: ignoreversion
Source: "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"; DestDir: "{app}\host"; DestName: "yt-dlp.exe"; \
	ExternalSize: 23_676_803; Flags: external download ignoreversion
Source: "https://www.python.org/ftp/python/3.13.17/python-3.13.17-embed-amd64.zip"; DestDir: "{app}\host"; DestName: "python.zip"; \
	Hash: "9e35319bffedab8b36ad44d8f377cb4f1733bcec257a0b6d04d94f01486ddb38"; \
	ExternalSize: 11_441_267; Flags: external download extractarchive ignoreversion
Source: "https://github.com/denoland/deno/releases/download/v2.9.9/deno-x86_64-pc-windows-msvc.zip"; DestDir: "{app}\host"; DestName: "deno.zip"; \
	Hash: "efdeb5d780faba02b4af2dddaaae6b360c188f97f0e43774df56e0240b7aeade"; \
	ExternalSize: 101_419_296; Flags: external download extractarchive ignoreversion
Source: "https://github.com/GyanD/codexffmpeg/releases/download/9.0.2/ffmpeg-9.0.2-essentials_build.zip"; DestDir: "{app}\host"; DestName: "ffmpeg.zip"; \
	Hash: "60f467265b1e312373dbcd92200c2618a74850f98d3d078e94296bb3fa2047ba"; Excludes: "ffplay.exe,\*\doc,\*\presets"; \
	ExternalSize: 210_644_992; Flags: external download extractarchive recursesubdirs ignoreversion

[Registry]
Root: HKCU; Subkey: "Software\Google\Chrome\NativeMessagingHosts\com.ytmp3.host"; ValueType: string; \
	ValueData: "{app}\host\com.ytmp3.host.json"; Flags: uninsdeletekey

[Icons]
Name: "{autoprograms}\Update YTMP3"; Filename: "{app}\host\yt-dlp.exe"; Parameters: "-U"

[Run]
Filename: "{app}"; Description: "Open the YTMP3 folder"; Flags: postinstall shellexec skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}\host"
