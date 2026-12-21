# Due istanze per volta. Il secondo ospite entra dopo le otto regolazioni del primo.
# Uso: ./Tools/prova_luci_rete.ps1 [-SenzaBuild] [-ConRitardo]
param([switch]$SenzaBuild, [switch]$ConRitardo, [int]$Attesa = 180)

. "$PSScriptRoot\comune.ps1"
Stop-VoxSeEditorAperto 'luci in rete'
if (!$SenzaBuild) {
    & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'build.ps1') -SenzaMappa -SenzaModelli -AzioniParallele 2
    if ($LASTEXITCODE) { exit $LASTEXITCODE }
}
if ((Get-VoxRamLibera) -lt 3) { Write-Output 'luci in rete: servono 3 GB liberi per due istanze'; exit 2 }
$exe = Get-VoxEditorCmd
$prefisso = if ($ConRitardo) { 'luci-rete-ritardo' } else { 'luci-rete' }
$rapporto = Join-Path $Saved "$prefisso-report.txt"
$istanze = New-Object System.Collections.Generic.List[object]
$righe = New-Object System.Collections.Generic.List[string]
$righe.Add("VoxShow, luci degli otto studi in rete locale, $(Get-Date -Format 'dd/MM/yyyy HH:mm')")
$righe.Add('Ogni stato riporta RGB, percentuale, atmosfera, numero e impronta delle sorgenti per sala, dalla 01 alla 08.')

function Start-VoxLuci([string]$Ruolo) {
    $log = Join-Path $Logs "$prefisso-$Ruolo.log"
    if (Test-Path -LiteralPath $log) { Remove-Item -LiteralPath $log }
    $entra = if ($Ruolo -eq 'host') { 'Vox.Ospita' } else { 'Vox.Entra 127.0.0.1' }
    $riga = "`"$Uproject`" -game -nullrhi -nosound -nosplash -unattended -NoP4 -nosteam " +
        '-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False ' +
        '-ini:Engine:[OnlineSubsystem]:bHasVoiceEnabled=false,[Voice]:bEnabled=false ' +
        '-VoxLan -VoxMaxGiocatori=2 -multihome=127.0.0.1 -VoxProvaLuci ' +
        "`"-abslog=$log`" `"-ExecCmds=t.MaxFPS 45, $entra, Vox.ProvaLuciRete $Ruolo`""
    if ($ConRitardo) { $riga += ' -PktLag=50 -PktLoss=2' }
    $p = Start-Process -FilePath $exe -ArgumentList $riga -PassThru -WindowStyle Hidden
    $i = [pscustomobject]@{ Nome = $Ruolo; Processo = $p; Log = $log }
    $istanze.Add($i)
    return $i
}

function Stop-VoxLuci($Istanza) {
    if (!$Istanza.Processo.HasExited) {
        $Istanza.Processo.Kill()
        if (!$Istanza.Processo.WaitForExit(15000)) { throw "Non si ferma $($Istanza.Nome)" }
    }
}

function Wait-VoxLuci($Istanza, [string]$Segnale) {
    $fine = (Get-Date).AddSeconds($Attesa)
    while ((Get-Date) -lt $fine) {
        foreach ($i in $istanze) {
            if (!(Test-Path -LiteralPath $i.Log)) { continue }
            $errore = Select-String -LiteralPath $i.Log -Encoding UTF8 -Pattern 'luci-rete: FALLITO|Fatal error:|Assertion failed:|LogVoxShow: Error:' | Select-Object -First 1
            if ($errore) { throw "$($i.Nome) - $($errore.Line)" }
        }
        if ((Test-Path -LiteralPath $Istanza.Log) -and (Select-String -LiteralPath $Istanza.Log -SimpleMatch $Segnale -Quiet)) { return }
        if ($Istanza.Processo.HasExited) { throw "$($Istanza.Nome) è uscito prima di «$Segnale»" }
        Start-Sleep -Milliseconds 400
    }
    throw "Tempo scaduto per $($Istanza.Nome) - $Segnale"
}

function Compare-VoxLuci($Ospite, [int]$Da, [int]$A) {
    $precedente = $null
    foreach ($n in $Da..$A) {
        $chiave = 'luci-rete: quadro {0:D2} ' -f $n
        $coppia = foreach ($i in @($server, $Ospite)) {
            $r = @(Select-String -LiteralPath $i.Log -SimpleMatch $chiave -Encoding UTF8)
            if ($r.Count -ne 1) { throw "$($i.Nome) - quadro $n assente o ripetuto" }
            $valori = ($r[0].Line -replace '^.*luci-rete: quadro \d+ ', '').Trim()
            if ($valori -cnotmatch '^([0-9A-F]{6}/(100|[1-9]0)/[0-2]/[1-9][0-9]*/[0-9A-F]{8}( |$)){8}$') {
                throw "$($i.Nome) - quadro $n incompleto, $valori"
            }
            $valori
        }
        if ($coppia[0] -cne $coppia[1]) { throw "Stato o sorgenti diversi nel quadro $n tra host e $($Ospite.Nome)" }
        # Oltre allo stato replicato, devono restare invariate anche le impronte delle sette sale.
        $attuale = $coppia[0].Split(' ')
        if ($precedente) {
            $sala = if ($n -gt 16) { 7 } else { ($n-1) % 8 }
            foreach ($k in 0..7) {
                $cambiata = $attuale[$k] -cne $precedente[$k]
                if ($cambiata -ne ($k -eq $sala)) { throw "Variazione errata nella sala $($k+1) al quadro $n" }
            }
        }
        $precedente = $attuale
        $righe.Add("OK  host e $($Ospite.Nome)  quadro $n  $($coppia[0])")
    }
}

$esito = 0
try {
    $server = Start-VoxLuci 'host'
    Wait-VoxLuci $server 'rete: serata aperta'
    $primo = Start-VoxLuci 'ospite'
    Wait-VoxLuci $primo 'luci-rete: FATTO'
    Wait-VoxLuci $server 'luci-rete: quadro 08 '
    Wait-VoxLuci $primo 'luci-rete: anteprima annullata e studio estraneo invariato'
    Compare-VoxLuci $primo 0 8
    Stop-VoxLuci $primo
    $secondo = Start-VoxLuci 'rientro'
    Wait-VoxLuci $secondo 'luci-rete: FATTO'
    Wait-VoxLuci $server 'luci-rete: FATTO'
    Compare-VoxLuci $secondo 8 18
    if ($ConRitardo) {
        foreach ($i in $istanze) {
            foreach ($voce in 'PktLag set to 50', 'PktLoss set to 2') {
                if (!(Select-String -LiteralPath $i.Log -SimpleMatch $voce -Quiet)) { throw "$($i.Nome) - manca $voce" }
            }
        }
        $righe.Add('Ritardo simulato di 50 ms e perdita del 2% in uscita su tutte le istanze.')
    }
    $righe.Add('20 confronti superati sugli otto studi, inclusi ingresso tardivo, rotella e ripristino.')
} catch {
    $esito = 1
    $righe.Add("FALLITO  $($_.Exception.Message)")
} finally {
    foreach ($i in $istanze) {
        try { Stop-VoxLuci $i } catch { $esito = 1; $righe.Add("FALLITO  $($_.Exception.Message)") }
    }
    $righe.Add("Registri in $Logs\$prefisso-*.log")
    Set-Content -LiteralPath $rapporto -Value $righe -Encoding UTF8
}
Write-Output $righe[$righe.Count-2]
Write-Output "Rapporto in $rapporto"
exit $esito
