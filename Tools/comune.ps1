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

# Il file con l'identità dell'editor aperto da Tools\editor_mcp.ps1.
$FileEditorMcp = Join-Path $Saved 'editor-mcp.json'

# Chi è un processo: numero, ora di avvio e riga di comando. Windows riusa i numeri dei processi: per riconoscere
# l'editor aperto da editor_mcp.ps1 servono tutti e tre.
function Get-VoxIdentita($Processo) {
    $riga = (Get-CimInstance Win32_Process -Filter "ProcessId = $($Processo.Id)" -ErrorAction SilentlyContinue).CommandLine
    [pscustomobject]@{ Id = $Processo.Id; Avvio = $Processo.StartTime.ToUniversalTime().ToString('o'); Riga = $riga }
}

# L'editor aperto da editor_mcp.ps1, se è ancora aperto ed è proprio lui; se no $null.
# Se quel numero ora è di un processo partito a un'altra ora, l'editor è finito e il file si toglie. Se l'ora torna ma
# la riga non nomina questo progetto, è un dubbio: $null, ma il file resta, così -Ferma lo dice e non chiude niente.
function Get-VoxEditorMcp {
    if (-not (Test-Path $FileEditorMcp)) { return $null }
    try { $salvato = Get-Content $FileEditorMcp -Raw | ConvertFrom-Json } catch { return $null }
    $p = Get-Process -Id ([int]$salvato.Id) -ErrorAction SilentlyContinue
    if (-not $p -or $p.StartTime.ToUniversalTime().ToString('o') -ne $salvato.Avvio) {
        Remove-Item $FileEditorMcp -ErrorAction SilentlyContinue
        return $null
    }
    $ora = Get-VoxIdentita $p
    if ($p.ProcessName -notlike 'UnrealEditor*' -or -not $ora.Riga -or
        $ora.Riga.IndexOf($Uproject, [StringComparison]::OrdinalIgnoreCase) -lt 0) { return $null }
    return $p
}

# Se c'è un editor di Unreal aperto, scrive perché si ferma ed esce con codice 2. Un secondo editor sullo stesso
# progetto si pesta i piedi con il primo (moduli bloccati, mappa salvata da due parti) e chiuderlo farebbe perdere
# il lavoro non salvato: si ferma e lo dice. $Chi è l'inizio della riga di esito, $Perche il motivo in breve.
function Stop-VoxSeEditorAperto([string]$Chi, [string]$Perche = '') {
    $aperti = @(Get-VoxEditorAperti)
    if ($aperti.Count -eq 0) { return }
    $elenco = ($aperti | ForEach-Object { "$($_.ProcessName) ($($_.Id))" }) -join ', '
    $nostro = Get-VoxEditorMcp
    $come = if ($nostro -and ($aperti.Id -contains $nostro.Id)) { 'Chiudilo con Tools\editor_mcp.ps1 -Ferma' } else { 'Chiudilo' }
    $motivo = if ($Perche) { " ($Perche)" } else { '' }
    Write-Output "${Chi}: FERMO, c'è un editor di Unreal aperto: $elenco. $come$motivo, poi rilancia."
    exit 2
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

# Blender, per i modelli (compito 007): la variabile BLENDER, se no quello di Steam (anche in un'altra libreria di
# Steam), se no l'ultimo installato da blender.org. $null se non c'è; un BLENDER sbagliato è un errore.
function Get-VoxBlender {
    if ($env:BLENDER) {
        if (Test-Path -LiteralPath $env:BLENDER -PathType Leaf) { return $env:BLENDER }
        throw "La variabile BLENDER dice $($env:BLENDER), ma lì non c'è Blender."
    }
    $steam = (Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue).SteamPath
    $librerie = @()
    if ($steam) {
        $librerie += $steam
        $vdf = Join-Path $steam 'steamapps\libraryfolders.vdf'
        if (Test-Path $vdf) {
            $librerie += @(Select-String -Path $vdf -Pattern '"path"\s+"([^"]+)"' |
                ForEach-Object { $_.Matches[0].Groups[1].Value -replace '\\\\', '\' })
        }
    }
    foreach ($libreria in $librerie) {
        $exe = Join-Path $libreria 'steamapps\common\Blender\blender.exe'
        if (Test-Path -LiteralPath $exe) { return (Resolve-Path -LiteralPath $exe).Path }
    }
    $fondazione = Join-Path $env:ProgramFiles 'Blender Foundation'
    if (Test-Path $fondazione) {
        $exe = Get-ChildItem $fondazione -Directory | Sort-Object Name -Descending |
            ForEach-Object { Join-Path $_.FullName 'blender.exe' } | Where-Object { Test-Path $_ } | Select-Object -First 1
        if ($exe) { return $exe }
    }
    return $null
}

function Get-VoxStudioFinishes {
    # Materiali condivisi da importazione e avvio della sala, compresi i riferimenti indiretti.
    'M_VoxLegno','M_VoxPanno','M_VoxFodera','M_VoxSatinato','M_VoxRegia','T_Studio_Regia','M_VoxStampa','T_Studio_Stampa'
    'MI_Foglia','MI_Lamina','MI_Germoglio','MI_Stelo','MI_Costa','MI_Sepalo','MI_Indaco',
    'MI_Ceramica','MI_Smalto','MI_Miele','MI_Argilla','MI_Terra','MI_Corteccia','MI_Torba','MI_FibraSecca',
    'MI_Fono','MI_Cielo','MI_Parquet','MI_Passatoia'
    'M_VoxTelaCinema'
    $sets = 'Velluto','Damasco','Lamina','Smalto','Humus','Fono','Cielo','Parquet','Passatoia'
    $sets += 'MoquetteCinema','FonoCinema','NoceCinema','SmaltoCinema'
    $sets += 'PannoCabina','FrassinoCabina','BinarioCabina','VinileCabina','LinoleumCabina','FibraCabina','LaccaCabina'
    foreach ($name in $sets) { "M_Vox$name" }
    foreach ($name in ($sets + @('Fibra','Vena','Studio_Satinato'))) {
        "T_${name}_Tinta"
        "T_${name}_Rilievo"
        "T_${name}_Ruvido"
    }
}
