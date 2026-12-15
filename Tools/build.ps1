# Compila VoxShow e dice in una riga se è andata bene. Poi rigenera la mappa grezza se la pianta è più nuova.
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\build.ps1            l'editor (serve per giocare dall'editor e per i test)
#   powershell -ExecutionPolicy Bypass -File Tools\build.ps1 -Gioco     anche il gioco da solo (target Game)
#   ... -Configurazione DebugGame                                       un'altra configurazione (di base Development)
#   ... -AzioniParallele 2                                              meno compilazioni insieme (di base le sceglie UBT)
# Registro completo in Saved\Logs\build.log. Codice di uscita 0 se è andata bene.

param(
    [switch]$Gioco,
    [string]$Configurazione = 'Development',
    [int]$AzioniParallele = 0,
    [switch]$SenzaMappa
)

. "$PSScriptRoot\comune.ps1"

$aperti = @(Get-VoxEditorAperti)
if ($aperti.Count -gt 0) {
    $elenco = ($aperti | ForEach-Object { "$($_.ProcessName) ($($_.Id))" }) -join ', '
    $filePid = Join-Path $Saved 'editor-mcp.pid'
    $come = if ((Test-Path $filePid) -and ($aperti.Id -contains [int](Get-Content $filePid))) { 'Chiudilo con Tools\editor_mcp.ps1 -Ferma' } else { 'Chiudilo' }
    Write-Output "build: FERMO, c'è un editor di Unreal aperto: $elenco. $come (Live Coding blocca la compilazione), poi rilancia."
    exit 2
}

$buildBat = Join-Path (Get-VoxEngine) 'Engine\Build\BatchFiles\Build.bat'
$log = Join-Path $Logs 'build.log'
$extra = if ($AzioniParallele -gt 0) { " -MaxParallelActions=$AzioniParallele" } else { '' }
$target = @('VoxShowEditor')
if ($Gioco) { $target += 'VoxShow' }

$inizio = Get-Date
$righe = @()
foreach ($t in $target) {
    $logT = if ($t -eq 'VoxShowEditor') { $log } else { Join-Path $Logs "build-$t.log" }
    $codice = Invoke-VoxComando "`"$buildBat`" $t Win64 $Configurazione `"-Project=$Uproject`" -WaitMutex$extra" $logT
    $testo = Get-Content $logT -ErrorAction SilentlyContinue
    $errori = @($testo | Where-Object { $_ -match ': (fatal )?error|^\s*(Error|ERROR):|Unable to build' })
    # gli avvisi nostri: quelli che nominano file del progetto (gli altri sono dell'engine o del compilatore)
    $avvisi = @($testo | Where-Object { $_ -match 'warning' -and $_ -match [regex]::Escape($Progetto) })
    if ($codice -ne 0) {
        $primo = if ($errori.Count -gt 0) { $errori[0].Trim() } else { "Build.bat è uscito con codice $codice" }
        if ($primo.Length -gt 220) { $primo = $primo.Substring(0, 220) + '…' }
        Write-Output "build: ERRORE in $t $Configurazione ($($errori.Count) errori): $primo (registro in $logT)"
        exit 1
    }
    $righe += if ($avvisi.Count -gt 0) { "$t con $($avvisi.Count) avvisi nel nostro codice (vedi $logT)" } else { $t }
}
$secondi = [int]((Get-Date) - $inizio).TotalSeconds
$riga = "build: OK, $($righe -join ' e ') $Configurazione in $secondi s"

# La mappa grezza si rifà se manca o se la pianta o lo script sono più nuovi.
if (-not $SenzaMappa) {
    $mappa = Join-Path $Progetto 'Content\VoxShow\Mappa\L_Casa.umap'
    $fonti = @((Join-Path $Progetto 'Data\pianta.json'), (Join-Path $PSScriptRoot 'genera_mappa.py'))
    $vecchia = -not (Test-Path $mappa)
    if (-not $vecchia) {
        $quando = (Get-Item $mappa).LastWriteTime
        $vecchia = @($fonti | Where-Object { (Get-Item $_).LastWriteTime -gt $quando }).Count -gt 0
    }
    if ($vecchia) {
        $esitoMappa = & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'genera_mappa.ps1')
        if ($LASTEXITCODE -ne 0) { Write-Output "$riga; $esitoMappa"; exit 1 }
        $riga += '; mappa rigenerata'
    }
}
Write-Output $riga
exit 0
