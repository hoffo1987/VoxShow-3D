# Genera la mappa grezza senza finestra. Per il 036 usare prepara_bivio.ps1, che gestisce i blocchi.
# Uso:  powershell -ExecutionPolicy Bypass -File Tools\genera_mappa.ps1
# Serve il progetto già compilato (Tools\build.ps1 lo fa e poi chiama questo script se la mappa è vecchia).

param([switch]$Bivio)

. "$PSScriptRoot\comune.ps1"

# Con un editor aperto la mappa si salverebbe da due parti: si ferma (codice 2). Nell'editor aperto si usa
# File > Execute Python Script > Tools/genera_mappa.py.
Stop-VoxSeEditorAperto 'mappa'
if ($Bivio) {
    & python -B "$PSScriptRoot\finiture_ingresso.py"
    if ($LASTEXITCODE) { throw 'Finiture del foyer non generate. Controlla NumPy nel Python di sistema.' }
}

$nome = if ($Bivio) { 'genera_bivio' } else { 'genera_mappa' }
$script = (Join-Path $PSScriptRoot "$nome.py") -replace '\\', '/'
$log = Join-Path $Logs "$nome.log"
# il registro vero dell'editor va in $log (-abslog); l'uscita della console ne ha solo l'inizio
Remove-Item $log -ErrorAction SilentlyContinue
$riga = "`"$(Get-VoxEditorCmd)`" `"$Uproject`" `"-ExecutePythonScript=$script --esci`" `"-abslog=$log`" " +
        '-unattended -nullrhi -nosplash -nosound -NoP4'
$inizio = Get-Date
$codice = Invoke-VoxComando $riga (Join-Path $Logs "$nome-console.log")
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
