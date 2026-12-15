#define MyAppName "Bayannor Kontho"
#define MyAppVersion "2.9.11"
#define MyPublisher "Possify 360"
#define MyWeb "https://possify360.com"
#define MyFB "https://facebook.com/YOUR_PAGE"
#define MyIG "https://instagram.com/YOUR_PAGE"

[Setup]
AppId={{3F9A6C21-7B84-4E0D-A2C5-91D6E8B04F73}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyPublisher}
AppPublisherURL={#MyWeb}
AppSupportURL={#MyWeb}
DefaultDirName={autopf}\BayannorKontho
DefaultGroupName=Bayannor Kontho
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
SetupIconFile=july36.ico
UninstallDisplayIcon={app}\BayannorKontho.exe
OutputDir=installer
OutputBaseFilename=Bayannor-Kontho-Windows-Setup-x64
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
DisableWelcomePage=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Messages]
WelcomeLabel2=This will install [name/ver] on your computer.%n%nPowered by Possify 360 - {#MyWeb}

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: checkedonce

[Files]
Source: "dist\BayannorKontho\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
; compatibility copy: versions installed BEFORE the rename restart "July36.exe" after an update, and old shortcuts / start-up entries point to it
Source: "dist\BayannorKontho\BayannorKontho.exe"; DestDir: "{app}"; DestName: "July36.exe"; Flags: ignoreversion

[InstallDelete]
Type: files; Name: "{autodesktop}\July 36.lnk"
Type: files; Name: "{group}\July 36.lnk"
Type: files; Name: "{group}\Uninstall July 36.lnk"

[Icons]
Name: "{autodesktop}\Bayannor Kontho"; Filename: "{app}\BayannorKontho.exe"; Tasks: desktopicon
Name: "{group}\Bayannor Kontho"; Filename: "{app}\BayannorKontho.exe"
Name: "{group}\Uninstall Bayannor Kontho"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\BayannorKontho.exe"; Description: "Launch Bayannor Kontho"; Flags: nowait postinstall skipifsilent

[Code]
var P: TWizardPage;

procedure OpenUrl(Sender: TObject);
var E: Integer;
begin
  ShellExec('open', TNewStaticText(Sender).Hint, '', '', SW_SHOWNORMAL, ewNoWait, E);
end;

procedure AddLink(Top: Integer; Cap, Url: String);
var L: TNewStaticText;
begin
  L := TNewStaticText.Create(P);
  L.Parent := P.Surface; L.Caption := Cap; L.Hint := Url; L.ShowHint := True;
  L.Cursor := crHand; L.Font.Style := [fsUnderline]; L.Font.Color := clBlue;
  L.Top := Top; L.Left := 0; L.OnClick := @OpenUrl;
end;

procedure InitializeWizard;
var T: TNewStaticText;
begin
  P := CreateCustomPage(wpWelcome, 'Powered by Possify 360', 'Visit us and follow for updates');
  T := TNewStaticText.Create(P);
  T.Parent := P.Surface; T.Caption := 'Bayannor Kontho is made by Possify 360.'; T.Top := 0; T.Left := 0;
  AddLink(ScaleY(32), 'Website: possify360.com', '{#MyWeb}');
  // আসল Facebook/Instagram লিংক না বসানো পর্যন্ত বোতাম দেখানো হবে না
  if Pos('YOUR_PAGE', '{#MyFB}') = 0 then AddLink(ScaleY(56), 'Facebook', '{#MyFB}');
  if Pos('YOUR_PAGE', '{#MyIG}') = 0 then AddLink(ScaleY(80), 'Instagram', '{#MyIG}');
end;
