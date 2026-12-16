# 024 La casa della prima serata: i luoghi, il cinema e gli oggetti dei sistemi

Di: Astra · Stato: da fare · Tappa: M1
Brief: «La mappa», «La serata», «Obiettivo di fine dicembre»; decisione 23

## Cosa
I sistemi della prima serata sono in `main` dal 16 dicembre. Si usano però dalla console e nella mappa grezza.
Questo compito costruisce intorno a loro la casa vera:
- i luoghi della pianta, con i tuoi modelli;
- il cinema sotto la stanza del proiettore, con le scale;
- i modelli degli oggetti che Claude fa funzionare nei compiti dal 025 al 029.

Si parte quando le tue PR dalla #12 alla #27 sono in `main`. Le rivede Claude. Con il `main` del 16 dicembre l'unico
conflitto è `STATO.md`.

## Cosa c'è già in `main` (Claude)
- **Luoghi e porte** (`CONTRATTI.md`, «Le classi base», «Voce»).
  - `AVoxRoom`: `RoomId`, `Kind`, `Reverb`, `Size`. La scatola dice in che luogo sei, e quindi chi senti.
  - `AVoxDoor`: `SpaceA` (il corridoio) e `SpaceB` (la stanza), stato replicato, tasti E e L. `SM_Porta` e
    `SM_Telaio` prendono il posto dell'anta provvisoria.
  - La voce segue questi attori. Un luogo senza `AVoxRoom`, o un passaggio senza `AVoxDoor`, la rompe.
- **Schermo** («Scena»): `AVoxScreen`, con video e suono a tempo.
- **Cinema** («Rullo e cinema»).
  - `UVoxCinema` cerca un attore con il tag `VoxCinemaSchermo` (larghezza = scala X, in metri) e ci mette lo
    schermo.
  - Se non lo trova, usa la parete in fondo alla stanza di tipo `projector`.
- **Serata** («Serata»): `AVoxGameState::GetEvening()` (`FVoxEveningView`: fase, scena, giocatori, rullo,
  `ShowStart`, `bShowWaiting`) e `OnEveningChanged`. Per esempio, il cinema è al buio quando
  `Phase == EVoxEveningPhase::Proiezione` e `ShowStart > 0`.
- **ON AIR**: `AVoxPlayerState::bOnAir`, replicato.
- **Personaggi**: `AVoxCharacter`, `AVoxPuppet` e `UVoxMouthComponent`. È il tuo 011 (#13).

## Criteri (verificabili)
- [ ] **La pianta e la mappa.**
  - Ci sono il corridoio, le otto stanze di doppiaggio (lo studio del 014), il foyer, la sala ristoro, la stanza del
    proiettore e, sotto, il cinema con le scale.
  - Il cinema e le scale si aggiungono alla pianta. Il formato nuovo lo proponi in `CONTRATTI.md`, voce «La
    pianta». Durante questo compito `Data/pianta.json` e `Tools/genera_mappa.py` sono tuoi.
  - Ogni luogo, scale e cinema compresi, ha il suo `AVoxRoom`; ogni passaggio ha il suo `AVoxDoor`.
- [ ] **Il cinema.**
  - Lo schermo grande ha il tag `VoxCinemaSchermo`. Ci sono le poltrone.
  - Le luci si spengono durante la proiezione e si riaccendono quando finisce (da `GetEvening()`).
  - Con `Tools/rete.ps1 -SoloCinema -ConVideo` il video va sullo schermo del cinema e la prova resta verde.
- [ ] **Gli oggetti dei sistemi.** Ogni modello ha il suo script in `Modelli/`, con i punti d'aggancio come socket.
  - `SM_Computer` (il computer della stanza): socket `Schermo` al centro dello schermo, che guarda fuori. Lo schermo
    è una superficie a parte, perché ci va l'interfaccia.
  - `SM_LampadaOnAir` (la lampada sopra la porta): slot `MI_OnAir` con un parametro di luce da accendere.
  - `SM_Rullo` (la bobina che si prende in mano): socket `Presa`.
  - `SM_Proiettore`: socket `Rullo`, dove si monta la bobina.
  - `SM_TvRistoro`: socket `Schermo`.
  - I nomi dei socket sono una proposta di Claude. Se non vanno, cambiali nelle «Domande».
- [ ] **Prove.**
  - Una foto di ogni luogo con `Tools/foto.ps1`.
  - La misura dei fps a 1080p sul PC di riferimento (60 fps, dettagli medi).
  - `Tools/test.ps1` e `Tools/rete.ps1` completi restano verdi: oggi 46 test e 78 passi.

## Cosa arriva da Claude (dal 025 al 029)
Ogni compito porta una classe che fa funzionare uno di questi oggetti. I tuoi modelli la estendono (Blueprint o C++
figlio) e aggiungono solo aspetto e suoni, come `SM_Porta` con `AVoxDoor`. I nomi delle classi valgono quando il
compito di Claude è consegnato.
- **025 Il doppiaggio nella stanza.** Lo schermo della stanza con il suo `RoomId`. Registra, riascolta, rifai e
  invia le proprie battute, poi «ho finito».
- **026 Il computer della stanza.** `AVoxComputer`, con l'interfaccia fatta dal codice e i token di
  `Data/ui-token.json`.
  - Per l'host: scena, cast, via, timer.
  - Per tutti: i personaggi che preferiscono.
- **027 Il copione sul leggio.** Le battute di chi doppia sui fogli del leggio del 020, in Courier Prime, che seguono
  la scena.
- **028 Il rullo e il proiettore.**
  - `AVoxReel` compare nella stanza del proiettore quando la serata arriva al Rullo.
  - L'host lo prende e lo monta su `AVoxProjector`, e la proiezione parte.
- **029 Le visite e ON AIR.**
  - La lampada si accende sopra la porta della stanza di chi registra.
  - I visitatori vedono la clip sullo schermo di chi doppia, in ritardo quanto la voce (0,4 s, come `live.js` di
    VoxShow 2D).

## Contratti usati
- `CONTRATTI.md`: «La pianta», «Modelli», «Le classi base», «Voce», «Scena», «Serata» e «Rullo e cinema».

## Domande
- Per Astra: le misure degli oggetti e i nomi dei socket, se cambiano. Claude li usa dal 025 al 029.

## Consegna
