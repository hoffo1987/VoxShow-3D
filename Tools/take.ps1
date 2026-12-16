# Prova la take (compito 010) con un pack vero: il gioco si apre in finestra, uno schermo davanti al giocatore fa
# ripartire la scena un secondo prima di una battuta (muta, come nella stanza di chi doppia), il giocatore va ON AIR e
# il microfono registra fino alla fine dell'originale più mezzo secondo. Poi la take si rifinisce come in VoxShow 2D
# (pre-roll azzerato, silenzi tolti, attacco sull'originale, picco a -1 dBFS) e si salva in Saved\Take\<pack>\<battuta>.wav.
# Di solito il microfono è finto: ridice la battuta originale con -Ritardo secondi di ritardo, quindi si sa dove deve
# finire l'attacco (entro 20 ms) e quanto deve misurare il ritardo (entro 30 ms). Dopo, la scena si riascolta con la
# take al posto dell'originale. La take finta va in Saved\Prove\Take: le take vere in Saved\Take non devono cambiare
# (lo controlla con le impronte dei file).
# Col microfono finto, una seconda volta, le take che non si fanno (Vox.Take casi): la stanza che non tace, il microfono
# che non parte, la take annullata mentre si rifinisce, lo schermo che sparisce. Ognuna finisce una volta sola, con un
# errore, senza scena, microfono o ON AIR accesi.
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\take.ps1                 compila se serve, poi la prova (video più piccolo)
#   ... -Pack 12 -Battuta b3                                                il pack numero 12 di Vox.Pack (o la sua chiave), la battuta b3 (o il numero)
#   ... -Ritardo -0.2                                                       il microfono finto in anticipo di 0,2 s
#   ... -Vero                                                               il microfono vero: parla tu quando arriva la battuta (con il suono)
#   ... -Suono                                                              la scena anche alle casse col microfono finto
#   ... -SenzaRiascolto                                                     senza riascoltare la scena con la take
#   ... -SenzaCasi                                                          senza la seconda volta (i casi d'errore)
#   ... -SenzaBuild                                                         senza compilare prima
# Registri in Saved\Logs\take.log e take-casi.log, rapporto in Saved\take-report.txt. Codice di uscita 0 se va bene.

param([string]$Pack = '', [string]$Battuta = '', [double]$Ritardo = 0.3, [switch]$Vero, [switch]$Suono,
    [switch]$SenzaRiascolto, [switch]$SenzaCasi, [string]$Risoluzione = '1280x720', [switch]$SenzaBuild, [int]$Attesa = 600)

. "$PSScriptRoot\comune.ps1"

Stop-VoxSeEditorAperto 'take' 'servono la RAM e la scheda video libere'

$rapporto = Join-Path $Saved 'take-report.txt'
Remove-Item $rapporto -ErrorAction SilentlyContinue

if (-not $SenzaBuild) {
    $esitoBuild = & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'build.ps1') -SenzaMappa
    $codiceBuild = $LASTEXITCODE
    if ($codiceBuild -ne 0) {
        Write-Output $esitoBuild
        Write-Output 'take: non provata, la build non è andata'
        exit $(if ($codiceBuild -eq 2) { 2 } else { 1 })
    }
}

$exe = Join-Path (Get-VoxEngine) 'Engine\Binaries\Win64\UnrealEditor.exe'  # con la finestra: qui si disegna
$lato = $Risoluzione -split 'x'
if ($lato.Count -ne 2) { Write-Output "take: la risoluzione si scrive come 1280x720, non $Risoluzione"; exit 2 }
$cartellaTake = Join-Path $Saved 'Take'

# Le impronte delle take vere: col microfono finto non devono cambiare.
function Get-VoxImpronteTake {
    $impronte = @{}
    if (Test-Path $cartellaTake) {
        foreach ($file in (Get-ChildItem $cartellaTake -Recurse -File)) { $impronte[$file.FullName] = (Get-FileHash $file.FullName -Algorithm SHA256).Hash }
    }
    return $impronte
}

# Una volta del gioco con Vox.Take: la riga finale (FATTO, FALLITO o FERMO), o il motivo per cui non c'è.
function Invoke-VoxProvaTake([string[]]$parti, [string]$log) {
    Remove-Item $log -ErrorAction SilentlyContinue
    $comando = (@('Vox.Take') + $parti + @('esci')) -join ' '
    # In finestra e con la scheda audio vera: l'orologio della scena viene da lì. Il volume resta anche se la finestra
    # non è davanti (di solito Unreal lo azzera). -nosteam: la prova è da soli.
    $riga = "`"$Uproject`" -game -windowed -ResX=$($lato[0]) -ResY=$($lato[1]) -nosplash -unattended -NoP4 -nosteam -ini:Engine:[Audio]:UnfocusedVolumeMultiplier=1.0 `"-abslog=$log`" `"-ExecCmds=$comando`""
    $p = Start-Process -FilePath $exe -ArgumentList $riga -PassThru
    $fine = (Get-Date).AddSeconds($Attesa)
    $finale = $null
    $schema = 'take-prova: (FATTO|FALLITO|FERMO)'
    while ((Get-Date) -lt $fine -and -not $p.HasExited) {
        if (Test-Path $log) {
            $finale = Select-String -Path $log -Pattern $schema -Encoding UTF8 | Select-Object -First 1
            if ($finale) { break }
        }
        Start-Sleep -Milliseconds 500
    }
    if (-not $p.HasExited) {
        $null = $p.WaitForExit(20000)
        if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue }
    }
    if (-not $finale -and (Test-Path $log)) {
        $finale = Select-String -Path $log -Pattern $schema -Encoding UTF8 | Select-Object -First 1
    }
    if (-not $finale) {
        $motivo = if ($p.HasExited) { "il gioco si è chiuso prima della fine (codice $($p.ExitCode))" } else { "nessuna risposta in $Attesa s" }
        return "FERMO, $motivo (registro in $log)"
    }
    return ($finale.Line -replace '^.*?take-prova:\s*', '').Trim()
}

$improntePrima = Get-VoxImpronteTake
$parti = @()
if ($Pack) { $parti += $Pack }
if ($Battuta) { $parti += "battuta=$Battuta" }
$partiTake = $parti
if (-not $Vero) { $partiTake += "finto=$($Ritardo.ToString([Globalization.CultureInfo]::InvariantCulture))" }
if (-not $SenzaRiascolto) { $partiTake += 'ascolta' }
if (-not $Vero -and -not $Suono) { $partiTake += 'muta' }
if ($Vero) { Write-Output 'take: in alto nella finestra c''è la battuta da dire; dilla quando lo schermo arriva al suo punto (lì è muta)' }
$inizio = Get-Date
$log = Join-Path $Logs 'take.log'
$esiti = [ordered]@{}
$esiti['take'] = Invoke-VoxProvaTake $partiTake $log
$logCasi = Join-Path $Logs 'take-casi.log'
if (-not $Vero -and -not $SenzaCasi) {
    $esiti['casi'] = Invoke-VoxProvaTake ($parti + 'casi' + 'muta') $logCasi
}
if (-not $Vero) {
    $improntaDopo = Get-VoxImpronteTake
    $cambiate = @(@($improntePrima.Keys) + @($improntaDopo.Keys) | Sort-Object -Unique | Where-Object { $improntePrima[$_] -ne $improntaDopo[$_] })
    $esiti['take vere'] = if ($cambiate.Count -eq 0) { "FATTO, le take vere in Saved\Take non sono cambiate ($($improntePrima.Count) file)" } else { "FALLITO, la prova ha toccato le take vere: $($cambiate -join ', ')" }
}
$secondiProva = [int]((Get-Date) - $inizio).TotalSeconds

$righe = New-Object System.Collections.Generic.List[string]
$righe.Add("Prova della take di VoxShow, $(Get-Date -Format 'dd/MM/yyyy HH:mm')")
foreach ($registro in @($log, $logCasi)) {
    if (-not (Test-Path $registro)) { continue }
    $righe.Add('')
    foreach ($r in (Select-String -Path $registro -Pattern 'take-prova: |take: |voce: |LogAudioCaptureCore' -Encoding UTF8)) {
        $righe.Add(($r.Line -replace '^.*?Log\w+:\s*(Display:|Warning:|Error:)?\s*', '').Trim())
    }
}
$righe.Add('')
foreach ($voce in $esiti.Keys) { $righe.Add("$($voce): $($esiti[$voce])") }
$righe.Add('')
$righe.Add("Registri: $log, $logCasi")
Set-Content -Path $rapporto -Encoding UTF8 -Value $righe

$fermi = @($esiti.Values | Where-Object { $_ -like 'FERMO*' })
$falliti = @($esiti.Values | Where-Object { $_ -notlike 'FATTO*' -and $_ -notlike 'FERMO*' })
if ($fermi.Count -eq 0 -and $falliti.Count -eq 0) {
    Write-Output "take: OK in $secondiProva s, $($esiti['take'])$(if ($esiti.Contains('casi')) { "; $($esiti['casi'])" }) (rapporto in $rapporto)"
    exit 0
}
$primo = $esiti.Keys | Where-Object { $esiti[$_] -notlike 'FATTO*' } | Select-Object -First 1
Write-Output "take: $primo, $($esiti[$primo]) (rapporto in $rapporto)"
exit $(if ($falliti.Count -eq 0) { 2 } else { 1 })
