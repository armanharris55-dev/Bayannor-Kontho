[Setup]
OutputDir=installer
OutputBaseFilename=Bayannor-Kontho-Windows-Setup-x64
AppName=Bayannor Kontho
AppVersion=2.9.4
DefaultDirName={autopf}\Bayannor Kontho
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
Compression=lzma2
SolidCompression=yes

[Files]
Source: "dist\BayannorKontho\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\Bayannor Kontho"; Filename: "{app}\BayannorKontho.exe"
