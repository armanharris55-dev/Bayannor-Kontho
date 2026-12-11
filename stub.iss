; Kotha WEB installer (tiny): downloads the full installer, checks its SHA-256, then runs it.
; Built by make_stub.ps1 (passes /DFullUrl and /DFullSha). Needs Inno Setup 6.1 or newer.
#if VER < EncodeVer(6,1,0)
  #error Inno Setup 6.1 or newer is required (download support).
#endif
#ifndef FullUrl
  #error Run make_stub.ps1 -Url <link> instead of compiling this file directly.
#endif

[Setup]
AppId={{2B7D4E91-6A3C-4F58-8E1D-7C9A0B5F3D26}
AppName=Kotha
AppVersion=1.0
AppPublisher=Possify 360
CreateAppDir=no
DisableDirPage=yes
DisableProgramGroupPage=yes
Uninstallable=no
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
SetupIconFile=kotha.ico
OutputDir=installer
OutputBaseFilename=Kotha-Web-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Messages]
WelcomeLabel2=This small installer downloads Kotha (about 40 MB) and then installs it.%n%nAn internet connection is needed for this step.%n%nPowered by Possify 360.

[Run]
Filename: "{tmp}\Kotha-Full-Setup.exe"; StatusMsg: "Starting the Kotha installer..."; Flags: waituntilterminated

[Code]
var DownloadPage: TDownloadWizardPage;

function OnDownloadProgress(const Url, FileName: String; const Progress, ProgressMax: Int64): Boolean;
begin
  Result := True;
end;

procedure InitializeWizard;
begin
  DownloadPage := CreateDownloadPage(SetupMessage(msgWizardPreparing), 'Downloading Kotha...', @OnDownloadProgress);
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  if CurPageID = wpReady then begin
    DownloadPage.Clear;
    DownloadPage.Add('{#FullUrl}', 'Kotha-Full-Setup.exe', '{#FullSha}');
    DownloadPage.Show;
    try
      try
        DownloadPage.Download;
        Result := True;
      except
        if DownloadPage.AbortedByUser then Log('Download aborted by user.')
        else SuppressibleMsgBox('Could not download Kotha: ' + GetExceptionMessage + #13#10#13#10 + 'Check your internet connection and try again.', mbCriticalError, MB_OK, IDOK);
        Result := False;
      end;
    finally
      DownloadPage.Hide;
    end;
  end else
    Result := True;
end;
