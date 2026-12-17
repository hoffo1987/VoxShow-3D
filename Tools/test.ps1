# Lancia i test automatici di Source/VoxShowTests senza finestra e scrive un rapporto leggibile in Saved\test-report.txt.
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\test.ps1                    compila se serve, poi tutti i test VoxShow
#   powershell -ExecutionPolicy Bypass -File Tools\test.ps1 -Filtro VoxShow.Pack   solo una parte
#   powershell -ExecutionPolicy Bypass -File Tools\test.ps1 -SenzaBuild        senza compilare prima
# Prima prova la pianta senza Unreal (Tools\prova_pianta.py, se c'è Python).
# Dice in una riga com'è andata; codice di uscita 0 se passano tutti, 2 se un editor è aperto (non parte niente).

param([string]$Filtro = 'VoxShow', [switch]$SenzaBuild)

. "$PSScriptRoot\comune.ps1"

# Con un editor aperto i test girerebbero su moduli vecchi, in un secondo editor: non si parte, anche con -SenzaBuild.
Stop-VoxSeEditorAperto 'test' 'i test girerebbero su moduli vecchi'
if (-not $SenzaBuild) {
    $esitoBuild = & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'build.ps1') -SenzaMappa
    $codiceBuild = $LASTEXITCODE
    if ($codiceBuild -ne 0) {
        Write-Output $esitoBuild
        Write-Output 'test: non lanciati, la build non è andata'
        exit $(if ($codiceBuild -eq 2) { 2 } else { 1 })
    }
}

$nota = ''
$python = Get-Command python -ErrorAction SilentlyContinue
if ($python) {
    $env:PYTHONIOENCODING = 'utf-8'
    $pianta = (& $python.Source (Join-Path $PSScriptRoot 'prova_pianta.py') | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) {
        Write-Output "test: FALLITA la prova della pianta: $pianta"
        exit 1
    }
    $bivio = (& $python.Source -B (Join-Path $PSScriptRoot 'prova_bivio.py') | Out-String).Trim()
    if ($LASTEXITCODE -ne 0) {
        Write-Output "test: FALLITA la prova delle due ali: $bivio"
        exit 1
    }
} else {
    $nota = ' (senza la prova della pianta: manca Python)'
}

$cartella = Join-Path $Saved 'Automation\Rapporto'
$log = Join-Path $Logs 'test.log'
$rapporto = Join-Path $Saved 'test-report.txt'
Remove-Item $cartella -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item $log, $rapporto -ErrorAction SilentlyContinue

$riga = "`"$(Get-VoxEditorCmd)`" `"$Uproject`" `"-ExecCmds=Automation RunTests $Filtro;Quit`" " +
        "`"-TestExit=Automation Test Queue Empty`" `"-ReportExportPath=$cartella`" `"-abslog=$log`" " +
        '-unattended -nullrhi -nosplash -nosound -NoP4'
$inizio = Get-Date
$codice = Invoke-VoxComando $riga (Join-Path $Logs 'test-console.log')
$secondi = [int]((Get-Date) - $inizio).TotalSeconds

$indice = Join-Path $cartella 'index.json'
if (-not (Test-Path $indice)) {
    $crash = if (Test-Path $log) { Select-String -Path $log -Pattern 'Fatal error|Assertion failed|Unhandled Exception' | Select-Object -First 1 }
    $motivo = if ($crash) { $crash.Line.Trim() } else { "l'editor è uscito con codice $codice senza rapporto" }
    Set-Content -Path $rapporto -Encoding UTF8 -Value "Test di VoxShow: NON FINITI`r`n$motivo`r`nRegistro: $log"
    Write-Output "test: ERRORE, $motivo (registro in $log)"
    exit 1
}

# Un rapporto tutto verde non basta: conta anche come è uscito l'editor.
$uscita = if ($codice -ne 0) { "l'editor è uscito con codice $codice" } else { '' }

$r = Get-Content $indice -Raw -Encoding UTF8 | ConvertFrom-Json
$tests = @($r.tests)
$stati = @{ 'Success' = 'OK'; 'Fail' = 'FALLITO'; 'NotRun' = 'NON ESEGUITO'; 'InProcess' = 'NON FINITO'; 'Skipped' = 'SALTATO' }
$testo = New-Object System.Collections.Generic.List[string]
$testo.Add("Test di VoxShow, $(Get-Date -Format 'dd/MM/yyyy HH:mm'), filtro «$Filtro»$nota")
$testo.Add("Risultato: $($r.succeeded + $r.succeededWithWarnings) passati, $($r.failed) falliti, $($r.notRun) non eseguiti, in $secondi s")
$testo.Add('')
foreach ($t in ($tests | Sort-Object fullTestPath)) {
    $stato = if ($stati.ContainsKey($t.state)) { $stati[$t.state] } else { $t.state }
    $testo.Add(('{0,-13}{1}  ({2:0.###} s)' -f $stato, $t.fullTestPath, $t.duration))
    foreach ($e in @($t.entries)) {
        $tipo = switch ($e.event.type) { 'Error' { 'errore' } 'Warning' { 'avviso' } default { $null } }
        if (-not $tipo) { continue }
        $dove = if ($e.filename) { " [$(Split-Path $e.filename -Leaf):$($e.lineNumber)]" } else { '' }
        $testo.Add("             ${tipo}: $($e.event.message)$dove")
    }
}
if ($uscita) { $testo.Add(''); $testo.Add("ATTENZIONE: $uscita.") }
$testo.Add('')
$testo.Add("Registro dell'editor: $log")
Set-Content -Path $rapporto -Encoding UTF8 -Value $testo

$falliti = @($tests | Where-Object { $_.state -ne 'Success' })
if ($tests.Count -eq 0) {
    Write-Output "test: ERRORE, nessun test trovato con il filtro «$Filtro» (rapporto in $rapporto)"
    exit 1
}
if ($falliti.Count -gt 0) {
    $primo = $falliti[0]
    $errore = @($primo.entries | Where-Object { $_.event.type -eq 'Error' } | Select-Object -First 1)
    $perche = if ($errore.Count -gt 0) { ": $($errore[0].event.message)" } else { '' }
    if ($perche.Length -gt 200) { $perche = $perche.Substring(0, 200) + '…' }
    Write-Output "test: FALLITI $($falliti.Count) su $($tests.Count), il primo è $($primo.fullTestPath)$perche (rapporto in $rapporto)$nota"
    exit 1
}
if ($uscita) {
    Write-Output "test: ERRORE, i test sono passati ($($tests.Count) su $($tests.Count)) ma $uscita (rapporto in $rapporto, registro in $log)"
    exit 1
}
Write-Output "test: OK, $($tests.Count) su $($tests.Count) in $secondi s (rapporto in $rapporto)$nota"
exit 0
