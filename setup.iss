[Setup]
AppName=Bayannor Kontho
AppVersion=2.9.4
DefaultDirName={autopf}\Bayannor Kontho
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputBaseFilename=Bayannor-Kontho-Setup-64bit
Compression=lzma2
SolidCompression=yes

[Files]
Source: "dist\BayannorKontho\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Bayannor Kontho"; Filename: "{app}\BayannorKontho.exe"
