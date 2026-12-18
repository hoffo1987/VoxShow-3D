# 029 Le visite e la lampada ON AIR

Di: Astra · Stato: in corso · Tappa: M1
Brief: «La stanza di doppiaggio», «Voce e audio» · Decisioni 9, 26 e 27

## Cosa

Entra nello studio occupato passando dalla porta. La targhetta conserva il nome di chi doppia.
Se registra, la lampada rossa sopra la porta si accende. Dentro, sul telo, puoi seguire la sua
battuta anche se sei entrato a metà. Il 057 mette «DAL VIVO» e «ON AIR» sopra il telo.
Sotto leggi nome, personaggio e «Chi registra non ti sente». Puoi guardare anche senza una stanza tua
o battute assegnate. Per doppiare torni al tuo microfono.

Il riferimento è VoxShow 2D sul Desktop, in `src/renderer/`.

- In `app.js` la registrazione vista da chi guarda usa l'orologio comune, il pre-roll della
  battuta e il primo tra stop manuale e fine della finestra. Come in `live.js`, il ritardo
  iniziale è 0,4 s. Quando la chat ha misurato questa voce su questo PC negli ultimi 30 s
  usiamo quel ritardo, se compreso fra 40 e 1.000 ms. Lo teniamo fisso per la take.
- Come nella sala del 2D, chi guarda vede lo stato e chi è al leggio. Solo chi registra ha i
  comandi. In 3D si entra ed esce a piedi e la chat spaziale gestisce l'ascolto dal vivo.
  Il cartello riprende `.onair.live` e `.lamp.red` di `styles.css` con il token `Recording`.
  Il titolo usa `Action`, il nome `Text`, l'indicazione per il visitatore `TextSecondary`.
- La registrazione protegge il microfono dal momento in cui cerca il silenzio. Il conto del
  video parte dal primo blocco di suono della scena. Dopo lo stop il visitatore vede la coda
  che corrisponde alla voce ancora in arrivo. La lampada della porta segue il microfono.

## Criteri (verificabili)

- [x] `VoxShow.Doppiaggio.Visite` controlla assegnazione, tempi, inizio vicino allo zero,
  ingresso a metà, ritardo misurato, stop, uscita e cambio di giro.
- [x] `Tools/rete.ps1 -SoloStanza` porta l'host in visita dall'ospite. Lo studio 02 rimane
  dell'ospite. Le spie mostrano prima la maschera 2 e poi 0. Il cartello dice ON AIR.
  Il mix del visitatore è muto, l'orologio segue la battuta entro 80 ms e si arresta dopo la coda.
- [x] Con `-SoloStanza -ConVideo` il video avanza di almeno 250 ms nella stessa take e il
  lettore dà almeno tre misure entro 150 ms dalla posizione prevista. Senza scheda video
  il registro indica «video non provato».
- [ ] Con due PC e microfoni, controllare il labiale di una frase, uscire in corridoio e
  rientrare. Provare la voce con porta aperta, chiusa e a chiave e durante una take.

## Contratti usati

- `AVoxPlayerState` conserva ON AIR e replica `FVoxVisitCue`. L'host verifica stanza,
  presenza al microfono, battuta, fase, giro e durata. L'annuncio contiene solo dati della
  scena e tempi, senza percorsi di file né campioni audio.
- `UVoxDubbing` usa il telo di `AVoxDubStation`, il video locale del pack e `UVoxHostClock`.
  Il lettore del visitatore si spegne all'uscita dallo studio o alla fine della battuta.
- `UVoxVoiceSubsystem` fornisce la misura del ritardo. Le regole di udibilità restano
  quelle di `FVoxAcoustics` e dei test `VoxShow.Voce.Regole`. `AVoxHouse` comanda le otto spie.

## Domande

- Per l'utente: resta aperta la scelta della decisione 8 su come mandare via i visitatori
  al collaudo. Nessun limite aggiuntivo agli ingressi.

## Consegna

Ramo `astra/029-visite`. Codice in `VoxDubbingVisit.cpp`, `VoxDubbing`, `VoxPlayerState`,
`VoxVoiceSubsystem`, `VoxHouse.h`, `VoxDubbingProbe.cpp`, `VisitTests.cpp` e `Tools/rete.ps1`.
La prova con due processi usa il microfono sintetico del 025 e il ritardo di riferimento.
La misura sulle voci umane richiede il collaudo con cuffie e microfoni.
Se la preparazione del video di un visitatore fallisce, il cartello lo segnala.
Lo spettatore riprova dopo dieci secondi anche senza uscire dallo studio.

Il 18 dicembre, nella prova di rete completa con video, l'host in visita
ha osservato 79 campioni dell'orologio entro 80 ms e 79 del video entro 150 ms.
Verificati il passaggio della spia da 2 a 0, l'avanzamento delle immagini,
la coda a fine registrazione e l'arresto. L'ospite ha inviato due take su due.
