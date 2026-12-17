# Prova di rete del 040. Due istanze alla volta su 127.0.0.1, poi un ospite nuovo a partita avviata.
# Uso: powershell -ExecutionPolicy Bypass -File Tools\prova_oggetti.ps1 [-SenzaBuild | -Pacchetto] [-Tutti | -ConFoto] [-ConRitardo]
param([switch]$SenzaBuild, [switch]$Pacchetto, [int]$Attesa = 180, [switch]$Tutti, [switch]$ConFoto, [switch]$ConRitardo)

. "$PSScriptRoot\comune.ps1"
if ($ConFoto -and $Tutti) { throw 'Le foto riguardano la prova base, usare -ConFoto senza -Tutti' }
Stop-VoxSeEditorAperto 'oggetti'
if ($Pacchetto) {
    $exe = Join-Path $Saved 'Pacchetto\Windows\VoxShow\Binaries\Win64\VoxShow.exe'
    if (!(Test-Path -LiteralPath $exe -PathType Leaf)) { throw "Manca il pacchetto in $exe" }
    $base = ''
} else {
    if (!$SenzaBuild) {
        & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'build.ps1')
        if ($LASTEXITCODE) { exit $LASTEXITCODE }
    }
    $exe = Get-VoxEditorCmd
    # La prova usa due processi dello stesso editor. Non serve la porta del server MCP.
    $base = "`"$Uproject`" -game " +
        '-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False '
}
if ((Get-VoxRamLibera) -lt 3) {
    Write-Output 'oggetti: FERMO, servono 3 GB liberi per le due istanze'
    exit 2
}

$prefisso = if ($Tutti) { 'oggetti-tutti' } else { 'oggetti' }
if ($ConRitardo) { $prefisso += '-ritardo' }
$rapporto = Join-Path $Saved "$prefisso-report.txt"
$foto = Join-Path $Saved 'Foto\Oggetti'
if ($ConFoto) { New-Item -ItemType Directory -Force -Path $foto | Out-Null }
$istanze = New-Object System.Collections.Generic.List[object]
$righe = New-Object System.Collections.Generic.List[string]
$righe.Add("Oggetti in rete, $(Get-Date -Format 'dd/MM/yyyy HH:mm'), $exe")

function Start-VoxOggetti([string]$Ruolo) {
    $log = Join-Path $Logs "$prefisso-$Ruolo.log"
    if (Test-Path -LiteralPath $log) { Remove-Item -LiteralPath $log }
    $entra = if ($Ruolo -eq 'host') { 'Vox.Ospita' } else { 'Vox.Entra 127.0.0.1' }
    $grafica = if ($ConFoto -and $Ruolo -eq 'host') {
        "-windowed -ResX=1280 -ResY=720 -VoxFotoOggetti=`"$foto`""
    } else { '-nullrhi' }
    if ($Tutti) { $grafica += ' -VoxProvaTutti' }
    if ($ConRitardo) { $grafica += ' -PktLag=50 -PktLoss=2' }
    $riga = $base + "$grafica -nosound -nosplash -unattended -NoP4 -nosteam -VoxLan -VoxMaxGiocatori=2 " +
        "-multihome=127.0.0.1 -VoxProvaOggetti `"-abslog=$log`" `"-ExecCmds=$entra, Vox.ProvaOggetti $Ruolo`""
    $processo = Start-Process -FilePath $exe -ArgumentList $riga -PassThru -WindowStyle Hidden
    $i = [pscustomobject]@{ Nome = $Ruolo; Processo = $processo; Log = $log }
    $istanze.Add($i)
    return $i
}

function Stop-VoxOggetti($Istanza) {
    if (!$Istanza.Processo.HasExited) {
        $Istanza.Processo.Kill()
        if (!$Istanza.Processo.WaitForExit(15000)) { throw "Non si ferma $($Istanza.Nome)" }
    }
}

# Se l'altra copia segnala un errore, interrompi anche l'attesa sulla prima.
function Wait-VoxOggetti($Istanza, [string]$Segnale) {
    $fine = (Get-Date).AddSeconds($Attesa)
    while ((Get-Date) -lt $fine) {
        foreach ($i in $istanze) {
            if (Test-Path -LiteralPath $i.Log) {
                $errore = Select-String -LiteralPath $i.Log -Encoding UTF8 -Pattern 'oggetti-prova: FALLITO|Fatal error:|Assertion failed:' | Select-Object -First 1
                if ($errore) { throw "$($i.Nome) - $($errore.Line)" }
            }
        }
        if (Test-Path -LiteralPath $Istanza.Log) {
            if (Select-String -LiteralPath $Istanza.Log -Encoding UTF8 -Pattern $Segnale -Quiet) { return }
        }
        if ($Istanza.Processo.HasExited) { throw "$($Istanza.Nome) è uscito prima di «$Segnale»" }
        Start-Sleep -Milliseconds 400
    }
    throw "Tempo scaduto per $($Istanza.Nome) - $Segnale"
}

function Read-VoxOggetti($Istanza, [string]$Segnale) {
    $match = Select-String -LiteralPath $Istanza.Log -Encoding UTF8 -Pattern "oggetti-prova: $Segnale" | Select-Object -First 1
    if (!$match) { throw "Manca «$Segnale» su $($Istanza.Nome)" }
    return ($match.Line -replace '^.*oggetti-prova: ', '').Trim()
}

function Test-VoxOggetti($Istanza, [string]$Segnale) {
    $testo = Read-VoxOggetti $Istanza $Segnale
    $righe.Add("OK       $($Istanza.Nome) - $testo")
}

# Confronto indipendente della posa effettiva nelle due copie, non del pacchetto che la trasporta.
function Compare-VoxPosa($Ospite, [string]$Fase) {
    $a, $b = foreach ($i in @($server, $Ospite)) {
        $linea = Read-VoxOggetti $i "posa $Fase "
        $valori = @($linea.Split(' ') | Select-Object -Skip 2 | ForEach-Object {
            $n = [double]::Parse($_, [Globalization.CultureInfo]::InvariantCulture)
            if ([double]::IsNaN($n) -or [double]::IsInfinity($n)) { throw "Posa non valida in $Fase" }
            $n
        })
        if ($valori.Count -ne 8) { throw "Posa incompleta in $Fase" }
        ,$valori
    }
    if ($a[0] -ne $b[0]) { throw "Oggetto diverso in $Fase" }
    $d2 = 0.0
    foreach ($k in 1..3) { $d2 += [math]::Pow($a[$k] - $b[$k], 2) }
    $dot = 0.0
    foreach ($k in 4..7) { $dot += $a[$k] * $b[$k] }
    $cm = [math]::Sqrt($d2)
    $gradi = 360 * [math]::Acos([math]::Min(1.0, [math]::Abs($dot))) / [math]::PI
    $misure = "$($Ospite.Nome) - $Fase, oggetto $($a[0]), scarto $([math]::Round($cm,3)) cm e $([math]::Round($gradi,2)) gradi"
    if ($cm -gt 1 -or $gradi -gt 2) { throw $misure }
    $righe.Add("OK       $misure")
}

$esito = 0
$inizio = Get-Date
try {
    $server = Start-VoxOggetti 'host'
    Wait-VoxOggetti $server 'rete: serata aperta'
    $primo = Start-VoxOggetti 'ospite'
    if ($Tutti) {
        Wait-VoxOggetti $primo 'oggetti-prova: FATTO'
        Wait-VoxOggetti $server 'oggetti-prova: FATTO'
        foreach ($i in $istanze) { Test-VoxOggetti $i 'inventario' }
        Test-VoxOggetti $server 'mira in sede 30 su 30'
        $preseHost = Read-VoxOggetti $server 'prese simultanee'
        $preseOspite = Read-VoxOggetti $primo 'prese simultanee'
        if ($preseHost -ne $preseOspite) { throw 'I giocatori non vedono le stesse prese simultanee' }
        $righe.Add("OK       $preseHost su entrambe le copie")
        foreach ($n in 0..29) {
            $s = Read-VoxOggetti $server "volo $n "
            $o = Read-VoxOggetti $primo "volo $n "
            if (($s -split ',')[0] -ne ($o -split ',')[0]) { throw "Oggetto diverso alla posizione $n" }
            $righe.Add("OK       host - $s / ospite - $o")
        }
    } else {
        Wait-VoxOggetti $primo 'oggetti-prova: esco con il cuscino'
        Wait-VoxOggetti $server 'oggetti-prova: pronto per il rientro'
        Stop-VoxOggetti $primo
        $secondo = Start-VoxOggetti 'rientro'
        Wait-VoxOggetti $secondo 'oggetti-prova: FATTO'
        Wait-VoxOggetti $server 'oggetti-prova: FATTO'
        foreach ($i in $istanze) { Test-VoxOggetti $i 'inventario' }
        Test-VoxOggetti $server 'presa contesa'
        foreach ($i in @($server, $primo)) {
            Test-VoxOggetti $i 'rotazione'
            Test-VoxOggetti $i 'lancio del libro'
            Test-VoxOggetti $i 'ripresa del libro'
        }
        Compare-VoxPosa $primo 'lancio'
        Compare-VoxPosa $primo 'rilascio'
        Test-VoxOggetti $server 'caduta dopo lo scollegamento'
        Compare-VoxPosa $secondo 'rilascio'
        Compare-VoxPosa $secondo 'caduta'
        foreach ($i in @($server, $secondo)) { Test-VoxOggetti $i 'lancio del cuscino' }
        Compare-VoxPosa $secondo 'cuscino'
        if ($ConFoto) {
            foreach ($nome in 'presa','carica','cuscino') {
                $f = Get-Item -LiteralPath (Join-Path $foto "$nome.png") -ErrorAction Stop
                if ($f.Length -le 0 -or $f.LastWriteTime -lt $inizio) { throw "Foto mancante o precedente alla prova, $nome" }
                Test-VoxOggetti $server "foto $nome"
            }
        }
    }
    if ($ConRitardo) {
        foreach ($i in $istanze) {
            foreach ($voce in 'PktLag set to 50', 'PktLoss set to 2') {
                if (!(Select-String -LiteralPath $i.Log -SimpleMatch -Pattern $voce -Quiet)) {
                    throw "$($i.Nome) - simulazione di rete non confermata, $voce"
                }
            }
            $righe.Add("OK       $($i.Nome) - simulazione attiva, 50 ms e 2% di perdita in uscita")
        }
    }
} catch {
    $esito = 1
    $righe.Add("FALLITO  $($_.Exception.Message)")
} finally {
    foreach ($i in $istanze) {
        try { Stop-VoxOggetti $i } catch { $esito = 1; $righe.Add("FALLITO  $($_.Exception.Message)") }
    }
    $righe.Add("Registri in $Logs\$prefisso-*.log")
    Set-Content -LiteralPath $rapporto -Value $righe -Encoding UTF8
}
$passi = @($righe -match '^OK ').Count
if ($esito) {
    Write-Output "oggetti: $($righe -match '^FALLITO' | Select-Object -First 1) (rapporto in $rapporto)"
} else {
    Write-Output "oggetti: OK, $passi su $passi in $([int]((Get-Date) - $inizio).TotalSeconds) s (rapporto in $rapporto)"
}
exit $esito
