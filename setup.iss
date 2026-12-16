#define MyAppName "Bayannor Kontho"
#define MyAppId "{{3F9A6C21-7B84-4E0D-A2C5-91D6E8B04F73}"
#define MyDir "BayannorKontho"
#define MyOut "Bayannor-Kontho-Windows-Setup-x64"
#ifdef AdminBuild
  ; the PRIVATE admin installer: its own name, id and folder, so it installs next to the public app. Never upload it.
  #undef MyAppName
  #define MyAppName "Bayannor Kontho Admin"
  #undef MyAppId
  #define MyAppId "{{7C2E91B4-5D3A-4F68-B1E0-2A94C6D8F315}"
  #undef MyDir
  #define MyDir "BayannorKontho-Admin"
  #undef MyOut
  #define MyOut "Bayannor-Kontho-Admin-Windows-Setup-x64"
#endif
#define MyAppVersion "2.9.23"
#define MyPublisher "Possify 360"
#define MyWeb "https://possify360.com"
#define MyFB "https://www.facebook.com/profile.php?id=61597409950834"
#define MyIG "https://instagram.com/YOUR_PAGE"

[Setup]
AppId={#MyAppId}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyPublisher}
AppPublisherURL={#MyWeb}
AppSupportURL={#MyWeb}
DefaultDirName={autopf}\{#MyDir}
DefaultGroupName={#MyAppName}
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
SetupIconFile=july36.ico
UninstallDisplayIcon={app}\BayannorKontho.exe
OutputDir=installer
OutputBaseFilename={#MyOut}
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
#ifndef AdminBuild
; compatibility copy: versions installed BEFORE the rename restart "July36.exe" after an update, and old shortcuts / start-up entries point to it
Source: "dist\BayannorKontho\BayannorKontho.exe"; DestDir: "{app}"; DestName: "July36.exe"; Flags: ignoreversion
#endif

[InstallDelete]
Type: files; Name: "{autodesktop}\July 36.lnk"
Type: files; Name: "{group}\July 36.lnk"
Type: files; Name: "{group}\Uninstall July 36.lnk"

[Icons]
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\BayannorKontho.exe"; Tasks: desktopicon
Name: "{group}\{#MyAppName}"; Filename: "{app}\BayannorKontho.exe"
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\BayannorKontho.exe"; Description: "Launch {#MyAppName}"; Flags: nowait postinstall skipifsilent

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

#if Defined(ApiUrl) && !Defined(AdminBuild)
// Uninstall count: one anonymous note ("this install number was removed"), only if the user left sharing on. No personal data.
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var Id: AnsiString; Req: Variant;
begin
  if CurUninstallStep <> usUninstall then Exit;
  try
    if FileExists(ExpandConstant('{userappdata}\July36\no_usage.flag')) then Exit;
    if not LoadStringFromFile(ExpandConstant('{userappdata}\July36\install_id.txt'), Id) then Exit;
    Id := Trim(Id);
    if Length(Id) <> 32 then Exit;
    Req := CreateOleObject('WinHttp.WinHttpRequest.5.1');
    Req.SetTimeouts(3000, 3000, 3000, 3000);
    Req.Open('POST', '{#ApiUrl}/ping', False);
    Req.SetRequestHeader('Content-Type', 'application/json');
    Req.Send('{"id":"' + Id + '","v":"{#MyAppVersion}","ev":"uninstall"}');
  except
  end;
end;
#endif
