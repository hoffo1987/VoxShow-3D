# Pezzi in comune agli script di Tools/: dove sono il progetto e Unreal Engine, e chi tiene aperto l'editor.
# Si carica con:  . "$PSScriptRoot\comune.ps1"

$ErrorActionPreference = 'Stop'
$Progetto = Split-Path -Parent $PSScriptRoot
$Uproject = Join-Path $Progetto 'VoxShow.uproject'
$Saved = Join-Path $Progetto 'Saved'
$Logs = Join-Path $Saved 'Logs'
New-Item -ItemType Directory -Force $Logs | Out-Null

# La cartella di Unreal Engine: UE_ROOT se c'è, se no quella registrata per la versione del .uproject.
function Get-VoxEngine {
    if ($env:UE_ROOT -and (Test-Path (Join-Path $env:UE_ROOT 'Engine'))) { return $env:UE_ROOT }
    $versione = (Get-Content $Uproject -Raw | ConvertFrom-Json).EngineAssociation
    $build = (Get-ItemProperty 'HKCU:\SOFTWARE\Epic Games\Unreal Engine\Builds' -ErrorAction SilentlyContinue).$versione
    if ($build -and (Test-Path $build)) { return $build }
    $launcher = (Get-ItemProperty "HKLM:\SOFTWARE\EpicGames\Unreal Engine\$versione" -ErrorAction SilentlyContinue).InstalledDirectory
    if ($launcher -and (Test-Path $launcher)) { return $launcher }
    throw "Non trovo Unreal Engine $versione. Imposta la variabile UE_ROOT con la sua cartella (quella che contiene Engine)."
}

# Gli editor di Unreal aperti (con o senza finestra): tengono bloccati i moduli e Live Coding ferma la compilazione.
function Get-VoxEditorAperti {
    Get-Process -Name 'UnrealEditor', 'UnrealEditor-Cmd', 'LiveCodingConsole' -ErrorAction SilentlyContinue
}

# La RAM libera, in GB.
function Get-VoxRamLibera {
    [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB, 1)
}

# Lancia una riga di comando con l'uscita in un file di log, aspetta la fine e dà il codice di uscita.
# Passa da cmd con Start-Process: la riga arriva così com'è (PowerShell 5.1 rovinerebbe le virgolette con &), e si
# aspetta solo cmd, non i processi che il programma lascia accesi (per esempio mspdbsrv).
# I percorsi nella riga vanno già tra virgolette.
function Invoke-VoxComando([string]$Riga, [string]$Log) {
    Remove-Item $Log -ErrorAction SilentlyContinue
    $p = Start-Process -FilePath $env:ComSpec -ArgumentList "/d /s /c `"$Riga > `"$Log`" 2>&1`"" -NoNewWindow -PassThru
    $null = $p.Handle  # senza, in PowerShell 5.1 ExitCode resta vuoto
    $p.WaitForExit()
    return $p.ExitCode
}

# L'editor senza finestra, per script e test.
function Get-VoxEditorCmd {
    $exe = Join-Path (Get-VoxEngine) 'Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
    if (-not (Test-Path $exe)) { throw "Non trovo $exe" }
    return $exe
}
