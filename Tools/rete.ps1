# Prova la serata in rete su questo PC, senza bisogno di amici, e dice in una riga com'è andata.
#   1. Un host apre una serata (in rete locale, senza Steam) con posto per due giocatori, sé compreso.
#   2. Un ospite entra: l'host deve contarlo, 2 su 2.
#   3. Un secondo ospite bussa: deve restare fuori e leggere che la serata è piena.
#   4. Il gioco parte senza Steam in «Doppia da solo» e lo dice. Se Steam è chiuso è la prova vera; se è aperto si
#      finge che non ci sia (-nosteam).
#   Con -ConSteam, e Steam aperto, anche: l'host apre una lobby privata di Steam e ascolta sul relay di Valve.
#   Con -Pacchetto la stessa prova usa il gioco cucinato di Tools\pacchetto.ps1 invece dell'editor: è il controllo da
#   fare prima di dare lo zip agli amici.
# Tutte le istanze ascoltano solo su 127.0.0.1: niente finestre del firewall.
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\rete.ps1              compila se serve, poi la prova
#   ... -SenzaBuild                                                       senza compilare prima
#   ... -ConSteam                                                         anche la lobby di Steam
#   ... -Pacchetto                                                        con il gioco di Saved\Pacchetto
# Registri in Saved\Logs\rete-*.log, rapporto in Saved\rete-report.txt. Codice di uscita 0 se va tutto bene.

param([switch]$SenzaBuild, [switch]$ConSteam, [switch]$Pacchetto, [int]$Attesa = 180)

. "$PSScriptRoot\comune.ps1"

# Prima di tutto, così il rapporto precedente resta com'è.
Stop-VoxSeEditorAperto 'rete' 'servono la RAM e i moduli liberi'

$rapporto = Join-Path $Saved 'rete-report.txt'
Remove-Item $rapporto -ErrorAction SilentlyContinue

if ($Pacchetto) {
    # Il gioco vero, non il lanciatore VoxShow.exe che gli sta sopra: così fermarlo ferma davvero il gioco.
    $exe = Join-Path $Saved 'Pacchetto\Windows\VoxShow\Binaries\Win64\VoxShow.exe'
    if (-not (Test-Path $exe)) {
        Write-Output "rete: FERMO, non c'è il pacchetto ($exe). Fallo con Tools\pacchetto.ps1."
        exit 2
    }
    $SenzaBuild = $true
}
if (-not $SenzaBuild) {
    $esitoBuild = & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'build.ps1')
    $codiceBuild = $LASTEXITCODE
    if ($codiceBuild -ne 0) {
        Write-Output $esitoBuild
        Write-Output 'rete: non provata, la build non è andata'
        exit $(if ($codiceBuild -eq 2) { 2 } else { 1 })
    }
}
$ram = Get-VoxRamLibera
if ($ram -lt 4) {
    Write-Output "rete: FERMO, ci sono solo $ram GB di RAM liberi e ne servono circa 4 per tre istanze del gioco. Chiudi qualcosa e rilancia."
    exit 2
}

if (-not $Pacchetto) { $exe = Get-VoxEditorCmd }
# Il gioco cucinato non ha bisogno del progetto e di -game: è già il gioco.
$base = if ($Pacchetto) { '' } else { "`"$Uproject`" -game " }
$steamAperto = @(Get-Process -Name 'steam' -ErrorAction SilentlyContinue).Count -gt 0
$istanze = New-Object System.Collections.Generic.List[object]
$righe = New-Object System.Collections.Generic.List[string]
$quale = if ($Pacchetto) { 'con il pacchetto' } else { "con l'editor" }
$righe.Add("Prova di rete di VoxShow $quale, $(Get-Date -Format 'dd/MM/yyyy HH:mm')")
$righe.Add('')

# Avvia il gioco senza finestra. Gli argomenti con spazi vanno già tra virgolette.
function Start-VoxIstanza([string]$Nome, [string]$Argomenti) {
    $log = Join-Path $Logs "rete-$Nome.log"
    Remove-Item $log -ErrorAction SilentlyContinue
    $riga = "$base-nullrhi -nosound -nosplash -unattended -NoP4 -multihome=127.0.0.1 `"-abslog=$log`" $Argomenti"
    $p = Start-Process -FilePath $exe -ArgumentList $riga -PassThru -WindowStyle Hidden
    $i = [pscustomobject]@{ Nome = $Nome; Processo = $p; Log = $log }
    $istanze.Add($i)
    return $i
}

# Aspetta nel registro di un'istanza una riga che somiglia al modello; $null se non arriva o se l'istanza si chiude.
function Wait-VoxRiga($Istanza, [string]$Modello, [int]$Secondi = $Attesa) {
    $fine = (Get-Date).AddSeconds($Secondi)
    while ((Get-Date) -lt $fine) {
        if (Test-Path $Istanza.Log) {
            $trovata = Select-String -Path $Istanza.Log -Pattern $Modello -Encoding UTF8 | Select-Object -First 1
            if ($trovata) { return $trovata.Line }
        }
        if ($Istanza.Processo.HasExited) { return $null }
        Start-Sleep -Milliseconds 500
    }
    return $null
}

function Stop-VoxIstanze {
    foreach ($i in $istanze) {
        if (-not $i.Processo.HasExited) { Stop-Process -Id $i.Processo.Id -Force -ErrorAction SilentlyContinue }
        $null = $i.Processo.WaitForExit(15000)
    }
    $istanze.Clear()
}

# Toglie l'inizio del registro di Unreal ([data][frame]LogVoxShow: Display:) e lascia il messaggio.
function Format-VoxRiga([string]$Riga) {
    if (-not $Riga) { return '(nessuna riga)' }
    return ($Riga -replace '^.*?LogVoxShow:\s*(Display:|Warning:)?\s*', '').Trim()
}

$falliti = New-Object System.Collections.Generic.List[string]
function Test-Passo([string]$Cosa, $Riga, [string]$Registro) {
    if ($Riga) {
        $righe.Add("OK       $Cosa")
        $righe.Add("         $(Format-VoxRiga $Riga)")
    } else {
        $righe.Add("FALLITO  $Cosa (registro: $Registro)")
        $falliti.Add($Cosa)
    }
    return [bool]$Riga
}

$inizio = Get-Date
try {
    # 1-3. Host, un ospite che entra, un ospite che resta fuori.
    $host1 = Start-VoxIstanza 'host' '-nosteam -VoxLan -VoxMaxGiocatori=2 "-ExecCmds=Vox.Ospita"'
    $aperta = Wait-VoxRiga $host1 'rete: serata aperta'
    if (Test-Passo "l'host apre la serata (2 posti)" $aperta $host1.Log) {
        $ospite1 = Start-VoxIstanza 'ospite1' '-nosteam -VoxLan "-ExecCmds=Vox.Entra 127.0.0.1"'
        $dentro = Wait-VoxRiga $ospite1 'rete: entrato nella serata'
        $null = Test-Passo 'il primo ospite entra' $dentro $ospite1.Log
        $contato = Wait-VoxRiga $host1 'rete: entrato un giocatore, 2 su 2' 30
        $null = Test-Passo "l'host lo conta: 2 su 2" $contato $host1.Log

        $ospite2 = Start-VoxIstanza 'ospite2' '-nosteam -VoxLan "-ExecCmds=Vox.Entra 127.0.0.1"'
        $fuori = Wait-VoxRiga $ospite2 'rete: errore .*La serata è piena'
        $null = Test-Passo 'il secondo ospite resta fuori e legge che la serata è piena' $fuori $ospite2.Log
        $rifiutato = Wait-VoxRiga $host1 'rete: rifiutato un giocatore' 30
        $null = Test-Passo "l'host lo rifiuta" $rifiutato $host1.Log
        $entrato2 = Select-String -Path $ospite2.Log -Pattern 'rete: entrato nella serata' -Encoding UTF8 -ErrorAction SilentlyContinue
        if ($entrato2) {
            $righe.Add('FALLITO  il secondo ospite non doveva entrare')
            $falliti.Add('il secondo ospite è entrato')
        }
    }
    Stop-VoxIstanze

    # 4. Senza Steam: «Doppia da solo».
    $comeSenza = if ($steamAperto) { '-nosteam' } else { '' }
    $solo = Start-VoxIstanza 'senza-steam' $comeSenza
    $detto = Wait-VoxRiga $solo "rete: Steam non c'è"
    $quale = if ($steamAperto) { 'senza Steam (finto con -nosteam: Steam è aperto)' } else { 'senza Steam (Steam è chiuso)' }
    $null = Test-Passo "$quale il gioco parte in «Doppia da solo» e lo dice" $detto $solo.Log
    Stop-VoxIstanze

    # 5. Con Steam: la lobby privata e il relay.
    if ($ConSteam) {
        if (-not $steamAperto) {
            $righe.Add('FALLITO  -ConSteam: Steam non è aperto')
            $falliti.Add('Steam non è aperto')
        } else {
            $steam = Start-VoxIstanza 'steam' '"-ExecCmds=Vox.Ospita"'
            $pronto = Wait-VoxRiga $steam 'rete: Steam pronto' 60
            $null = Test-Passo 'Steam risponde (App ID di prova 480)' $pronto $steam.Log
            $lobby = Wait-VoxRiga $steam 'rete: serata aperta, l''host ascolta con SteamSocketsNetDriver'
            $null = Test-Passo "l'host apre una lobby privata di Steam e ascolta sul relay di Valve" $lobby $steam.Log
            Stop-VoxIstanze
        }
    }
} finally {
    Stop-VoxIstanze
}
$secondi = [int]((Get-Date) - $inizio).TotalSeconds

$righe.Add('')
$righe.Add("Registri: $Logs\rete-*.log")
Set-Content -Path $rapporto -Encoding UTF8 -Value $righe

$passi = @($righe | Where-Object { $_ -match '^(OK|FALLITO) ' }).Count
if ($falliti.Count -gt 0) {
    Write-Output "rete: FALLITI $($falliti.Count) su $passi, il primo: $($falliti[0]) (rapporto in $rapporto)"
    exit 1
}
Write-Output "rete: OK, $passi su $passi in $secondi s (rapporto in $rapporto)"
exit 0
