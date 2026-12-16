# 015 La serata sull'host: scena, cast e fasi

Di: Claude · Stato: consegnato · Tappa: M1
Brief: «La serata», punti 1, 3, 4, 5, 6 e 7; «La stanza di doppiaggio», il computer dell'host come regia

## Cosa
Le regole della serata, che tiene l'host e che vedono tutti. Vengono dalla sala del VoxShow 2D (`server.js` 0.9.6:
`selectPack`, `claim`, `startDubbing`, `done`, `maybeAllDone`, `toLobby`), con una differenza che viene dal brief: si
doppia tutti insieme, ognuno nella sua stanza, e non a turni.
1. **In attesa** l'host sceglie la scena tra i pack del suo PC. Ogni PC dice se ha la stessa scena: confronta le
   battute, i loro tempi e i personaggi, non il nome della cartella.
2. **Il cast** funziona come nel 2D. Ognuno prende un personaggio libero o lo lascia; l'host lo può dare a chiunque o
   toglierlo. Una scena nuova azzera il cast.
3. **Si comincia** quando l'host dà il via, anche con un timer in minuti. Ogni battuta va a chi ha il primo dei suoi
   personaggi, se è nella serata. Se nessuno ha preso un personaggio, o qualcuno non ha la scena, il via non parte e
   l'host legge il perché.
4. **Il doppiaggio:**
   - ognuno doppia solo le sue battute, e una take arriva all'host solo se la battuta è sua (la `Policy` del 012);
   - chi entra durante il doppiaggio guarda, e doppia dalla scena dopo;
   - chi esce e rientra ritrova le sue battute e le sue take.
5. **Il montaggio** comincia quando tutti quelli con battute hanno finito, quando scade il timer o quando lo decide
   l'host:
   - chi ha finito l'ha detto quando le sue take erano già tutte all'host;
   - dopo la fine si aspettano le take ancora in viaggio, al massimo 90 s;
   - chi è uscito si aspetta 60 s;
   - le battute senza take restano originali.
6. **Il rullo è pronto** quando il montaggio ha tutte le take che arriveranno. Lo stato dice, per ogni battuta,
   l'impronta della take o «originale». La proiezione e il cinema sono un altro compito.
7. L'host può sempre tornare in attesa: si tiene la scena e si rifà il cast.

Fuori:
- l'interfaccia del computer: qui ci sono le regole, i comandi della console e lo stato che l'interfaccia userà;
- la stanza (clip sullo schermo, copione, registrare e rifare), il rullo, il proiettore e il cinema;
- il video e il pack a chi non li ha (016);
- la scaletta e le espulsioni.

## Criteri (verificabili)
- [x] Le regole senza rete reggono i casi del 2D e quelli nuovi, con un test automatico:
  - cast: chi prende, chi lascia, un personaggio già preso, l'host che assegna;
  - via: senza cast, con qualcuno senza scena, con un timer;
  - doppiaggio: battute assegnate, chi entra a metà, chi esce e rientra;
  - fine: tutti hanno finito, timer scaduto, attesa massima, take in ritardo;
  - `Policy` e ritorno in attesa.
- [x] In rete su questo PC, con un host e un ospite:
  - l'host sceglie una scena che c'è su tutti e due i PC; l'ospite prende un personaggio e l'host l'altro;
  - al via ognuno manda le take delle sue battute, e una battuta non sua è rifiutata;
  - tutti e due vedono il rullo pronto, con le stesse impronte.
- [x] Ogni passo della serata scrive una riga `serata:` nel registro. `Tools/rete.ps1` ha una parte nuova.

## Contratti usati
- Rete (002), Pack (008), Take in rete (012). In `CONTRATTI.md` una voce nuova, «Serata».

## Domande
- Nessuna per ora. Le scelte prese da sole, cioè 90 s per le take in viaggio e 60 s per chi è uscito, sono nella
  consegna.

## Consegna

Ramo `claude/015-serata`, sopra `claude/012-take-host` (usa le take in rete e la loro `Policy`). Provato sul PC
dell'utente il 16 dicembre 2026, con Unreal a turno con Astra.

**Cosa c'è**
- `FVoxEvening` (`Game/VoxEvening.h`): le regole, senza rete. Le richieste rispondono vuoto o il perché, in italiano.
  Vengono dalla sala del 2D: `selectPack` → `SelectScene`, `claim` → `Claim`, `startDubbing` → `Start`, `done` →
  `Done`, `maybeAllDone` → `Update` ed `EndDubbing`, `toLobby` → `BackToWaiting`. Le differenze: si doppia tutti
  insieme e non a turni; ogni battuta va a chi ha il primo dei suoi personaggi; la fase in più **Montaggio** aspetta
  le take in viaggio.
- `FVoxEveningScene::FromPack`: la scena e la sua impronta (battute, tempi al millesimo, personaggi). Lo stesso pack su
  due PC, con cartella e titolo diversi, ha la stessa impronta.
- `FVoxEveningView` nello stato della serata (`AVoxGameState::GetEvening()`), replicato a tutti: fase, scena,
  giocatori, cast, battute, rullo, timer, giro.
- `AVoxGameMode` tiene le regole: chi entra ed esce, le richieste (`AVoxPlayerController::ServerEvening`, con le
  risposte di errore in `ClientEveningNotice`), il timer quattro volte al secondo, le take che arrivano (`OnArrived`)
  e la `Policy` delle take (`FVoxEvening::TakeRefusal`). Un giro nuovo dimentica le take ma resta la stessa serata
  (`UVoxTakeMail::ForgetTakes`).
- `UVoxEveningClient` su ogni PC: dice all'host se la scena c'è; manda «ho finito» solo quando le take di questo PC
  sono tutte all'host, e da solo quando si passa al montaggio; scrive le righe `serata: qui:` (la scena c'è o no, le
  mie battute, il rullo con la sua impronta). Ha i comandi `Vox.Serata`, `Vox.Scena`, `Vox.Prendo`, `Vox.Lascio`,
  `Vox.Assegna`, `Vox.Via`, `Vox.Finito`, `Vox.Chiudi`, `Vox.InAttesa`. L'interfaccia del computer userà le stesse
  funzioni.
- `-VoxPacks=<cartella>`: una cartella di pack in più (fonte «prova»), per le prove.
- `Vox.ProvaSerata` e la parte 7 di `Tools/rete.ps1` (`-SoloSerata`).
- La voce «Serata» di `CONTRATTI.md`.

**Le scelte prese da sole**
- Dopo la fine del doppiaggio si aspettano le take ancora in viaggio al massimo **90 s**: una take di 10 s arriva in
  circa 17 s (compito 012), quindi c'è margine anche per una linea lenta.
- Chi esce con delle battute si aspetta **60 s**. Se non torna, le sue battute restano originali.
- Chi ha finito può tornare a doppiare («non ho finito») finché il doppiaggio è aperto.
- Il timer va da 1 a 120 minuti.

**Provato**
- `Tools/test.ps1`: i nuovi `VoxShow.Serata.Scena`, `.Cast`, `.Giro` e `.Fine`:
  - scena: un altro PC con cartella e titolo diversi; un millesimo o un personaggio diverso fanno un'altra scena; un
    pack senza battute non è una scena;
  - cast: chi prende, chi lascia, un personaggio già preso, l'host che assegna; chi è uscito non tiene il posto; una
    scena nuova azzera il cast;
  - giro: il via senza cast, senza la scena su tutti i PC o con un timer sbagliato; le battute a chi ha il primo dei
    loro personaggi; le take solo proprie e solo mentre si doppia; chi entra guarda; chi esce e rientra ritrova le sue
    battute; il rullo con take e originali; il ritorno in attesa;
  - fine: il timer, le take dopo il timer, chi non dice mai di aver finito, chi esce e non torna, l'host che chiude,
    «non ho finito».
- `Tools/rete.ps1 -SoloSerata`, 14 su 14: l'host sceglie la scena e l'ospite la trova; ognuno prende un personaggio;
  al via ognuno ha le sue battute; una battuta dell'host mandata dall'ospite è rifiutata («questa battuta non è
  tua»); ognuno manda le sue take e dice di aver finito; tutti e due vedono lo stesso rullo con 4 take.
- In tutto: `Tools/test.ps1` 33 su 33; `Tools/rete.ps1` 53 su 53 (le take del 012 e la serata insieme);
  `Tools/build.ps1 -Gioco`: editor e gioco compilano.

Al primo giro la prova in rete ha trovato due errori, ora corretti:
- «ho finito» dell'host si perdeva, perché il passaggio al giro nuovo cancellava la richiesta fatta un attimo prima;
- l'ospite diceva «la scena non c'è» mentre leggeva ancora i suoi pack, e non lo ridiceva dopo.

**Cosa resta fuori**
- L'interfaccia: il computer della stanza, il cast sul suo schermo, il timer visibile. Per ora ci sono i comandi della
  console e lo stato.
- La stanza: la clip sullo schermo, il copione, registrare e rifare. Poi il rullo, il proiettore e il cinema.
- Il pack e il video a chi non li ha (compito 016). Per ora chi non ha la scena lo dice, e il via non parte.
- Una take di un giro di prima ancora in viaggio può arrivare nel giro dopo, se la battuta è di nuovo di chi la
  manda: la serata è la stessa. Succede solo se l'host torna in attesa e dà un via nuovo mentre le take viaggiano
  ancora. Va chiusa con la stanza, quando chi doppia potrà annullare le take in viaggio (oggi `UVoxTakeMail` non lo
  fa).
- Non è provata su Steam tra due PC.

## Revisione di Astra (PR #18) e risposta

Corretti tutti e tre i punti, il 16 dicembre 2026.
- **«Vox.Finito no» annullato dal client.** «Ho finito» ora è un'intenzione a sé (`FVoxDoneIntent` in
  `Game/VoxEvening.h`), che `UVoxEveningClient` tiene al posto di `WantDoneRound`.
  - «Vox.Finito no» passa da `RequestNotDone`: l'intenzione si cancella anche se le take sono ancora in coda.
  - La conferma dell'host (questo PC risulta finito) la consuma: dopo, una riapertura non la fa ripartire.
  - Finché l'host non conferma, si rimanda ogni 2 s come prima.
- **Il primo giro di una serata nuova che si chiude da solo.** L'intenzione vale per una serata
  (`UVoxTakeMail::GetSendEvening`) e un giro. Con una serata o un giro diversi si butta via e non torna, anche se non
  era stata confermata.
- **La coda di un'altra serata che blocca «ho finito».**
  - `UVoxTakeMail::IsSendingTo(serata)` conta solo le take in viaggio verso quella serata.
  - «Ho finito» guarda quella della serata di adesso: una take rimasta a metà nella serata di prima non lo blocca più.
  - `IsSending()` resta per chi vuole sapere se c'è qualcosa in viaggio in tutto.
- **Provato.**
  - `VoxShow.Serata.HoFinito`, nuovo test, con la stessa sequenza di chiamate del client:
    - parte solo a take arrivate e si rimanda ogni 2 s;
    - «no» dopo la conferma: non riparte nemmeno dopo 20 s;
    - «no» mentre aspetta le take: arrivate le take, non parte;
    - due serate di fila con lo stesso giro 1: nella seconda niente;
    - un giro nuovo lo butta via.
  - `Tools/rete.ps1 -SoloSerata`:
    - dopo la serata con l'ospite, l'host ne apre da solo una seconda, prende un personaggio e dà il via;
    - dopo 6 s la seconda serata deve essere ancora in doppiaggio.
  - `Tools/rete.ps1 -SoloTake`: nella serata nuova, allo stesso indirizzo, la take rimasta ferma della serata di prima
    conta per `IsSending()` ma non per `IsSendingTo(serata nuova)`. Una volta arrivata, la take della serata nuova non
    risulta più in viaggio.
