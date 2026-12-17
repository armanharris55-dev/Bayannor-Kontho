; Bayannor Kontho WEB installer (tiny): downloads the full installer, checks its SHA-256, then runs it.
; Built by make_stub.ps1 (passes /DFullUrl and /DFullSha). Needs Inno Setup 6.1 or newer.
#if VER < EncodeVer(6,1,0)
  #error Inno Setup 6.1 or newer is required (download support).
#endif
#ifndef FullUrl
  #error Run make_stub.ps1 -Url <link> instead of compiling this file directly.
#endif

[Setup]
AppId={{8C1E5D07-2A94-4B63-9F18-D5A3C7E02B49}
AppName=Bayannor Kontho
AppVersion=1.0
AppPublisher=Possify 360
CreateAppDir=no
DisableDirPage=yes
DisableProgramGroupPage=yes
Uninstallable=no
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
SetupIconFile=bayannor.ico
OutputDir=installer
OutputBaseFilename=Bayannor-Kontho-Web-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Messages]
WelcomeLabel2=This small installer downloads Bayannor Kontho (about 40 MB) and then installs it.%n%nAn internet connection is needed for this step.%n%nPowered by Possify 360.

[Run]
Filename: "{tmp}\Bayannor-Kontho-Full-Setup.exe"; StatusMsg: "Starting the Bayannor Kontho installer..."; Flags: waituntilterminated

[Code]
var DownloadPage: TDownloadWizardPage;

function OnDownloadProgress(const Url, FileName: String; const Progress, ProgressMax: Int64): Boolean;
begin
  Result := True;
end;

procedure InitializeWizard;
begin
  DownloadPage := CreateDownloadPage(SetupMessage(msgWizardPreparing), 'Downloading Bayannor Kontho...', @OnDownloadProgress);
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  if CurPageID = wpReady then begin
    DownloadPage.Clear;
    DownloadPage.Add('{#FullUrl}', 'Bayannor-Kontho-Full-Setup.exe', '{#FullSha}');
    DownloadPage.Show;
    try
      try
        DownloadPage.Download;
        Result := True;
      except
        if DownloadPage.AbortedByUser then Log('Download aborted by user.')
        else SuppressibleMsgBox('Could not download Bayannor Kontho: ' + GetExceptionMessage + #13#10#13#10 + 'Check your internet connection and try again.', mbCriticalError, MB_OK, IDOK);
        Result := False;
      end;
    finally
      DownloadPage.Hide;
    end;
  end else
    Result := True;
end;
