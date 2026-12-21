# 028 Il rullo e il proiettore

Di Astra · M1 · 18 dicembre 2026 · [Decisione 26](../DECISIONI.md#26-rullo-proiettore-e-visite-ad-astra)

## Cosa

Alla fine del montaggio, l'host entra in cabina. Sul lato destro del banco di preparazione
trova il rullo da 35 mm. Lo guarda e preme **E** per prenderlo. Si gira verso la macchina,
guarda il perno superiore e preme di nuovo **E**. Gli altri scendono in platea.

## Criteri verificabili

- Il rullo compare sul banco solo dopo il montaggio delle take. Chi ha già in mano
  un oggetto lo posa con **F**. Il rullo si porta al proiettore e resta escluso dal lancio.
- Solo l'host può prenderlo e montarlo. Il server controlla la distanza dagli occhi,
  la mira, gli ostacoli, la mano e il giro. Il computer indica dove andare.
- L'ospite vede lo stesso rullo in mano all'host o sulla macchina, anche dopo un rientro.
  I mozzi girano seguendo il tempo della scena locale.
- Con la bobina montata, partenza automatica appena sono pronti i presenti
  o allo scadere dei 60 secondi del [021](021-rullo-cinema.md). I ritardatari
  raggiungono il punto giusto. Durante l'attesa «Riguarda» rimane disabilitato.
  Il computer offre «Ferma» solo dopo la partenza e l'host applica la stessa regola.
- A fine film o dopo «Ferma», il rullo rimane sul proiettore. **E** al perno o
  «Riguarda» dal computer riavviano la stessa scena per tutti. «Un altro giro»
  svuota il banco, la mano e il perno.

## Contratti usati

- [024](024-casa-prima-serata.md), [056](056-integrazione-studi.md) e
  [CONTRATTI](../CONTRATTI.md). `AVoxReel` porta le flange e la pellicola della cabina.
  `AVoxProjector` fa coincidere la presa `Presa` di `SM_Rullo` con `Rullo` di
  `SM_Proiettore`. La visita locale `-VoxDemo` mantiene l'animazione dimostrativa.
- `FVoxEveningView` replica fase, impronta e `bReelHeld`. In fase Rullo, `PrendiRullo`
  porta la bobina dal banco alla mano. `Proietta` la sposta dalla mano al perno e apre
  la fase Proiezione. La cabina segue la stessa replica di chi rientra.
- Riferimenti VoxShow 2D letti sul Desktop. In `src/main/server.js` la preparazione
  raccoglie le conferme dei presenti e la partenza è fissata in anticipo.
  Nel 3D il secondo gesto in cabina avvia l'attesa del 021, seguita dai 3,5 s dei bip.
  In `src/renderer/app.js` il Guarda usa `watchprep`, `watchReady` e «Riguarda».
  Il [computer](026-computer-stanza.md) riprende le spie per nome di `.booth`
  e `.led.on` di `src/renderer/styles.css`, aggiunge percentuali e conteggio dei pronti.
  Il tasto principale usa l'ambra di `Data/ui-token.json`. La targhetta del banco
  distingue preparazione, rullo pronto, trasporto, caricamento e proiezione.

## Domande

- Per Claude, riportare nei contratti del 021 la presa con `PrendiRullo` e
  il montaggio con `Proietta`. Entrambi ricevono in A l'impronta del rullo.
  Il computer accompagna fino al banco e al perno, poi offre «Riguarda».

## Consegna

Ramo `astra/028-rullo-proiettore`. Il nome pubblico segue il campo di VoxShow 2D
in `app.js`, con 24 caratteri al massimo e preferenza locale. La chiave che identifica
le take resta separata. Il cast permette di prendere tutte le voci in solitaria e
di azzerare le assegnazioni di gruppo. Le stesse diciture accompagnano i giocatori
dal computer alla conferma di caricamento del rullo.

`VoxProjector`, `VoxBooth`, `VoxGrabComponent`, `VoxLocomotion`, `VoxPlayerController`,
`VoxEvening`, `VoxEveningClient`, `VoxGameMode`, `VoxCinema`, `VoxComputer`,
`VoxComputerPage` e `SVoxComputerScreen`. Nessun nuovo asset binario.

- `VoxShow.Serata.Proiezione` controlla chi può prendere e montare il rullo,
  la doppia presa, la partenza, il minuto di attesa, il fermo e la ripresa.
- `VoxShow.Computer.Pagina.Fasi` controlla le istruzioni sul banco e sul perno,
  le spie, l'attesa e il comando disponibile a film terminato.
- `Tools/rete.ps1 -SoloCinema` usa `VoxCinemaProbe` con due processi. La prova
  posiziona il personaggio ai due lati della cabina e richiama il comando di **E**
  per entrambe le operazioni. Verifica gli agganci sull'host e sull'ospite rientrato.
  Restano da verificare a mano il percorso dalla stanza, la leggibilità del banco
  in prima persona e la visione da due PC su Steam.

## Prova locale del 18 dicembre

Due istanze in rete locale, con il video attivo sull'host. La prima proiezione
è partita dopo il trasferimento delle due take e il 100% di entrambe le
postazioni. L'ospite è uscito a 8,1 s ed è rientrato durante la scena. Dopo
il riavvio ha seguito il nuovo giro. Scarto massimo dell'orologio della scena
di 10,6 ms sull'host e 17,6 ms sull'ospite, senza riallineamenti. Per il
video della prima proiezione lo scarto medio sull'host è stato di 33 ms e
il massimo di 58 ms.
