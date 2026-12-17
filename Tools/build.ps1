# Compila VoxShow e dice in una riga se è andata bene. Poi rifà i modelli di Astra cambiati (Tools\modelli.ps1) e la
# mappa grezza, se la pianta o i modelli di porte e finestre sono più nuovi.
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\build.ps1            l'editor (serve per giocare dall'editor e per i test)
#   powershell -ExecutionPolicy Bypass -File Tools\build.ps1 -Gioco     anche il gioco da solo (target Game)
#   ... -Configurazione DebugGame                                       un'altra configurazione (di base Development)
#   ... -AzioniParallele 2                                              meno compilazioni insieme (di base le sceglie UBT)
#   ... -SenzaMappa                                                     senza rifare la mappa (i modelli sì, se cambiati)
#   ... -SenzaModelli                                                   senza guardare i modelli (Tools\modelli.ps1)
# Registro completo in Saved\Logs\build.log. Codice di uscita 0 se è andata bene.

param(
    [switch]$Gioco,
    [string]$Configurazione = 'Development',
    [int]$AzioniParallele = 0,
    [switch]$SenzaMappa,
    [switch]$SenzaModelli
)

. "$PSScriptRoot\comune.ps1"

Stop-VoxSeEditorAperto 'build' 'Live Coding blocca la compilazione'

$buildBat = Join-Path (Get-VoxEngine) 'Engine\Build\BatchFiles\Build.bat'
$log = Join-Path $Logs 'build.log'
$extra = if ($AzioniParallele -gt 0) { " -MaxParallelActions=$AzioniParallele" } else { '' }
# Sempre con i blocchi della compilazione unita completi, come su una copia appena scaricata: senza, UBT toglie dai
# blocchi i file cambiati e due nomi uguali in file diversi (namespace anonimi, macro di windows.h) escono solo dopo.
$extra += ' -DisableAdaptiveUnity'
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

# I modelli di Astra si rifanno se è cambiato qualcosa da cui dipendono (Tools\modelli.ps1); senza Blender si va
# avanti con le porte provvisorie.
if (-not $SenzaModelli) {
    $esitoModelli = & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'modelli.ps1') -SeServe
    $esitoModelli = @($esitoModelli)[-1]
    if ($LASTEXITCODE -ne 0) { Write-Output "$riga; $esitoModelli"; exit 1 }
    if ($esitoModelli -notmatch 'niente da rifare') { $riga += '; ' + ($esitoModelli -replace '^modelli: OK, ', 'modelli ') }
}

# Le finiture specifiche di ingresso, ali e ristoro sono condivise con la visita.
# Al primo avvio le prepara lo stesso generatore, con i suoi blocchi LFS.
if (!$SenzaMappa -and !$SenzaModelli) {
    $esitoFiniture = & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'prepara_bivio.ps1') -SoloMappa -SeMancanoFiniture
    if ($LASTEXITCODE) { Write-Output "$riga; $esitoFiniture"; exit 1 }
}

# L_Casa si rifà se manca o se la pianta, lo script o i modelli di porte e finestre sono più nuovi.
if (-not $SenzaMappa) {
    $mappa = Join-Path $Progetto 'Content\VoxShow\Mappa\L_Casa.umap'
    $fonti = @((Join-Path $Progetto 'Data\pianta.json'), (Join-Path $PSScriptRoot 'genera_mappa.py')) +
        @('SM_Porta', 'SM_Telaio', 'SM_Finestra', 'SM_Piega' | ForEach-Object { Join-Path $Progetto "Content\VoxShow\Modelli\Stanze\$_.uasset" } |
            Where-Object { Test-Path $_ })
    foreach ($finitura in 'MI_Parquet','MI_Passatoia','MI_Fono','MI_Cielo') {
        $file = Join-Path $Progetto "Content\VoxShow\Materiali\$finitura.uasset"
        if (Test-Path -LiteralPath $file) { $fonti += $file }
    }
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
