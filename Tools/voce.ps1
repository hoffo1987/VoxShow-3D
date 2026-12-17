# Prova il suono della voce spaziale su questo PC, senza microfono, senza casse e senza amici (compito 004).
# Lancia il gioco con l'audio che calcola senza suonare (-DeterministicAudio) e il comando Vox.ProvaVoce: una voce finta
# passa dalla stessa strada di quella che arriva dalla rete e si misura quello che esce.
#   1. Nella stessa stanza, a sinistra: si sente più forte a sinistra (Resonance Audio, binaurale).
#   2. A destra: più forte a destra.
#   3. Attivazione di ON AIR nel parlato e controllo del silenzio prima della registrazione.
#   4. Dal corridoio con la porta aperta, voce più bassa e ovattata.
#   5-7. Silenzio con la porta chiusa, chiusa a chiave o con chi ascolta ON AIR.
#   8. Nel foyer si sente chi parla appena dentro lo studio 01, attraverso la porta e l'ala sinistra.
#   9. A metà di un'ala la voce dell'altra è fuori portata per la distanza da percorrere via foyer.
# Quello che si è sentito va in Saved\voce-prova.wav: ascoltalo in cuffia per sentire con le tue orecchie destra e
# sinistra (nove pezzi, nell'ordine qui sopra, con una pausa in mezzo).
# Serve la mappa con le stanze (Tools\genera_mappa.ps1, lo fa anche Tools\build.ps1).
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\voce.ps1              compila se serve, poi la prova
#   ... -SenzaBuild                                                       senza compilare prima
#   ... -Panning                                                          senza Resonance (se la prova non suona: di chi è la colpa?)
# Registro in Saved\Logs\voce.log, rapporto in Saved\voce-report.txt. Codice di uscita 0 se va tutto bene.

param([switch]$SenzaBuild, [switch]$Panning, [int]$Attesa = 240)

. "$PSScriptRoot\comune.ps1"

Stop-VoxSeEditorAperto 'voce' 'servono la RAM e i moduli liberi'

$rapporto = Join-Path $Saved 'voce-report.txt'
Remove-Item $rapporto -ErrorAction SilentlyContinue

if (-not $SenzaBuild) {
    $esitoBuild = & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'build.ps1')
    $codiceBuild = $LASTEXITCODE
    if ($codiceBuild -ne 0) {
        Write-Output $esitoBuild
        Write-Output 'voce: non provata, la build non è andata'
        exit $(if ($codiceBuild -eq 2) { 2 } else { 1 })
    }
}

$exe = Get-VoxEditorCmd
$log = Join-Path $Logs 'voce.log'
Remove-Item $log -ErrorAction SilentlyContinue
Remove-Item (Join-Path $Saved 'voce-prova.wav') -ErrorAction SilentlyContinue
# Niente -nosound: serve l'audio. -DeterministicAudio lo calcola senza mandarlo alle casse; -nosteam perché la prova è
# da soli. Il gioco si chiude da sé alla fine (-VoxEsci).
$riga = "`"$Uproject`" -game -nullrhi -DeterministicAudio -nosplash -unattended -NoP4 -nosteam -VoxEsci `"-abslog=$log`" `"-ExecCmds=Vox.ProvaVoce$(if ($Panning) { ' panning' })`""
$inizio = Get-Date
$p = Start-Process -FilePath $exe -ArgumentList $riga -PassThru -WindowStyle Hidden
$fine = (Get-Date).AddSeconds($Attesa)
$finale = $null
while ((Get-Date) -lt $fine -and -not $p.HasExited) {
    if (Test-Path $log) {
        $finale = Select-String -Path $log -Pattern 'voce-prova: (FATTO|FALLITO,|FERMO)' -Encoding UTF8 | Select-Object -First 1
        if ($finale) { break }
    }
    Start-Sleep -Milliseconds 500
}
if (-not $p.HasExited) {
    $null = $p.WaitForExit(20000)
    if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue }
}
if (-not $finale -and (Test-Path $log)) {
    $finale = Select-String -Path $log -Pattern 'voce-prova: (FATTO|FALLITO,|FERMO)' -Encoding UTF8 | Select-Object -First 1
}
$secondi = [int]((Get-Date) - $inizio).TotalSeconds

$righe = New-Object System.Collections.Generic.List[string]
$righe.Add("Prova della voce spaziale di VoxShow, $(Get-Date -Format 'dd/MM/yyyy HH:mm')")
$righe.Add('')
if (Test-Path $log) {
    foreach ($r in (Select-String -Path $log -Pattern 'voce-prova: |voce: ' -Encoding UTF8)) {
        $righe.Add(($r.Line -replace '^.*?LogVoxShow:\s*(Display:|Warning:)?\s*', '').Trim())
    }
}
$righe.Add('')
$righe.Add("Registro: $log")
$righe.Add("Suono: $(Join-Path $Saved 'voce-prova.wav')")
Set-Content -Path $rapporto -Encoding UTF8 -Value $righe

if (-not $finale) {
    $motivo = if ($p.HasExited) { "il gioco si è chiuso prima della fine (codice $($p.ExitCode))" } else { "nessuna risposta in $Attesa s" }
    Write-Output "voce: FERMO, $motivo (registro in $log)"
    exit 2
}
$testo = ($finale.Line -replace '^.*?voce-prova:\s*', '').Trim()
if ($testo -like 'FATTO*') {
    Write-Output "voce: OK in $secondi s, $testo (rapporto in $rapporto)"
    exit 0
}
Write-Output "voce: $testo (rapporto in $rapporto)"
exit $(if ($testo -like 'FERMO*') { 2 } else { 1 })
