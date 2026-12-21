# Prova la serata in rete su questo PC, senza bisogno di amici, e dice in una riga com'è andata.
#   1. Un host apre una serata (in rete locale, senza Steam) con posto per due giocatori, sé compreso.
#   2. Un ospite entra: l'host deve contarlo, 2 su 2.
#   3. Un secondo ospite bussa: deve restare fuori e leggere che la serata è piena.
#   4. Il gioco parte senza Steam in «Doppia da solo» e lo dice. Se Steam è chiuso è la prova vera; se è aperto si
#      finge che non ci sia (-nosteam).
#   5. La voce in rete (004 e 024). L'ospite è nel foyer. L'host entra nello studio 01 e chiude la porta,
#      poi la riapre, poi mette l'ospite ON AIR (Vox.ProvaVoceRete). L'host deve smettere di mandare la sua voce
#      all'ospite e ricominciare, tutti e due devono smettere di sentirsi a porta chiusa, chi è ON AIR non sente
#      nessuno. Senza microfono: si prova chi sente chi; il suono lo prova Tools\voce.ps1.
#   6. Le take in rete (compito 012): un host e un ospite (Vox.ProvaTakeRete). L'ospite manda una take che deve
#      arrivare identica; ne manda un'altra, la via cade a un terzo e finisce una take a via caduta; esce, da solo
#      nessuna delle due manda un byte, rientra e riprendono nella loro serata; manda una battuta che l'host rifiuta,
#      un WAV vuoto e uno troncato (rifiutati); rifà la prima take. Poi l'host chiude e riapre la serata allo stesso
#      indirizzo: non eredita le take, e una take della serata di prima non gli arriva. La linea dell'ospite non deve
#      mai saturarsi (il motore butterebbe la voce).
#   7. La serata (compito 015): un host e un ospite (Vox.ProvaSerata) con un pack finto in Saved\Temp\serata-pack.
#      L'host sceglie la scena, ognuno prende un personaggio, l'host dà il via; una battuta dell'host mandata
#      dall'ospite è rifiutata; ognuno manda le sue take e finisce; tutti e due vedono lo stesso rullo con 4 take.
#      Poi l'host apre da solo una seconda serata: il suo «ho finito» di prima non deve chiuderne il primo giro.
#   8. La scena a chi non ce l'ha (compito 016, Vox.ProvaScenaRete): l'host scrive un pack vero (video Theora fatto con
#      ffmpeg, una battuta lunga da 10 MB) e lo sceglie; ognuno ha le sue cartelle. Un ospite che non ce l'ha la riceve
#      dall'host, esce a un terzo, rientra e riprende da dove era; rientra di nuovo e la trova già lì; con un pack quasi
#      uguale (un tempo cambiato) prende quasi tutto dal suo PC e converte il video da sé; se l'host passa a una scena
#      che l'ospite ha già mentre un'altra arriva, quella si ferma. Ogni file con la sua impronta, nella scena solo i
#      file dell'elenco (gli appunti dell'host restano a casa, una musica vecchia lasciata in arrivo non entra); la
#      linea non deve saturarsi.
#   9. Il rullo e il cinema (compito 021, Vox.ProvaCinema): un host e un ospite con il suono acceso ma muto (l'orologio
#      della scena è la scheda audio), ognuno la sua cartella delle take e dei pack. L'host ha un pack con un video
#      vero e una sua variante con le stesse battute e una musica, e sceglie la variante; l'ospite ha solo il primo:
#      tutti e due devono preparare la scena con la musica dell'host. Al rullo l'host lo monta subito: l'ospite prende
#      dall'host le due take che non ha e la proiezione parte solo quando le ha. Lo zero della scena deve essere lo
#      stesso sui due (stesso PC, stesso orologio), la scena non deve allontanarsi dall'orologio dell'host; l'ospite
#      esce e rientra al punto giusto; senza il collegamento dei file il rullo aspetta e arriva appena c'è; l'host
#      rivede da capo e ferma.
#  10. Il doppiaggio nella stanza (compito 025, Vox.ProvaStanza): un host e un ospite con il suono acceso ma muto e un
#      pack con un video vero. L'host dà il via e porta l'ospite al microfono della stanza 2: l'ospite la prende, e
#      l'host non la può prendere. L'ospite, col microfono finto, registra la prima battuta, riascolta l'originale e la
#      sua take, la rifà e la manda con Invio; registra la seconda, la scarta, la rifà e finisce. All'host deve
#      arrivare la take rifatta, e l'ospite deve risultare finito con due take.
#  11. Il computer della stanza (compito 026, Vox.ProvaComputer): un host e un ospite davanti ai computer delle stanze
#      1 e 2. Ogni scelta è un clic che passa dallo schermo: l'host sceglie la scena, l'ospite prende Uno, l'host apre
#      Due e lo dà a sé, sceglie 5 minuti e dà il via. Il computer dell'ospite deve passare al doppiaggio col timer.
#   Con -ConSteam, e Steam aperto, anche: l'host apre una lobby privata di Steam e ascolta sul relay di Valve.
#   Con -Pacchetto la stessa prova usa il gioco cucinato di Tools\pacchetto.ps1 invece dell'editor: è il controllo da
#   fare prima di dare lo zip agli amici.
# Tutte le istanze ascoltano solo su 127.0.0.1: niente finestre del firewall.
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\rete.ps1              compila se serve, poi la prova
#   ... -SenzaBuild                                                       senza compilare prima
#   ... -ConSteam                                                         anche la lobby di Steam
#   ... -Pacchetto                                                        con il gioco di Saved\Pacchetto
#   ... -SoloVoce                                                         solo la 5 (due istanze invece di tre)
#   ... -SoloTake                                                         solo la 6 (due istanze)
#   ... -SoloSerata                                                       solo la 7 (due istanze)
#   ... -SoloScena                                                        solo la 8 (due istanze)
#   ... -SoloCinema                                                       solo la 9 (due istanze)
#   ... -SoloStanza                                                       solo la 10 (due istanze)
#   ... -SoloComputer                                                     solo la 11 (due istanze)
#   ... -ConVideo                                                         nella 9 l'host ha la scheda video (una finestra
#                                                                         piccola): si misura anche il video a tempo
# Registri in Saved\Logs\rete-*.log, rapporto in Saved\rete-report.txt. Codice di uscita 0 se va tutto bene.

param([switch]$SenzaBuild, [switch]$ConSteam, [switch]$Pacchetto, [switch]$SoloVoce, [switch]$SoloTake, [switch]$SoloSerata, [switch]$SoloScena, [switch]$SoloCinema, [switch]$SoloStanza, [switch]$SoloComputer, [switch]$ConVideo, [int]$Attesa = 180)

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
$solo1 = @($SoloVoce, $SoloTake, $SoloSerata, $SoloScena, $SoloCinema, $SoloStanza, $SoloComputer | Where-Object { $_ }).Count
$dueSole = $solo1 -gt 0
$ramServe = if ($dueSole) { 3 } else { 4 }
if ($ram -lt $ramServe) {
    $quante = if ($dueSole) { 'due' } else { 'tre' }
    Write-Output "rete: FERMO, ci sono solo $ram GB di RAM liberi e ne servono circa $ramServe per $quante istanze del gioco. Chiudi qualcosa e rilancia."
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

# Avvia il gioco senza finestra. Gli argomenti con spazi vanno già tra virgolette. Con -ConSuono il suono resta acceso
# (il cinema ha l'orologio nella scheda audio): la prova lo rende muto da sé.
function Start-VoxIstanza([string]$Nome, [string]$Argomenti, [switch]$ConSuono, [switch]$ConVideo) {
    $log = Join-Path $Logs "rete-$Nome.log"
    Remove-Item $log -ErrorAction SilentlyContinue
    $suono = if ($ConSuono) { '' } else { '-nosound ' }
    # Senza scheda video il lettore non decodifica il video: con -ConVideo una finestra piccola.
    $video = if ($ConVideo) { '-windowed -ResX=640 -ResY=360 ' } else { '-nullrhi ' }
    $riga = "$base$video$suono-nosplash -unattended -NoP4 -multihome=127.0.0.1 `"-abslog=$log`" $Argomenti"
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
    if (-not $dueSole) {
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
    }

    # 5. La voce in rete. Prima della 4, che lascia il gioco in «Doppia da solo».
    if (-not $dueSole -or $SoloVoce) {
    $hostV = Start-VoxIstanza 'voce-host' '-nosteam -VoxLan -VoxMaxGiocatori=2 "-ExecCmds=Vox.Ospita, Vox.ProvaVoceRete"'
    $apertaV = Wait-VoxRiga $hostV 'rete: serata aperta'
    if (Test-Passo "voce: l'host apre la serata" $apertaV $hostV.Log) {
        $ospiteV = Start-VoxIstanza 'voce-ospite' '-nosteam -VoxLan "-ExecCmds=Vox.Entra 127.0.0.1"'
        $entra = Wait-VoxRiga $hostV 'voce-rete: (l''host entra in|FERMO)'
        $null = Test-Passo "voce: partenza nel foyer, poi l'host entra nello studio 01" $(if ($entra -match "l'host entra in stanza_1,") { $entra }) $hostV.Log
        $parla = Wait-VoxRiga $ospiteV 'voce: .+ parla nello spazio' 30
        $null = Test-Passo "voce: l'ospite mette la voce dell'host nello spazio" $parla $ospiteV.Log
        $fatto = Wait-VoxRiga $hostV 'voce-rete: (FATTO|FERMO)' 60
        $null = Test-Passo 'voce: la prova arriva in fondo' ($(if ($fatto -match 'FATTO') { $fatto })) $hostV.Log
        $passi = @(
            @($hostV, 'voce-rete: due giocatori nel foyer, 14 luoghi e 13 passaggi verificati', "ali, studi, ristoro e scala del cinema sulla mappa di rete"),
            @($ospiteV, 'casa: allestimento pronto, 14 luoghi, 8 studi, portone, ristoro e cinema \(ospite\)', "l'ospite ha caricato la casa completa nella partita"),
            @($hostV, 'casa: portone aperto', "l'host vede il portone aperto dall'ospite"),
            @($ospiteV, 'casa: portone aperto', "il portone si apre anche sul PC dell'ospite"),
            @($ospiteV, 'casa: portone chiuso', "il portone si richiude al rientro"),
            @($ospiteV, 'casa: spie ON AIR aggiornate, maschera 1$', "l'ospite vede la spia dello studio 01"),
            @($ospiteV, 'casa: spie ON AIR aggiornate, maschera 0$', "la spia si spegne a registrazione finita"),
            @($hostV, 'voce: in rete, .+ non arriva più a .+\(porta chiusa\)', "a porta chiusa l'host smette di mandare la sua voce all'ospite"),
            @($hostV, 'voce: in rete, .+ arriva di nuovo a ', "a porta riaperta la manda di nuovo"),
            @($hostV, 'voce: .+ -> porta chiusa', "a porta chiusa l'host non sente l'ospite"),
            @($ospiteV, 'voce: .+ -> porta chiusa', "a porta chiusa l'ospite non sente l'host"),
            @($ospiteV, 'voce: .+ -> da 2 passaggi, 1 con la porta aperta', "l'ospite sente l'host dalla porta dello studio attraverso l'ala sinistra"),
            @($hostV, 'voce: in rete, .+ non arriva più a .+\(chi ascolta è ON AIR\)', "chi è ON AIR non riceve la voce di nessuno"),
            @($ospiteV, 'voce: sei ON AIR', "l'ospite sa di essere ON AIR")
        )
        foreach ($passo in $passi) {
            $trovata = Wait-VoxRiga $passo[0] $passo[1] 5
            $null = Test-Passo "voce: $($passo[2])" $trovata $passo[0].Log
        }
        # Il client riceve il proprio PlayerState prima che il controller lo conosca: non deve farsi una voce da solo.
        $voci = @(Select-String -Path $ospiteV.Log -Pattern 'voce: .+ parla nello spazio' -Encoding UTF8 -ErrorAction SilentlyContinue)
        $sola = if ($voci.Count -eq 1) { "una voce sola: $(Format-VoxRiga $voci[0].Line)" }
        $null = Test-Passo "voce: l'ospite ha una voce sola, quella dell'host (ne ha $($voci.Count))" $sola $ospiteV.Log
    }
    Stop-VoxIstanze
    }

    # 6. Le take in rete.
    if (-not $dueSole -or $SoloTake) {
    $hostT = Start-VoxIstanza 'take-host' '-nosteam -VoxLan -VoxMaxGiocatori=2 "-ExecCmds=Vox.Ospita, Vox.ProvaTakeRete host"'
    $apertaT = Wait-VoxRiga $hostT 'rete: serata aperta'
    if (Test-Passo "take: l'host apre la serata" $apertaT $hostT.Log) {
        $ospiteT = Start-VoxIstanza 'take-ospite' '-nosteam -VoxLan "-ExecCmds=Vox.Entra 127.0.0.1, Vox.ProvaTakeRete esci"'
        $fineT = Wait-VoxRiga $ospiteT 'take-rete-prova: (FATTO|FALLITO)' $Attesa
        $null = Test-Passo "take: la prova dell'ospite arriva in fondo" ($(if ($fineT -match 'FATTO') { $fineT })) $ospiteT.Log
        $passiT = @(
            @($ospiteT, 'take-rete-prova: linea ferma: ', 'la linea prima delle take'),
            @($ospiteT, 'take-rete-prova: battuta prova-a arrivata identica', "la prima take arriva identica e lo stato la dice"),
            @($hostT, 'take-rete: arrivata la battuta prova-a ', "l'host la tiene"),
            @($hostT, 'take-rete-prova: la take dell''host è arrivata all''host stesso', "la take dell'host arriva all'host stesso"),
            @($ospiteT, 'take-rete-prova: esco dalla serata con .+ per la serata ', "la via cade a metà della seconda e una take finisce lì: è della serata"),
            @($ospiteT, 'take-rete-prova: da soli .+ restano ferme', 'da soli le take della serata non mandano un byte'),
            @($hostT, 'take-rete: .+ è rientrato, l''host ha ancora le sue take \(1\)', "quando rientra l'host gli ridà le sue take"),
            @($ospiteT, 'take-rete-prova: battuta prova-b arrivata identica', 'la seconda arriva identica dopo il rientro'),
            @($ospiteT, 'take-rete-prova: ripresa: ', 'ed è ripresa da dove era'),
            @($ospiteT, 'take-rete-prova: la take finita a via caduta è arrivata', 'la take finita a via caduta arriva alla sua serata'),
            @($hostT, 'take-rete: rifiutata la battuta rifiutata ', "l'host rifiuta una battuta non sua"),
            @($ospiteT, 'take-rete-prova: battuta rifiutata: ferma subito', "l'ospite si ferma subito"),
            @($ospiteT, 'take-rete-prova: WAV vuoto e troncato: rifiutati', "l'host rifiuta un WAV vuoto e uno troncato"),
            @($ospiteT, 'take-rete-prova: take rifatta: nello stato 3 take', 'una take rifatta prende il posto della vecchia'),
            @($hostT, 'take-rete-prova: da solo, serata .+ nello stato 0 take', "l'host da solo non ha le take della serata"),
            @($hostT, 'take-rete-prova: serata nuova .+ nello stato dell''host 0 take', "la serata nuova allo stesso indirizzo non eredita le take"),
            @($ospiteT, 'take-rete-prova: nella serata nuova .+ resta ferma .+ nello stato 0 take', 'una take della serata di prima non va alla nuova'),
            @($ospiteT, 'take-rete-prova: take in viaggio: sì in tutto, no verso la serata nuova', "e non blocca «ho finito» nella serata nuova"),
            @($ospiteT, 'take-rete-prova: battuta dentro-b arrivata identica', 'una take nuova arriva alla serata nuova'),
            @($hostT, 'take-rete-prova: FATTO host', "per l'host è tutto a posto")
        )
        foreach ($passo in $passiT) {
            $trovata = Wait-VoxRiga $passo[0] $passo[1] 5
            $null = Test-Passo "take: $($passo[2])" $trovata $passo[0].Log
        }
    }
    Stop-VoxIstanze
    }

    # 7. La serata: scena, cast, via, take, rullo.
    if (-not $dueSole -or $SoloSerata) {
    $cartellaPack = Join-Path $Saved 'Temp\serata-pack'
    Remove-Item $cartellaPack -Recurse -Force -ErrorAction SilentlyContinue
    $hostS = Start-VoxIstanza 'serata-host' "-nosteam -VoxLan -VoxMaxGiocatori=2 `"-VoxPacks=$cartellaPack`" `"-ExecCmds=Vox.Ospita, Vox.ProvaSerata host seconda`""
    $apertaS = Wait-VoxRiga $hostS 'rete: serata aperta'
    if (Test-Passo "serata: l'host apre la serata" $apertaS $hostS.Log) {
        $ospiteS = Start-VoxIstanza 'serata-ospite' "-nosteam -VoxLan `"-VoxPacks=$cartellaPack`" `"-ExecCmds=Vox.Entra 127.0.0.1, Vox.ProvaSerata esci`""
        $fineS = Wait-VoxRiga $ospiteS 'serata-prova: (FATTO|FALLITO)' $Attesa
        $null = Test-Passo "serata: la prova dell'ospite arriva in fondo" ($(if ($fineS -match 'FATTO') { $fineS })) $ospiteS.Log
        $fineH = Wait-VoxRiga $hostS 'serata-prova: (FATTO|FALLITO)' 30
        $null = Test-Passo "serata: e quella dell'host" ($(if ($fineH -match 'FATTO') { $fineH })) $hostS.Log
        $secondaS = Wait-VoxRiga $hostS 'serata-prova: (FATTO|FALLITO) seconda serata' 120
        $null = Test-Passo "serata: in una seconda serata il primo giro non si chiude da solo" ($(if ($secondaS -match 'FATTO') { $secondaS })) $hostS.Log
        $passiS = @(
            @($hostS, "serata: l'host ha scelto «Prova serata»", "l'host sceglie la scena"),
            @($ospiteS, "serata: qui: la scena è «Prova serata», su questo PC c'è", "l'ospite la trova sul suo PC"),
            @($hostS, 'serata: .+ prende Uno', "l'ospite prende Uno"),
            @($hostS, 'serata: .+ prende Due', "l'host prende Due"),
            @($hostS, "serata: si comincia «Prova serata»", "l'host dà il via"),
            @($ospiteS, 'serata: qui: doppiaggio, giro 1, le mie battute: 2 \(01_Uno, 03_Uno\)', "all'ospite le battute di Uno"),
            @($hostS, 'serata: qui: doppiaggio, giro 1, le mie battute: 2 \(02_Due, 04_Due\)', "all'host quelle di Due"),
            @($hostS, 'take-rete: rifiutata la battuta 02_Due .+: questa battuta non è tua', "una battuta dell'host mandata dall'ospite è rifiutata"),
            @($hostS, 'serata: .+ ha finito: 2 take su 2 battute', 'chi ha finito lo dice con le take già arrivate'),
            @($hostS, 'serata: il rullo è pronto: 4 take, 0 battute originali', "l'host ha il rullo con le 4 take")
        )
        foreach ($passo in $passiS) {
            $trovata = Wait-VoxRiga $passo[0] $passo[1] 5
            $null = Test-Passo "serata: $($passo[2])" $trovata $passo[0].Log
        }
        $rulloH = Wait-VoxRiga $hostS 'serata: qui: rullo pronto, 4 take' 5
        $rulloO = Wait-VoxRiga $ospiteS 'serata: qui: rullo pronto, 4 take' 5
        $impH = if ($rulloH -match 'impronta del rullo (\w+)') { $Matches[1] }
        $impO = if ($rulloO -match 'impronta del rullo (\w+)') { $Matches[1] }
        $stesso = if ($impH -and $impH -eq $impO) { "stesso rullo su tutti e due: $impH" }
        $null = Test-Passo 'serata: host e ospite vedono lo stesso rullo' $stesso $ospiteS.Log
    }
    Stop-VoxIstanze
    }

    # 8. La scena a chi non ce l'ha.
    if (-not $dueSole -or $SoloScena) {
    $provaScena = Join-Path $Saved 'Temp\scena-prova'
    Remove-Item $provaScena -Recurse -Force -ErrorAction SilentlyContinue
    $packHost = Join-Path $provaScena 'pack-host'
    $packOspite = Join-Path $provaScena 'pack-ospite'
    $sceneHost = Join-Path $provaScena 'scene-host'
    $sceneOspite = Join-Path $provaScena 'scene-ospite'
    $null = New-Item -ItemType Directory -Force -Path $packHost, $packOspite
    $hostC = Start-VoxIstanza 'scena-host' "-nosteam -VoxLan -VoxMaxGiocatori=2 `"-VoxPacks=$packHost`" `"-VoxSceneDir=$sceneHost`" `"-ExecCmds=Vox.Ospita, Vox.ProvaScenaRete host`""
    $pronta = Wait-VoxRiga $hostC 'scena-rete-prova: (scena pronta per gli ospiti|FALLITO)'
    $pronta = if ($pronta -match 'scena pronta per gli ospiti: .+ video sì, suono a parte sì, impronta del video di partenza sì, appunti fuori dall''elenco sì, il file vuoto sì') { $pronta }
    if (Test-Passo "scena: l'host prepara la scena per chi non ce l'ha (video convertito, suono a parte, solo i file del pack)" $pronta $hostC.Log) {
        $modi = @(
            @('cade', "chi non ce l'ha la riceve dall'host, esce a un terzo, rientra e riprende da dove era"),
            @('gia', 'chi rientra con la scena già arrivata non scarica niente'),
            @('simile', 'con un pack quasi uguale prende quasi tutto dal suo PC e converte il video da sé'),
            @('cambia', "se l'host passa a una scena che l'ospite ha già, quella che arrivava si ferma")
        )
        $ospiti = @{}
        foreach ($m in $modi) {
            $modo = $m[0]
            if ($modo -eq 'simile') {
                # Lo stesso pack con un tempo cambiato: un'altra scena, con quasi tutti i file uguali.
                Remove-Item $sceneOspite -Recurse -Force -ErrorAction SilentlyContinue
                $simile = Join-Path $packOspite 'prova-scena-simile'
                Copy-Item (Join-Path $packHost 'prova-scena') $simile -Recurse
                $txt = Join-Path $simile '01_Uno.txt'
                $testo = (Get-Content $txt -Raw -Encoding UTF8) -replace 'dub_timestamps=\[[\d.]+\]', 'dub_timestamps=[0.5]'
                [IO.File]::WriteAllText($txt, $testo)
            }
            if ($modo -eq 'cambia') {
                # L'host lo vede, sceglie una seconda scena e, quando l'ospite l'ha presa al 10%, torna alla prima.
                [IO.File]::WriteAllText((Join-Path $packHost 'cambia.txt'), 'cambia')
            }
            $ospiteC = Start-VoxIstanza "scena-ospite-$modo" "-nosteam -VoxLan `"-VoxPacks=$packOspite`" `"-VoxSceneDir=$sceneOspite`" `"-ExecCmds=Vox.Entra 127.0.0.1, Vox.ProvaScenaRete $modo esci`""
            $ospiti[$modo] = $ospiteC
            $fineC = Wait-VoxRiga $ospiteC 'scena-rete-prova: (FATTO|FALLITO)' $Attesa
            $null = Test-Passo "scena: $($m[1])" ($(if ($fineC -match 'FATTO') { $fineC })) $ospiteC.Log
            $null = $ospiteC.Processo.WaitForExit(30000)
        }
        $passiC = @(
            @($hostC, 'scena-rete: a .+ mancano \d+ file della scena, .+ \(\d+ riprendono\)', "al rientro l'host riprende i file a metà"),
            @($hostC, 'scena-rete: a .+ è arrivata tutta la scena: ', "l'host misura la linea verso l'ospite"),
            @($ospiti['cade'], 'scena-rete: tolti \d+ file rimasti da prima che non sono di ', "una musica vecchia lasciata in arrivo non entra nella scena"),
            @($ospiti['cambia'], 'scena-rete: «Prova scena 2» non serve più', "l'ospite ferma la scena che non serve più"),
            @($hostC, 'scena-rete-prova: un ospite ha la scena \(1 volte\); .+ linea satura in 0 giri', "la linea verso l'ospite non si satura mai")
        )
        foreach ($passo in $passiC) {
            $trovata = Wait-VoxRiga $passo[0] $passo[1] 5
            $null = Test-Passo "scena: $($passo[2])" $trovata $passo[0].Log
        }
    }
    Stop-VoxIstanze
    }

    # 9. Il rullo e il cinema.
    if (-not $dueSole -or $SoloCinema) {
    $provaCinema = Join-Path $Saved 'Temp\cinema-prova'
    Remove-Item $provaCinema -Recurse -Force -ErrorAction SilentlyContinue
    $packCinema = Join-Path $provaCinema 'pack'
    $packCinemaOspite = Join-Path $provaCinema 'pack-ospite'
    $takeHost = Join-Path $provaCinema 'take-host'
    $takeOspite = Join-Path $provaCinema 'take-ospite'
    # Le scene ricevute di ognuno: si comincia da capo, e quelle vere in Saved/Serata non si toccano.
    $sceneHostK = Join-Path $provaCinema 'scene-host'
    $sceneOspiteK = Join-Path $provaCinema 'scene-ospite'
    $muto = 'au.LinearGainScalarForFinalOutut 0'
    $hostK = Start-VoxIstanza 'cinema-host' "-nosteam -VoxLan -VoxMaxGiocatori=2 `"-VoxPacks=$packCinema`" `"-VoxTakeDir=$takeHost`" `"-VoxSceneDir=$sceneHostK`" `"-ExecCmds=$muto, Vox.Ospita, Vox.ProvaCinema host`"" -ConSuono -ConVideo:$ConVideo
    $prontoK = Wait-VoxRiga $hostK 'cinema-prova: (host: pack pronto|FALLITO)'
    $prontoK = if ($prontoK -match 'pack pronto') { $prontoK }
    if (Test-Passo "cinema: l'host scrive il pack con un video vero e la sua variante, e apre la serata" $prontoK $hostK.Log) {
        # All'ospite solo il primo pack: le stesse battute della variante, senza la sua musica.
        New-Item -ItemType Directory -Force $packCinemaOspite | Out-Null
        Copy-Item (Join-Path $packCinema 'prova-cinema') $packCinemaOspite -Recurse -Force
        $ospiteK = Start-VoxIstanza 'cinema-ospite' "-nosteam -VoxLan `"-VoxPacks=$packCinemaOspite`" `"-VoxTakeDir=$takeOspite`" `"-VoxSceneDir=$sceneOspiteK`" `"-ExecCmds=$muto, Vox.Entra 127.0.0.1, Vox.ProvaCinema esci`"" -ConSuono
        $fineKO = Wait-VoxRiga $ospiteK 'cinema-prova: (FATTO|FALLITO)' ($Attesa + 120)
        $null = Test-Passo "cinema: l'ospite prende le take, guarda, esce, rientra al punto giusto, rivede e si ferma con l'host" ($(if ($fineKO -match 'FATTO') { $fineKO })) $ospiteK.Log
        $fineKH = Wait-VoxRiga $hostK 'cinema-prova: (FATTO|FALLITO)' 30
        $null = Test-Passo "cinema: e l'host, con la scena a tempo" ($(if ($fineKH -match 'FATTO') { $fineKH })) $hostK.Log
        $passiK = @(
            @($hostK, 'cinema-prova: preso il rullo al banco e montato sul perno con E', "l'host prende e monta il rullo in cabina"),
            @($ospiteK, 'cinema-prova: rullo sul perno anche dopo il rientro', 'il rullo rimane sul proiettore al rientro'),
            @($ospiteK, 'scena-rete: del rullo \w+ ho 2 take, le altre 2 le chiedo all''host', "l'ospite ha già le sue take e chiede all'host le altre due"),
            @($hostK, 'scena-rete: a .+ sono arrivate tutte le take del rullo: 2 file su 2', "l'host gli manda le due take"),
            @($hostK, 'la proiezione di «Prova cinema B» parte tra 3\.5 s \(tutti sono pronti\)', 'la proiezione parte quando tutti hanno il rullo'),
            @($ospiteK, 'cinema: entro in corsa a ', "al rientro l'ospite entra in corsa"),
            @($ospiteK, 'cinema-prova: senza collegamento il rullo aspetta \(da chiedere all''host\)', "senza il collegamento dei file il rullo aspetta, non va in errore"),
            @($ospiteK, 'cinema-prova: il rullo è arrivato [\d.]+ s dopo il collegamento \(2 take', "e arriva appena c'è il collegamento"),
            @($hostK, 'l''host ha fermato la proiezione', "l'host ferma la proiezione")
        )
        if ($ConVideo) {
            # La prova senza scheda video controlla solo il tempo della scena e della rete.
            # Con il rendering attivo non basta che il lettore si sia aperto.
            $passiK += @(
                @($hostK, 'cinema: schermo largo 1120 cm in .+, VoxCinemaSchermo', "proiezione sul telo da 11,20 m della platea"),
                @($hostK, 'cinema: platea al buio, [1-9]\d* luci, [1-9]\d* superfici', "le luci della platea scendono durante la proiezione"),
                @($hostK, 'cinema: telo in proiezione, quadro', "il video viene mostrato sul telo"),
                @($hostK, 'cinema-prova: video: scarto medio', "il lettore ha decodificato il video e misurato lo scarto dal suono"),
                @($hostK, 'cinema: platea riaccesa, [1-9]\d* luci, [1-9]\d* superfici', "le luci risalgono a proiezione conclusa")
            )
        }
        foreach ($passo in $passiK) {
            $trovata = Wait-VoxRiga $passo[0] $passo[1] 5
            $null = Test-Passo "cinema: $($passo[2])" $trovata $passo[0].Log
        }
        # La stessa scena: la musica della variante dell'host, sull'host e sull'ospite (revisione di Astra, #25).
        $musicaH = Select-String -Path $hostK.Log -Pattern 'cinema-prova: la scena del cinema è «Prova cinema B», sottofondo: ([0-9a-f]{12})' -Encoding UTF8 | Select-Object -First 1
        $musicaO = Select-String -Path $ospiteK.Log -Pattern 'cinema-prova: la scena del cinema è rimessa insieme dall''host, sottofondo: ([0-9a-f]{12})' -Encoding UTF8 | Select-Object -First 1
        $musicaOk = if ($musicaH -and $musicaO -and $musicaH.Matches[0].Groups[1].Value -eq $musicaO.Matches[0].Groups[1].Value) { "sottofondo $($musicaH.Matches[0].Groups[1].Value) su tutti e due" }
        $null = Test-Passo "cinema: host e ospite preparano la variante scelta, con la stessa musica" $musicaOk $ospiteK.Log
        # Lo stesso PC, lo stesso orologio: lo zero di ogni giro deve essere lo stesso sull'host e sull'ospite.
        $cultura = [Globalization.CultureInfo]::InvariantCulture
        $zeri = @{}
        foreach ($i in @($hostK, $ospiteK)) {
            $z = @{}
            foreach ($r in @(Select-String -Path $i.Log -Pattern 'cinema-prova: zero del giro (\d+) a ([\d.]+)' -Encoding UTF8)) {
                $giro = $r.Matches[0].Groups[1].Value
                if (-not $z.ContainsKey($giro)) { $z[$giro] = [double]::Parse($r.Matches[0].Groups[2].Value, $cultura) }
            }
            $zeri[$i.Nome] = $z
        }
        $scarti = @()
        foreach ($giro in $zeri['cinema-host'].Keys) {
            if ($zeri['cinema-ospite'].ContainsKey($giro)) {
                $scarti += [math]::Round(($zeri['cinema-ospite'][$giro] - $zeri['cinema-host'][$giro]) * 1000.0, 1)
            }
        }
        $zeriOk = if ($scarti.Count -ge 2 -and @($scarti | Where-Object { [math]::Abs($_) -ge 40 }).Count -eq 0) { "giri confrontati: $($scarti.Count), scarti dello zero (ms): $($scarti -join ', ')" }
        $null = Test-Passo "cinema: la scena parte nello stesso istante sui due PC (meno di 40 ms)" $zeriOk $ospiteK.Log
        $orologi = @(Select-String -Path $ospiteK.Log -Pattern 'orologio: l''host è ([+-]?[\d.]+) ms' -Encoding UTF8 | ForEach-Object { [double]::Parse($_.Matches[0].Groups[1].Value, $cultura) })
        $orologioOk = if ($orologi.Count -gt 0 -and @($orologi | Where-Object { [math]::Abs($_) -ge 40 }).Count -eq 0) { "l'ospite stima l'orologio dell'host (ms): $($orologi -join ', ')" }
        $null = Test-Passo "cinema: l'ospite conosce l'orologio dell'host (meno di 40 ms)" $orologioOk $ospiteK.Log
    }
    Stop-VoxIstanze
    }

    # 10. Il doppiaggio nella stanza: la stanza, la take, il riascolto, il rifacimento, lo scarto, l'invio, «ho finito».
    if (-not $dueSole -or $SoloStanza) {
    $provaStanza = Join-Path $Saved 'Temp\stanza-prova'
    Remove-Item $provaStanza -Recurse -Force -ErrorAction SilentlyContinue
    $packStanza = Join-Path $provaStanza 'pack'
    $takeHostD = Join-Path $provaStanza 'take-host'
    $takeOspiteD = Join-Path $provaStanza 'take-ospite'
    $mutoD = 'au.LinearGainScalarForFinalOutut 0'
    $hostD = Start-VoxIstanza 'stanza-host' "-nosteam -VoxLan -VoxMaxGiocatori=2 `"-VoxPacks=$packStanza`" `"-VoxTakeDir=$takeHostD`" `"-ExecCmds=$mutoD, Vox.Ospita, Vox.ProvaStanza host`"" -ConSuono -ConVideo:$ConVideo
    $prontoD = Wait-VoxRiga $hostD 'stanza-prova: (host: pack pronto|FALLITO)'
    $prontoD = if ($prontoD -match 'pack pronto') { $prontoD }
    $apertaD = if ($prontoD) { Wait-VoxRiga $hostD 'rete: serata aperta' 60 }
    if (Test-Passo "stanza: l'host scrive il pack e apre la serata" $(if ($apertaD) { $prontoD }) $hostD.Log) {
        $ospiteD = Start-VoxIstanza 'stanza-ospite' "-nosteam -VoxLan `"-VoxPacks=$packStanza`" `"-VoxTakeDir=$takeOspiteD`" `"-ExecCmds=$mutoD, Vox.Entra 127.0.0.1, Vox.ProvaStanza esci`"" -ConSuono
        $fineD = Wait-VoxRiga $ospiteD 'stanza-prova: (FATTO|FALLITO)' ($Attesa * 2)
        $null = Test-Passo "stanza: la prova dell'ospite arriva in fondo" ($(if ($fineD -match 'FATTO') { $fineD })) $ospiteD.Log
        $fineHD = Wait-VoxRiga $hostD 'stanza-prova: (FATTO|FALLITO)' 30
        $null = Test-Passo "stanza: e quella dell'host" ($(if ($fineHD -match 'FATTO') { $fineHD })) $hostD.Log
        $passiD = @(
            @($hostD, 'stanza-prova: host: visita riuscita, spia 2 poi 0', 'il visitatore segue la clip muta al tempo della voce e le spie si accendono e si spengono'),
            @($hostD, 'serata: .+ prende la stanza stanza_2', "l'ospite prende la stanza in cui entra"),
            @($hostD, 'stanza-prova: host: la targhetta dice «.+»', 'la targhetta della porta dice di chi è'),
            @($ospiteD, 'copione: stanza_2, battuta 1/2, 01_Uno,', 'sul leggio la prima battuta di Uno'),
            @($ospiteD, 'copione: stanza_2, battuta 2/2, 03_Uno,', 'il leggio salta la battuta di Due'),
            @($hostD, 'serata: no a .+: la stanza stanza_2 è di ', "l'host non può prendere la stanza dell'ospite"),
            @($ospiteD, 'stanza: scena pronta in .+: 2 mie battute mute, 2 originali letti', "l'ospite prepara la scena senza le sue battute"),
            @($ospiteD, 'stanza: lo schermo della stanza stanza_2 è acceso', 'lo schermo della sua stanza si accende'),
            @($ospiteD, 'stanza: take di 01_Uno pronta', 'la take si registra al microfono'),
            @($ospiteD, "stanza: riascolto l'originale della battuta 01_Uno", "O fa sentire l'originale"),
            @($ospiteD, 'stanza: riascolto la mia take della battuta 01_Uno', 'P fa sentire la take'),
            @($ospiteD, 'stanza: scartata la take nuova di 03_Uno', 'Backspace scarta'),
            @($ospiteD, 'stanza: ho finito', 'Invio all''ultima battuta: «ho finito»'),
            @($hostD, 'serata: .+ ha finito: 2 take su 2 battute', "l'host lo vede finito con le take già arrivate")
        )
        foreach ($passo in $passiD) {
            $trovata = Wait-VoxRiga $passo[0] $passo[1] 5
            $null = Test-Passo "stanza: $($passo[2])" $trovata $passo[0].Log
        }
        $mandataD = Wait-VoxRiga $ospiteD 'stanza-prova: ospite: mandata la take rifatta di 01_Uno: impronta (\w+) \(la prima era (\w+)\)' 5
        $arrivataD = Wait-VoxRiga $hostD 'stanza-prova: host: ho la take di 01_Uno: impronta (\w+)' 5
        $rifattaD = if ($mandataD -match 'impronta (\w+) \(la prima era (\w+)\)') { $Matches[1] }
        $primaD = if ($mandataD -match 'la prima era (\w+)') { $Matches[1] }
        $tenutaD = if ($arrivataD -match 'impronta (\w+)') { $Matches[1] }
        $giustaD = if ($rifattaD -and $tenutaD -eq $rifattaD -and $primaD -ne $rifattaD) { "l'host ha la take rifatta: $tenutaD" }
        $null = Test-Passo "stanza: all'host arriva la take rifatta, non la prima" $giustaD $hostD.Log
    }
    Stop-VoxIstanze
    }

    # 11. Il computer della stanza: host e ospite ci cliccano sopra (il puntatore passa dallo schermo, compito 026).
    if (-not $dueSole -or $SoloComputer) {
    $provaPc = Join-Path $Saved 'Temp\computer-prova'
    Remove-Item $provaPc -Recurse -Force -ErrorAction SilentlyContinue
    $packPc = Join-Path $provaPc 'pack'
    # Con la scheda video (finestre piccole, luce leggera): lo schermo del computer si disegna solo così, e il clic passa
    # dal pulsante disegnato.
    $hostC = Start-VoxIstanza 'computer-host' "-nosteam -VoxLan -VoxStudioLight -VoxMaxGiocatori=2 `"-VoxPacks=$packPc`" `"-ExecCmds=Vox.Ospita, Vox.ProvaComputer host`"" -ConVideo
    $prontoC = Wait-VoxRiga $hostC 'computer-prova: (host: pack pronto|FALLITO)'
    $prontoC = if ($prontoC -match 'pack pronto') { $prontoC }
    $apertaC = if ($prontoC) { Wait-VoxRiga $hostC 'rete: serata aperta' 60 }
    if (Test-Passo "computer: l'host scrive il pack e apre la serata" $(if ($apertaC) { $prontoC }) $hostC.Log) {
        $ospiteC = Start-VoxIstanza 'computer-ospite' "-nosteam -VoxLan -VoxStudioLight `"-VoxPacks=$packPc`" `"-ExecCmds=Vox.Entra 127.0.0.1, Vox.ProvaComputer esci`"" -ConVideo
        $fineC = Wait-VoxRiga $ospiteC 'computer-prova: (FATTO|FALLITO)' ($Attesa * 3)
        $null = Test-Passo "computer: la prova dell'ospite arriva in fondo" ($(if ($fineC -match 'FATTO') { $fineC })) $ospiteC.Log
        $fineHC = Wait-VoxRiga $hostC 'computer-prova: (FATTO|FALLITO)' 30
        $null = Test-Passo "computer: e quella dell'host" ($(if ($fineHC -match 'FATTO') { $fineHC })) $hostC.Log
        $passiC = @(
            @($hostC, 'computer: [1-9]\d* computer nelle stanze di doppiaggio', "l'host ha i computer nelle stanze"),
            @($ospiteC, 'computer: [1-9]\d* computer nelle stanze di doppiaggio', "anche l'ospite"),
            @($hostC, 'computer: clic su «.+» \(scena:', "l'host sceglie la scena con un clic sullo schermo"),
            @($hostC, "serata: l'host ha scelto «Prova computer»", 'la serata ha la scena'),
            @($ospiteC, 'computer: il puntatore va su prendo:Uno', "il puntatore dell'ospite va sul pulsante"),
            @($hostC, 'serata: .+ prende Uno', "l'ospite prende Uno dal suo computer"),
            @($hostC, 'serata: .+ prende Due', "l'host prende Due dal cast"),
            @($hostC, 'serata: si comincia «Prova computer» .+, timer di 5 minuti', "il via dal computer con 5 minuti"),
            @($ospiteC, 'computer-prova: ospite: il doppiaggio parte, il computer conta Doppiaggio', "il computer dell'ospite passa al doppiaggio")
        )
        foreach ($passo in $passiC) {
            $trovata = Wait-VoxRiga $passo[0] $passo[1] 5
            $null = Test-Passo "computer: $($passo[2])" $trovata $passo[0].Log
        }
        $timerC = Wait-VoxRiga $ospiteC 'computer-prova: ospite: .+ \(timer di (\d+) s\)' 5
        $secondiC = if ($timerC -match 'timer di (\d+) s') { [int]$Matches[1] }
        $timerOk = if ($secondiC -ge 280 -and $secondiC -le 300) { "l'ospite vede $secondiC s" }
        $null = Test-Passo "computer: l'ospite vede il timer di 5 minuti" $timerOk $ospiteC.Log
    }
    Stop-VoxIstanze
    }

    # 4. Senza Steam: «Doppia da solo».
    if (-not $dueSole) {
    $comeSenza = if ($steamAperto) { '-nosteam' } else { '' }
    $solo = Start-VoxIstanza 'senza-steam' $comeSenza
    $detto = Wait-VoxRiga $solo "rete: Steam non c'è"
    $quale = if ($steamAperto) { 'senza Steam (finto con -nosteam: Steam è aperto)' } else { 'senza Steam (Steam è chiuso)' }
    $null = Test-Passo "$quale il gioco parte in «Doppia da solo» e lo dice" $detto $solo.Log
    Stop-VoxIstanze

    # 6. Con Steam: la lobby privata e il relay.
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
