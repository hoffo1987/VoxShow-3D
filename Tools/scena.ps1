# Prova lo schermo della scena (compito 009) con un pack vero: il gioco si apre in finestra, uno schermo davanti al
# giocatore suona la scena e il registro dice ogni mezzo secondo dove sono l'audio e il video. Alla fine: scarto medio
# e massimo tra video e audio, quanti salti ha fatto il video per restare a tempo, quanto ci ha messo a partire.
# Promossa se lo scarto medio sta sotto 40 ms e il massimo sotto 100 ms.
# Il suono si calcola ma non va alle casse, a meno di -Suono. Una fotografia dello schermo va in Saved\scena-prova.png.
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\scena.ps1                compila se serve, poi la prova (video più piccolo)
#   ... -Pack 12                                                            il pack numero 12 di Vox.Pack (o la sua chiave)
#   ... -Secondi 60 -Da 30                                                  quanto provare e da che secondo della scena
#   ... -Suono                                                              anche alle casse
#   ... -Risoluzione 3440x1440                                              la finestra grande come l'ultrawide (di solito 1280x720)
#   ... -SenzaBuild                                                         senza compilare prima
# Registro in Saved\Logs\scena.log, rapporto in Saved\scena-report.txt. Codice di uscita 0 se va bene.

param([string]$Pack = '', [double]$Secondi = 20, [double]$Da = -1, [switch]$Suono, [string]$Risoluzione = '1280x720',
    [switch]$SenzaBuild, [int]$Attesa = 600)

. "$PSScriptRoot\comune.ps1"

Stop-VoxSeEditorAperto 'scena' 'servono la RAM e la scheda video libere'

$rapporto = Join-Path $Saved 'scena-report.txt'
Remove-Item $rapporto -ErrorAction SilentlyContinue

if (-not $SenzaBuild) {
    $esitoBuild = & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'build.ps1') -SenzaMappa
    $codiceBuild = $LASTEXITCODE
    if ($codiceBuild -ne 0) {
        Write-Output $esitoBuild
        Write-Output 'scena: non provata, la build non è andata'
        exit $(if ($codiceBuild -eq 2) { 2 } else { 1 })
    }
}

$exe = Join-Path (Get-VoxEngine) 'Engine\Binaries\Win64\UnrealEditor.exe'  # con la finestra: qui si disegna
$log = Join-Path $Logs 'scena.log'
Remove-Item $log -ErrorAction SilentlyContinue
Remove-Item (Join-Path $Saved 'scena-prova.png') -ErrorAction SilentlyContinue
$comando = "Vox.ProvaScena $Pack secondi=$Secondi$(if ($Da -ge 0) { " da=$Da" })$(if (-not $Suono) { ' muta' }) esci".Replace('  ', ' ')
# In finestra e con la scheda video vera: il video si decodifica e si disegna come in gioco. -nosteam: la prova è da soli.
$lato = $Risoluzione -split 'x'
if ($lato.Count -ne 2) { Write-Output "scena: la risoluzione si scrive come 1280x720, non $Risoluzione"; exit 2 }
$riga = "`"$Uproject`" -game -windowed -ResX=$($lato[0]) -ResY=$($lato[1]) -nosplash -unattended -NoP4 -nosteam `"-abslog=$log`" `"-ExecCmds=$comando`""
$inizio = Get-Date
$p = Start-Process -FilePath $exe -ArgumentList $riga -PassThru
$fine = (Get-Date).AddSeconds($Attesa)
$finale = $null
while ((Get-Date) -lt $fine -and -not $p.HasExited) {
    if (Test-Path $log) {
        $finale = Select-String -Path $log -Pattern 'scena-prova: (FATTO|FALLITO,|FERMO)' -Encoding UTF8 | Select-Object -First 1
        if ($finale) { break }
    }
    Start-Sleep -Milliseconds 500
}
if (-not $p.HasExited) {
    $null = $p.WaitForExit(20000)
    if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue }
}
if (-not $finale -and (Test-Path $log)) {
    $finale = Select-String -Path $log -Pattern 'scena-prova: (FATTO|FALLITO,|FERMO)' -Encoding UTF8 | Select-Object -First 1
}
$secondiProva = [int]((Get-Date) - $inizio).TotalSeconds

$righe = New-Object System.Collections.Generic.List[string]
$righe.Add("Prova dello schermo della scena di VoxShow, $(Get-Date -Format 'dd/MM/yyyy HH:mm')")
$righe.Add('')
if (Test-Path $log) {
    foreach ($r in (Select-String -Path $log -Pattern 'scena-prova: |schermo: |LogMediaAssets: Error|LogElectra.*Error' -Encoding UTF8)) {
        $righe.Add(($r.Line -replace '^.*?Log\w+:\s*(Display:|Warning:|Error:)?\s*', '').Trim())
    }
}
$righe.Add('')
$righe.Add("Registro: $log")
$righe.Add("Fotografia: $(Join-Path $Saved 'scena-prova.png')")
Set-Content -Path $rapporto -Encoding UTF8 -Value $righe

if (-not $finale) {
    $motivo = if ($p.HasExited) { "il gioco si è chiuso prima della fine (codice $($p.ExitCode))" } else { "nessuna risposta in $Attesa s" }
    Write-Output "scena: FERMO, $motivo (registro in $log)"
    exit 2
}
$testo = ($finale.Line -replace '^.*?scena-prova:\s*', '').Trim()
if ($testo -like 'FATTO*') {
    Write-Output "scena: OK in $secondiProva s, $testo (rapporto in $rapporto)"
    exit 0
}
Write-Output "scena: $testo (rapporto in $rapporto)"
exit $(if ($testo -like 'FERMO*') { 2 } else { 1 })
