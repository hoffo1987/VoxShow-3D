# Genera la mappa di gioco senza finestra. Per la visita usare prepara_bivio.ps1, che gestisce i blocchi.
# Uso:  powershell -ExecutionPolicy Bypass -File Tools\genera_mappa.ps1
# Serve il progetto già compilato (Tools\build.ps1 lo fa e poi chiama questo script se la mappa è vecchia).

param([switch]$Bivio, [switch]$SoloFinitureAli, [switch]$SoloFinitureRistoro, [switch]$SoloLivello)

. "$PSScriptRoot\comune.ps1"

# Con un editor già aperto la mappa si salverebbe da due parti. Riprovare dopo averlo chiuso.
Stop-VoxSeEditorAperto 'mappa'
if ($SoloFinitureRistoro -and (!$Bivio -or $SoloFinitureAli)) { throw 'Usa -SoloFinitureRistoro con -Bivio.' }
if ($SoloFinitureAli -and !$Bivio) { throw 'Le ali richiedono -Bivio.' }
if ($SoloLivello -and (!$Bivio -or $SoloFinitureRistoro -or $SoloFinitureAli)) { throw 'Usa -SoloLivello con -Bivio.' }
if ($Bivio -and !$SoloFinitureAli -and !$SoloFinitureRistoro -and !$SoloLivello) {
    & python -B "$PSScriptRoot\finiture_ingresso.py"
    if ($LASTEXITCODE) { throw 'Finiture del foyer non generate. Controlla NumPy nel Python di sistema.' }
}

if ($Bivio -and !$SoloFinitureRistoro -and !$SoloLivello) {
    & python -B "$PSScriptRoot\finiture_ali.py"
    if ($LASTEXITCODE) { throw 'Errore nella generazione delle finiture dei corridoi.' }
}
if ($Bivio -and !$SoloFinitureAli -and !$SoloLivello) {
    & python -B "$PSScriptRoot\finiture_ristoro.py"
    if ($LASTEXITCODE) { throw 'Errore nelle finiture del ristoro. Verifica NumPy, Pillow e i caratteri di Windows.' }
    # La generazione delle texture può durare più della pausa tra due prove automatiche.
    $until = [DateTime]::UtcNow.AddMinutes(6)
    do {
        $busy = @(Get-Process -Name 'UnrealEditor*','LiveCoding*','VoxShow*','cl','link','MSBuild','UnrealBuildTool','ShaderCompile*' -ErrorAction SilentlyContinue |
            Where-Object { $_.ProcessName -notlike 'VoxShow*' -or $_.Path -like '*\Binaries\Win64\VoxShow*.exe' })
        $build = Get-CimInstance Win32_Process -Filter "Name='dotnet.exe' OR Name='blender.exe'" |
            Where-Object { $_.CommandLine -match 'UnrealBuildTool|AutomationTool|--background| -b |--python' }
        if (!$busy -and !$build) { break }
        if ([DateTime]::UtcNow -gt $until) { throw 'Riprovare al termine della compilazione o della sessione di Unreal.' }
        Start-Sleep -Seconds 3
    } while ($true)
}
$nome = if ($SoloFinitureRistoro) { 'genera_ristoro' } elseif ($SoloFinitureAli) { 'genera_ali' } elseif ($Bivio) { 'genera_bivio' } else { 'genera_mappa' }
$script = (Join-Path $PSScriptRoot "$nome.py") -replace '\\', '/'
if ($SoloLivello) { $script += ' --solo-livello' }
$log = Join-Path $Logs "$nome.log"
# il registro vero dell'editor va in $log (-abslog); l'uscita della console ne ha solo l'inizio
Remove-Item $log -ErrorAction SilentlyContinue
$riga = "`"$(Get-VoxEditorCmd)`" `"$Uproject`" `"-ExecutePythonScript=$script --esci`" `"-abslog=$log`" " +
        '-unattended -nullrhi -nosplash -nosound -NoP4'
$inizio = Get-Date
$blocco = $null
try {
    if (!$Bivio) {
        $blocco = git -C $Progetto lfs lock Content/VoxShow/Mappa/L_Casa.umap --json | ConvertFrom-Json
        if ($LASTEXITCODE -or !$blocco.id) { throw 'L_Casa non disponibile, impossibile ottenere il blocco LFS.' }
    }
    $codice = Invoke-VoxComando $riga (Join-Path $Logs "$nome-console.log")
} finally {
    if ($blocco -and $blocco.id) {
        $null = git -C $Progetto lfs unlock --id=$($blocco.id)
        if ($LASTEXITCODE) { throw "Non ho potuto liberare il blocco LFS $($blocco.id) di L_Casa." }
    }
}
$secondi = [int]((Get-Date) - $inizio).TotalSeconds

$esito = if (Test-Path $log) { Select-String -Path $log -Pattern "${nome}: (OK|ERRORE)(.*)" | Select-Object -Last 1 }
if ($codice -eq 0 -and $esito -and $esito.Matches[0].Groups[1].Value -eq 'OK') {
    Write-Output "mappa: OK$($esito.Matches[0].Groups[2].Value) ($secondi s)"
    exit 0
}
$motivo = if ($esito -and $esito.Matches[0].Groups[1].Value -eq 'ERRORE') { $esito.Matches[0].Groups[2].Value.Trim() }
          else { "l'editor è uscito con codice $codice" }
Write-Output "mappa: ERRORE $motivo (registro in $log)"
exit 1
