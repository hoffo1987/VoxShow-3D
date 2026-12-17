# Prepara il gioco da dare agli amici: compilato, cucinato e chiuso in uno zip, con il LEGGIMI per chi lo riceve.
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\pacchetto.ps1
#   ... -Configurazione Shipping        la versione da negozio (di base Development, che scrive i registri)
#   ... -SenzaModelli                  riusa i modelli già verificati con foto.ps1 -Casa
# La cartella finisce in Saved\Pacchetto\Windows, lo zip in Saved\VoxShow-3D-<versione>.zip.
# Registro completo in Saved\Logs\pacchetto.log. La prima volta ci vuole molto: Unreal prepara tutti gli shader.
# Codice di uscita 0 se è andata bene.

param([string]$Configurazione = 'Development', [switch]$SenzaModelli)

. "$PSScriptRoot\comune.ps1"

Stop-VoxSeEditorAperto 'pacchetto'

# La mappa si genera e non sta nel repository: build.ps1 la rifà se serve.
$buildArgs = @()
if ($SenzaModelli) { $buildArgs += '-SenzaModelli' }
$esitoBuild = & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'build.ps1') @buildArgs
$codiceBuild = $LASTEXITCODE
if ($codiceBuild -ne 0) {
    Write-Output $esitoBuild
    Write-Output 'pacchetto: non fatto, la build non è andata'
    exit $(if ($codiceBuild -eq 2) { 2 } else { 1 })
}

$versione = (Select-String -Path (Join-Path $Progetto 'Config\DefaultGame.ini') -Pattern '^ProjectVersion=(.+)$').Matches[0].Groups[1].Value.Trim()
$uscita = Join-Path $Saved 'Pacchetto'
$cartella = Join-Path $uscita 'Windows'
$zip = Join-Path $Saved "VoxShow-3D-$versione.zip"
$log = Join-Path $Logs 'pacchetto.log'
if (Test-Path -LiteralPath $uscita) {
    $prior = Get-Item -LiteralPath $uscita -Force
    if (!$prior.PSIsContainer -or $prior.Parent.FullName -ne (Resolve-Path -LiteralPath $Saved).Path -or
        $prior.Name -ne 'Pacchetto' -or ($prior.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
        throw 'Percorso del pacchetto non valido.'
    }
    Remove-Item -LiteralPath $prior.FullName -Recurse -Force
}
if (Test-Path -LiteralPath $zip -PathType Leaf) { Remove-Item -LiteralPath $zip }

$uat = Join-Path (Get-VoxEngine) 'Engine\Build\BatchFiles\RunUAT.bat'
$riga = "`"$uat`" BuildCookRun `"-project=$Uproject`" -noP4 -platform=Win64 -clientconfig=$Configurazione " +
        "-build -cook -stage -pak -archive `"-archivedirectory=$uscita`" -nocompileeditor -utf8output -unattended"
$inizio = Get-Date
$codice = Invoke-VoxComando $riga $log
$minuti = [math]::Round(((Get-Date) - $inizio).TotalMinutes, 1)

$exe = Join-Path $cartella 'VoxShow.exe'
if ($codice -ne 0 -or -not (Test-Path $exe)) {
    $errore = Select-String -Path $log -Pattern 'Error:|error C|ERROR:|BUILD FAILED|AutomationTool exiting with ExitCode' -ErrorAction SilentlyContinue | Select-Object -First 1
    $perche = if ($errore) { $errore.Line.Trim() } else { "RunUAT è uscito con codice $codice" }
    if ($perche.Length -gt 220) { $perche = $perche.Substring(0, 220) + '…' }
    Write-Output "pacchetto: ERRORE dopo $minuti min: $perche (registro in $log)"
    exit 1
}

Copy-Item (Join-Path $PSScriptRoot 'LEGGIMI-amici.txt') (Join-Path $cartella 'LEGGIMI.txt')
# tar di Windows (non quello di Git): sa fare gli zip ed è molto più veloce di Compress-Archive.
# Senza i .pdb (i simboli per leggere i crash, 400 MB): restano qui, in Saved\Pacchetto, insieme a questa versione.
$tar = Join-Path $env:SystemRoot 'System32\tar.exe'
$esitoZip = Invoke-VoxComando "`"$tar`" -a -c -f `"$zip`" --exclude=*.pdb -C `"$cartella`" *" (Join-Path $Logs 'pacchetto-zip.log')
if ($esitoZip -ne 0 -or !(Test-Path -LiteralPath $zip -PathType Leaf)) {
    Write-Output "pacchetto: ERRORE, lo zip non si è fatto (registro in $(Join-Path $Logs 'pacchetto-zip.log')); la cartella è in $cartella"
    exit 1
}
$mb = [int]((Get-Item $zip).Length / 1MB)
Write-Output "pacchetto: OK, VoxShow 3D $versione $Configurazione in $minuti min: $zip ($mb MB)"
exit 0
