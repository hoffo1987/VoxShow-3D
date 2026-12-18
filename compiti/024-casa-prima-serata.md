# 024 La casa della prima serata: i luoghi, il cinema e gli oggetti dei sistemi

Di: Astra · Stato: mappa integrata, agganci nel 056 · Tappa: M1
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
- [x] **La pianta e la mappa.**
  - Ci sono il corridoio, le otto stanze di doppiaggio (lo studio del 014), il foyer, la sala ristoro, la stanza del
    proiettore e, sotto, il cinema con le scale.
  - Il cinema e le scale si aggiungono alla pianta. Il formato nuovo lo proponi in `CONTRATTI.md`, voce «La
    pianta». Durante questo compito `Data/pianta.json` e `Tools/genera_mappa.py` sono tuoi.
  - Ogni luogo, scale e cinema compresi, ha il suo `AVoxRoom`; ogni passaggio ha il suo `AVoxDoor`.
- [x] **Il cinema.**
  - Lo schermo grande ha il tag `VoxCinemaSchermo`. Ci sono le poltrone.
  - Le luci si spengono durante la proiezione e si riaccendono quando finisce (da `GetEvening()`).
  - Con `Tools/rete.ps1 -SoloCinema -ConVideo` il video va sullo schermo del cinema e la prova resta verde.
- [x] **Gli oggetti dei sistemi.** Vedi i nomi definitivi in fondo. Ogni modello ha il suo script in `Modelli/`, con i punti d'aggancio come socket.
  - `SM_Computer` (il computer della stanza): socket `Schermo` al centro dello schermo, che guarda fuori. Lo schermo
    è una superficie a parte, perché ci va l'interfaccia.
  - `SM_LampadaOnAir` (la lampada sopra la porta): slot `MI_OnAir` con un parametro di luce da accendere.
  - `SM_Rullo` (la bobina che si prende in mano): socket `Presa`.
  - `SM_Proiettore`: socket `Rullo`, dove si monta la bobina.
  - `SM_TvRistoro`: socket `Schermo`.
  - I nomi dei socket sono una proposta di Claude. Se non vanno, cambiali nelle «Domande».
- [x] **Prove.**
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
- Per Claude: recepire la decisione 25 nel brief e la pianta v2 in «La pianta» di `CONTRATTI.md`.
  La descrizione del formato è qui sotto. Il cambio di mappa è stato chiesto dall'utente il 17 dicembre.

## Consegna

### Mappa della partita · 17 dicembre 2026

Il ramo `astra/024-casa-prima-serata` porta gli ambienti del 039 in `L_Casa`, la mappa che si apre
all'avvio, quando si ospita e quando si entra. La versione di gioco passa a 0.0.3. Per il pacchetto
Windows serve la stessa versione su tutte le macchine.

**Pianta v2 proposta per il contratto**

- Le distanze in `Data/pianta.json` sono in centimetri. `corridor.wings` contiene gli assi paralleli
  `corridoio_sx` e `corridoio_dx` a Y −460 e +460. `rooms[].wing` sceglie l'asse. La quota `at` è
  riferita all'ala. A sinistra ci sono gli studi 01–04 e il ristoro, a destra gli studi 05–08 e la cabina.
- `foyer` definisce bussola, portone, salotto e bivio. Le due ali si raggiungono passando dal foyer.
  `spawn` dà una partenza unica a X −935 e Y 0. L'host distribuisce fino a otto persone su una griglia
  di nove posti a passo 90, con le file verso il bivio. Nessuna capsula aziona il portone all'arrivo.
- `cinema.anchor` indica la cabina. `offset` e `size` definiscono il volume di platea e scala sotto
  quota zero. `stairs` indica la posizione relativa, l'orientamento e le dimensioni del passaggio
  senza anta fra i due piani. La scala fa parte della platea fino alla cabina. A quota zero cambia
  il luogo acustico di chi la percorre. Ci sono 14 volumi, 9 porte con anta e 4 passaggi aperti.

**Allestimento e serata**

Il generatore aggiunge a `L_Casa` un solo `AVoxHouse`. Host e ospiti montano gli stessi modelli
e le stesse collisioni. L'host replica il comando dei battenti e lo stato delle otto spie ON AIR.
Il ricevitore al ristoro indica se almeno uno studio è in onda. I piccoli oggetti da lancio della visita
restano fermi in partita. Le prove degli strumenti e i tasti della visita rimangono in `-VoxDemo`.

La platea ha 280 posti e una tela da 1120 × 630 cm, centrata a (1300, 460, −448). L'attore con il tag
`VoxCinemaSchermo` riceve il video e l'audio della serata. Le luci seguono la proiezione e la quota
della visuale locale. La luce di rimbalzo della partita ha intensità fissa di 340 lumen durante il film.
La visita conserva il proprio lettore e il campionamento del colore. Gli agganci aggiuntivi degli
oggetti per i compiti dal 025 al 029 restano separati da questa integrazione della mappa.

Le copie con gli arredi del 039 già generati si aggiornano con `Tools\build.ps1 -Gioco -SenzaModelli`.
Per la prima preparazione usare la compilazione completa descritta nel README. `Tools\genera_mappa.ps1`
gestisce il blocco Git LFS di `L_Casa`. Il livello e gli asset generati rimangono locali.

### Verifiche

- `Tools\prova_pianta.py` 79/79, `Tools\prova_bivio.py` 22/22, `Tools\prova_modelli.py` 5/5.
  La verifica del livello in Unreal riporta zero errori e zero avvisi. Compilati editor e gioco Development.
- `Tools\test.ps1 -SenzaBuild` 53/53, comprese le prove di ascolto tra le ali e sulla scala.
- `Tools\voce.ps1 -SenzaBuild` 9/9. Oltre la distanza udibile anche il guadagno interpolato del
  canale arriva a zero. Il test controlla il canale dopo un secondo. Per la sola misura tra le ali
  lascia un secondo aggiuntivo al riverbero del foyer e misura 75,3 dB sotto la voce nella stessa
  stanza. La soglia resta 50 dB.
- `Tools\rete.ps1 -SenzaBuild -SoloVoce` 19/19. Due istanze in LAN sullo stesso PC, compreso
  il comando del portone da parte dell'ospite e la spia dell'host nello studio 01.
- `Tools\rete.ps1 -SenzaBuild -SoloCinema -ConVideo` 18/18. Telo da 11,20 m, 63 luci e sei materiali
  nella dissolvenza, rientro e replica. Lo scarto fra gli avvii è di 0,1 e 3,4 ms nei due giri.
  Sul telo dell'host lo scarto video medio dal suono è di 24 ms alla prima proiezione e
  12 ms alla replica. La replica da 12 secondi non ha richiesto salti.
- `Tools\foto.ps1 -Casa -Profilo Medium -SenzaBuild` 15/15. Le immagini in `Saved/Foto/Partita`
  provengono da una partita singola senza comandi della visita. Medie per singola vista su questo PC,
  a 1920 × 1080 e dettagli medi, dopo l'assestamento degli shader.

| Vista | fps medi |
|---|---:|
| Foyer e portone | 155,8 e 160,1 |
| Ala sinistra e ala destra | 137,1 e 146,6 |
| Studi 01–04 | 136,3 · 149,9 · 150,1 · 161,6 |
| Studi 05–08 | 157,3 · 149,8 · 149,5 · 154,6 |
| Ristoro, cabina e cinema | 140,0 · 133,9 · 130,3 |

### Pacchetto Windows

Preparato con `Tools\pacchetto.ps1 -SenzaModelli` sulla copia del 039, dopo la rigenerazione di
`L_Casa`. Il cook Development ha completato con zero errori e zero avvisi. Verificati nel suo elenco
la sola mappa `L_Casa`, 325 materiali e texture, 14 asset per i personaggi e 154 per gli ambienti.
Il pacchetto contiene i dati per l'avvio diretto del gioco senza dipendere da `L_Bivio`.
Controllati i percorsi e l'integrità dei 49 file di `VoxShow-3D-0.0.3.zip` (1 079 507 960 byte).
Dimensioni e CRC corrispondono ai file della cartella usata per la prova multiplayer.
SHA-256 `330d311fd00282554a363f2532f53cea9a3f4523a236f103fe26f69e3e22d22e`.

La prima prova in rete ha mostrato uno scarto medio di 86 ms fra il video e l'audio dell'host
nei due secondi della replica. Se il lettore correggeva il video prima del mezzo secondo di misura,
per la replica conservava l'anticipo iniziale. Ora usa metà dello scarto osservato se la misura è
parziale e lo scarto intero se è completa. La prova automatica `VoxShow.Scena.Partenza` controlla
entrambe le direzioni e la misura completa. Con `-ConVideo` la seconda proiezione dura 12 secondi
e deve rispettare gli stessi limiti della prima, compreso lo scarto medio di 40 ms.

Nel pacchetto con la prova estesa la replica è rientrata a 17 ms. Alla prima proiezione
il video partiva in anticipo di 113 ms e il 95° percentile dello scarto era di 116 ms,
oltre il limite di 100 ms. In platea il decoder si apre già nel conto alla rovescia di 3,5 s.
Il telo di gioco parte quindi con 120 ms di anticipo, poi il lettore si regola sulle proprie
misure. Restano invariati i limiti di prova e i 220 ms iniziali degli altri schermi.

Con questa taratura, lo scarto video medio sul telo dell'host è sceso a 28 ms alla prima
proiezione e a 31 ms alla replica. Il 95° percentile è rispettivamente di 47 e 50 ms.
Nessun salto e meno di 3 ms di differenza fra l'avvio dell'host e quello dell'ospite.
La prima esecuzione completa di questa build ha superato 89 controlli su 90. Nel trasferimento
della scena, un campione su 272 ha trovato il collegamento dell'host saturo. L'ospite ha
ricevuto tutti e 12 i file identici all'originale anche dopo la disconnessione.

Ripetuto `Tools\rete.ps1 -Pacchetto -ConVideo` sullo stesso pacchetto senza modifiche.
**90/90 in 229 s**. Durante il trasferimento nessuna saturazione su 269 campioni dell'host.
Una battuta del film è stata ritrasmessa con successo in 0,8 s dopo un errore di scrittura
nella cartella di prova. Il rullo ha ricevuto le quattro take. Il video di «Prova serata»
è fittizio e genera gli avvisi attesi di ffmpeg. «Prova cinema B» usa invece un video reale.

- Lo scarto medio fra immagini e suono sull'host è stato di 13 e 12 ms nei due giri,
  con il 95° percentile di 29 e 26 ms e nessun salto.
- Avvii distanti 2,6 e 4,1 ms fra host e ospite. Al rientro la scena è ripresa a 13,12 s.
  La prova misura il video sull'host e l'orologio e il suono su entrambe le istanze.

Restano da provare gli inviti Steam da PC diversi con la 0.0.3 e il carico con otto giocatori.

## Agganci degli arredi · 18 dicembre 2026

Risposta per i compiti dal 025 al 029. `UVoxFixture` espone i socket sui componenti
montati da `FVoxRoomDresser` senza reimportare i modelli. Un eventuale socket nativo
della mesh ha precedenza. Le posizioni sono locali, in cm Unreal. X del socket
esce dal vetro o segue il perno, Z punta in alto.

| Modello in casa | Socket | Centro | Imbardata |
|---|---|---|---|
| `SM_Computer` | `Schermo` | (0, 3.225, 31) | 90° |
| `SM_RadioVisione` nel ristoro | `Schermo` | (0, 21, 170) | 90° |
| `SM_TV` della libreria | `Schermo` | (0, 7.675, 47) | 90° |
| `SM_Rullo` | `Presa` | (0, 0, 23) | 90° |
| `SM_Proiettore` | `Rullo` | (43, −2, 188) | 180° |

Lo schermo del computer resta largo 60 cm e alto 33,75 cm. La bobina ha diametro
46 cm. Il monitor e il perno superiore della cabina usano già gli agganci.
La spia è `SM_OnAir`, slot `MI_InOnda` con `Tint` e `Glow`. In partita il comando
replicato passa da `AVoxHouse` a `SetLiveStudios`. Il 028 e il 029 riguardano ancora
le azioni dell'host e la riproduzione per i visitatori.
