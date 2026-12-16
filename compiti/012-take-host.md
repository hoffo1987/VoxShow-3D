# 012 Le take all'host: a pezzi, con conferma e ripresa

Di: Claude · Stato: consegnato · Tappa: M1
Brief: «La serata», punti 7 e 8 (ogni take arriva all'host appena è inviata; la proiezione aspetta che ogni PC abbia
tutte le take); «Rete e tecnica» (le take viaggiano a pezzi, con conferma e ripresa, separate dallo stato: la logica
di `takePiece` della 0.8.39)

## Cosa
La take registrata (compito 010) va all'host sulla connessione del gioco, come in VoxShow 2D (`takeupload.js` e
`takePiece` in `server.js`, 0.9.6), con le stesse regole:
1. la take parte appena è pronta, a pezzi; ogni pezzo ha la sua conferma, e l'host risponde quanti byte ha di fila
   dall'inizio (`have`);
2. se la connessione cade, chi rientra chiede a che punto si è (un pezzo vuoto) e riprende da lì; l'host tiene
   l'invio per 15 minuti, al massimo 4 aperti per giocatore;
3. un pezzo ripetuto non fa danni; a take completa la risposta è sempre la stessa (fatto, impronta, misura);
4. un rifiuto dell'host (battuta non tua, doppiaggio finito, WAV non valido) ferma subito; il resto si riprova da solo
   fino a 4 minuti;
5. l'host controlla che sia un WAV, la salva su disco col nome della sua impronta e lo scrive nello stato della
   serata: chi l'ha mandata, quale battuta, impronta e misura. Una take nuova della stessa battuta prende il posto
   della vecchia.

Diverso dal 2D: niente HTTP e niente WebSocket, c'è una via sola (la connessione del gioco, che sia Steam o la rete
locale), già affidabile. I pezzi viaggiano su un attore a parte, così un invio grosso non ferma i messaggi della
serata; la misura dei pezzi resta fissa, perché i problemi del 2D (Windows che pianta le connessioni TCP grosse su
Hamachi) qui non ci sono. Le regole sopra e i loro casi limite restano.

Fuori: il rullo, mandare le take dall'host agli altri PC (con il cinema), il video agli ospiti (compito 014). La
logica dei pezzi va bene anche nell'altra direzione: si scrive una volta.

## Criteri (verificabili)
- [x] La logica dei pezzi, senza rete, regge i casi del 2D (`test/net-check.mjs`): pezzi persi, conferme in ritardo,
      pezzi ripetuti, ripresa dopo una caduta, rifiuto immediato, invio di un altro, 4 minuti, 15 minuti, 4 aperti.
- [x] In rete su questo PC (host e ospite, rete locale): l'ospite manda una take vera, l'host la salva identica
      (stessa impronta) e lo stato lo dice a tutti e due.
- [x] La stessa prova con la connessione che cade a metà: l'ospite rientra e la take riprende, senza ricominciare.
- [x] Mentre la take viaggia, la serata non si ferma: il ping e la voce restano normali (misurati).
- [x] Test automatici e una prova in `Tools/rete.ps1`.

## Contratti usati
- Take (compito 010), Rete (compito 002), Voce (compito 004). In `CONTRATTI.md` una voce nuova, «Take in rete».

## Domande
- Nessuna per ora.

## Consegna

Ramo `claude/012-take-host`, sopra `claude/010-take` (usa la take del 010). Provato sul PC dell'utente il 16 dicembre
2026, con Unreal a turno con Astra.

**Cosa c'è**
- Le regole vengono da VoxShow 2D 0.9.6 (`takeupload.js` per chi manda, `takePiece` di `server.js` per l'host), con
  gli stessi numeri: 30 MB al massimo, 4 invii aperti per giocatore, 15 minuti, 4 minuti, attesa tra un tentativo e
  l'altro da 0,4 s fino a 2 s, ripresa dai byte che l'host ha di fila.
  - `FVoxPieceSender` e `FVoxPieceInbox` (`Net/VoxPieces.h`) sono le due parti, senza rete, quindi si provano da sole.
  - In più c'è la finestra: al massimo 64 KB in viaggio senza conferma. Una conferma che non arriva fa fare la
    domanda «a che punto sei» (un pezzo vuoto) invece di aspettare la fine dei 4 minuti.
- `AVoxFileLink` (`Net/VoxFileLink.h`) è la via. Ogni giocatore ne ha una, che riceve solo il suo PC, e la crea
  `AVoxGameMode::PostLogin`. I pezzi viaggiano qui e non sul PlayerController, con due RPC affidabili:
  `ServerTakePiece` e `ClientTakeReply`.
- `UVoxTakeMail` (`Net/VoxTakeMail.h`, sottosistema della GameInstance) è la parte che si usa:
  - **chi manda:** `Send(battuta, WAV)` e `OnSent`. Una take nuova della stessa battuta prende il posto di quella in
    viaggio. Ogni take va solo all'host per cui è partita: se si esce, la take aspetta di rientrare;
  - **la linea:** i pezzi prendono al massimo metà della velocità della connessione, e mai più di metà di quello che
    la connessione può ancora mandare in quel giro. Se la connessione si satura, Unreal butta i pacchetti della voce
    che non riesce a mandare, e lo stesso fa con le RPC non affidabili;
  - **l'host:** `Policy` decide chi può mandare cosa (per ora tutto). La take arrivata si salva in
    `Saved/Serata/Take/<impronta>.wav`, entra in `AVoxPlayerState::GetTakes()`, replicato a tutti, e poi parte
    `OnArrived`. Chi rientra ritrova le sue take, mentre una serata nuova le dimentica (`NewEvening`, da
    `AVoxGameMode::StartPlay`). Il PC dell'host le manda a sé stesso senza passare dalla rete, a pezzi da 64 KB.
- `FVoxTake::EncodeWav`, così una take si manda senza passare dal disco.
- `Vox.ProvaTakeRete` e la parte 6 di `Tools/rete.ps1` (`-SoloTake` per lanciare solo quella).
- La voce «Take in rete» di `CONTRATTI.md`.

**Misure** (`Tools/rete.ps1`, host e ospite su questo PC, rete locale, linea di Unreal a 100 KB/s)

| Cosa | Risultato |
|---|---|
| Take di 3 s (281 KB) | arriva identica in 5,4 s (52 KB/s), circa 530 pezzi; lo stato la mostra a tutti e due |
| Linea dell'ospite | ping 5 ms da ferma e 5–6 ms durante; satura in 0 giri su più di 10.000 |
| Take di 8 s (750 KB), l'ospite esce quando l'host ne ha un terzo | rientra e la take riprende: 1 domanda, 1 KB rimandato su 250 KB già arrivati; arriva identica |
| Battuta che l'host rifiuta | si ferma in 0,01 s con il motivo («questa battuta non è tua») |
| Take rifatta della stessa battuta | prende il posto della vecchia: nello stato restano 2 take, con l'impronta nuova |

Nel primo giro della prova la take di chi era uscito arrivava «a sé stesso», perché da soli si è host di sé stessi.
L'errore l'ha trovato la prova, ed è corretto: ogni take ricorda il suo host.

**Provato**
- `Tools/test.ps1`: 28 su 28. Nuovi `VoxShow.Rete.Pezzi.Invio` (caduta della linea, risposte perse, linea ferma con
  risposte in ritardo, rifiuto, WAV non valido, errore dell'host, 4 minuti, host che perde l'invio) e
  `VoxShow.Rete.Pezzi.Host` (fuori ordine, pezzi ripetuti, la domanda, stessa risposta a take finita, id e misure
  non validi, un altro invio, 4 aperti, 15 minuti, serata nuova).
- `Tools/rete.ps1`: 30 su 30. I passi di prima più i 12 della take.
- `Tools/build.ps1 -Gioco`: editor e gioco compilano.

**Cosa resta fuori**
- **Le take vanno a circa 50 KB/s, metà della linea di Unreal (100 KB/s).** Una take di 3 s arriva in circa 5 s, una
  da 10 s in circa 17. Per la serata basta, perché la proiezione aspetta comunque tutti. Il video agli ospiti
  (compito 014) ha bisogno di più: lì propongo di alzare la velocità della linea (`ConfiguredInternetSpeed`,
  `MaxClientRate`) e di misurarla su Steam tra due PC.
- Non l'ho provata su Steam tra due PC veri, solo in rete locale su questo PC. Va fatta con la prossima prova con un
  amico, guardando le righe `take-rete:` nel registro di tutti e due.
- `Policy` lascia passare tutto. «Questa battuta non è tua» e «il doppiaggio è terminato» arrivano con il computer
  dell'host e la stanza, che sanno il cast e a che punto è la serata.
- I file in `Saved/Serata/Take/` restano su disco: si puliscono con lo stato della serata (ripresa dell'host, M2).
- Le take dall'host agli altri PC arrivano con il rullo e il cinema. La logica dei pezzi va bene anche in quella
  direzione.
