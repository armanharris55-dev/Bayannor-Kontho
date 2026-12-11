#define MyAppName "Kotha"
#define MyAppVersion "1.1"
#define MyPublisher "Possify 360"
#define MyWeb "https://possify360.com"
#define MyFB "https://facebook.com/YOUR_PAGE"
#define MyIG "https://instagram.com/YOUR_PAGE"

[Setup]
AppId={{B7C1E0A4-5D2F-4C8E-9A31-0A1B2C3D4E5F}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyPublisher}
AppPublisherURL={#MyWeb}
AppSupportURL={#MyWeb}
DefaultDirName={autopf}\Kotha
DefaultGroupName=Kotha
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
SetupIconFile=kotha.ico
UninstallDisplayIcon={app}\Kotha.exe
OutputDir=installer
OutputBaseFilename=Kotha-Windows-Setup-x64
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
Source: "dist\Kotha\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{autodesktop}\Kotha"; Filename: "{app}\Kotha.exe"; Tasks: desktopicon
Name: "{group}\Kotha"; Filename: "{app}\Kotha.exe"
Name: "{group}\Uninstall Kotha"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\Kotha.exe"; Description: "Launch Kotha"; Flags: nowait postinstall skipifsilent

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
  T.Parent := P.Surface; T.Caption := 'Kotha is made by Possify 360.'; T.Top := 0; T.Left := 0;
  AddLink(ScaleY(32), 'Website: possify360.com', '{#MyWeb}');
  // আসল Facebook/Instagram লিংক না বসানো পর্যন্ত বোতাম দেখানো হবে না
  if Pos('YOUR_PAGE', '{#MyFB}') = 0 then AddLink(ScaleY(56), 'Facebook', '{#MyFB}');
  if Pos('YOUR_PAGE', '{#MyIG}') = 0 then AddLink(ScaleY(80), 'Instagram', '{#MyIG}');
end;
