$ErrorActionPreference = 'Stop'
$env:QT_QPA_PLATFORM = 'offscreen'
$env:PYTHONPATH = ''
$env:PYTHONHOME = ''
function Invoke-CheckedApp($file, $arguments) {
    $process = Start-Process -FilePath $file -ArgumentList $arguments -PassThru -WindowStyle Hidden
    if (!$process.WaitForExit(120000) -or $process.ExitCode -ne 0) { throw "Failed: $file" }
}
$dir = "$env:LOCALAPPDATA\Programs\WAS Game Translator"
if (Test-Path "$dir\WAS.exe") { throw 'Expected a clean installation target' }
Invoke-CheckedApp "$PWD\packages\WAS-Game-Translator-Setup.exe" '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART'
$link = Join-Path ([Environment]::GetFolderPath('Desktop')) 'WAS Game Translator.lnk'
if (!(Test-Path $link)) { throw 'Missing desktop shortcut' }
Invoke-CheckedApp "$dir\WAS.exe" '--self-test'
Invoke-CheckedApp "$dir\WAS.exe" '--startup-check'
Invoke-CheckedApp "$dir\unins000.exe" '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART'
if ((Test-Path "$dir\WAS.exe") -or (Test-Path $link)) { throw 'Incomplete uninstall' }
Expand-Archive packages\WAS-Game-Translator-Portable.zip portable
Invoke-CheckedApp "$PWD\portable\WAS.exe" '--self-test'
