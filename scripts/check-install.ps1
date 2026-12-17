$ErrorActionPreference = 'Stop'
$env:QT_QPA_PLATFORM = 'offscreen'
$env:PYTHONPATH = ''
$env:PYTHONHOME = ''
$env:PATH = "$env:SystemRoot\System32;$env:SystemRoot;$env:SystemRoot\System32\WindowsPowerShell\v1.0"
if ((Get-Command ollama.exe -ErrorAction SilentlyContinue) -or (Get-Command python.exe -ErrorAction SilentlyContinue)) { throw 'Unexpected external runtime' }
$models = "$env:LOCALAPPDATA\WAS-Game-Translator\models"
if ((Test-Path "$env:USERPROFILE\.ollama\models") -or (Test-Path $models)) { throw 'Expected no preloaded weights' }
function Invoke-CheckedApp($file, $arguments) {
    Write-Host "Checking $file $arguments"
    $process = Start-Process -FilePath $file -ArgumentList $arguments -PassThru -WindowStyle Hidden
    if (!$process.WaitForExit(360000) -or $process.ExitCode -ne 0) { throw "Failed: $file" }
}
function Get-WasUninstaller {
    $key = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\WAS77WAS.GameTranslator_is1'
    $command = Get-ItemPropertyValue -LiteralPath $key -Name UninstallString
    if ($command -notmatch '^"?([^"]+\\unins[0-9]+\.exe)"?$') { throw "Unexpected uninstaller: $command" }
    $path = $Matches[1]
    if ((Split-Path $path -Parent) -ne $dir -or !(Test-Path -LiteralPath $path -PathType Leaf)) {
        throw "Invalid registered uninstaller: $path"
    }
    return $path
}
$dir = "$env:LOCALAPPDATA\Programs\WAS Game Translator"
if (Test-Path "$dir\WAS.exe") { throw 'Expected a clean installation target' }
Invoke-CheckedApp "$PWD\packages\WAS-Game-Translator-Setup.exe" '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART'
$link = Join-Path ([Environment]::GetFolderPath('Desktop')) 'WAS Game Translator.lnk'
if (!(Test-Path $link)) { throw 'Missing desktop shortcut' }
Invoke-CheckedApp "$dir\WAS.exe" '--self-test'
Invoke-CheckedApp "$dir\WAS.exe" '--startup-check'
Invoke-CheckedApp (Get-WasUninstaller) '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART'
if ((Test-Path "$dir\WAS.exe") -or (Test-Path $link)) { throw 'Incomplete uninstall' }
Invoke-CheckedApp "$PWD\packages\WAS-Game-Translator-Full-Offline.exe" '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART'
if (!(Test-Path "$dir\engine\ollama.exe")) { throw 'Missing private runtime' }
Invoke-CheckedApp "$dir\WAS.exe" '--private-check'
Invoke-CheckedApp "$dir\WAS.exe" '--private-check'
$blob = Get-ChildItem "$models\blobs" | Sort-Object Length -Descending | Select-Object -First 1
$stamp = $blob.LastWriteTimeUtc
Invoke-CheckedApp "$PWD\packages\WAS-Game-Translator-Setup.exe" '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART'
if ((Get-Item $blob.FullName).LastWriteTimeUtc -ne $stamp) { throw 'Model unexpectedly replaced' }
Invoke-CheckedApp "$dir\WAS.exe" '--private-check'
Invoke-CheckedApp (Get-WasUninstaller) '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART'
if ((Test-Path "$dir\WAS.exe") -or (Test-Path $link)) { throw 'Incomplete second uninstall' }
if (!(Test-Path $blob.FullName)) { throw 'Model removed' }
Expand-Archive packages\WAS-Game-Translator-Portable.zip portable
Invoke-CheckedApp "$PWD\portable\WAS.exe" '--self-test'

Invoke-CheckedApp "$PWD\portable\WAS.exe" '--private-check'
