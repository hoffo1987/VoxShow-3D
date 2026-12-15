# Genera la mappa grezza senza finestra: apre l'editor senza grafica, lancia Tools/genera_mappa.py, salva e chiude.
# Uso:  powershell -ExecutionPolicy Bypass -File Tools\genera_mappa.ps1
# Serve il progetto già compilato (Tools\build.ps1 lo fa e poi chiama questo script se la mappa è vecchia).

. "$PSScriptRoot\comune.ps1"

# Con un editor aperto la mappa si salverebbe da due parti: si ferma (codice 2). Nell'editor aperto si usa
# File > Execute Python Script > Tools/genera_mappa.py.
Stop-VoxSeEditorAperto 'mappa'

$script = (Join-Path $PSScriptRoot 'genera_mappa.py') -replace '\\', '/'
$log = Join-Path $Logs 'genera_mappa.log'
# il registro vero dell'editor va in $log (-abslog); l'uscita della console ne ha solo l'inizio
Remove-Item $log -ErrorAction SilentlyContinue
$riga = "`"$(Get-VoxEditorCmd)`" `"$Uproject`" `"-ExecutePythonScript=$script --esci`" `"-abslog=$log`" " +
        '-unattended -nullrhi -nosplash -nosound -NoP4'
$inizio = Get-Date
$codice = Invoke-VoxComando $riga (Join-Path $Logs 'genera_mappa-console.log')
$secondi = [int]((Get-Date) - $inizio).TotalSeconds

$esito = if (Test-Path $log) { Select-String -Path $log -Pattern 'genera_mappa: (OK|ERRORE)(.*)' | Select-Object -Last 1 }
if ($codice -eq 0 -and $esito -and $esito.Matches[0].Groups[1].Value -eq 'OK') {
    Write-Output "mappa: OK$($esito.Matches[0].Groups[2].Value) ($secondi s)"
    exit 0
}
$motivo = if ($esito -and $esito.Matches[0].Groups[1].Value -eq 'ERRORE') { $esito.Matches[0].Groups[2].Value.Trim() }
          else { "l'editor è uscito con codice $codice" }
Write-Output "mappa: ERRORE $motivo (registro in $log)"
exit 1
