# 025 Il doppiaggio nella stanza: registra, riascolta, rifai, invia

Di: Claude · Stato: consegnato · Tappa: M1
Brief: «La serata», punti 2 e 5; «La stanza di doppiaggio»; «Obiettivo di fine dicembre», punto 3

## Cosa
Oggi una take si fa solo dalla console (`Vox.Take`, `Vox.Finito`): lo schermo compare davanti a chi gioca, fuori
dalla serata. Con questo compito il doppiaggio entra nella casa in rete. Ognuno doppia le sue battute nella sua stanza,
sullo schermo della stanza e al microfono.

Si porta il doppiaggio di VoxShow 2D 0.9.6 (`src/renderer/app.js`: `Dub`, `recStart`, `recStop`, `playPreview`,
`playMyTake`, `goNext`, `goPrev`, `dropTake`), con le sue regole. Sotto ci sono la take del 010
(`FVoxTakeRecording`), l'invio del 012 (`UVoxTakeMail`) e la serata del 015 (`UVoxEveningClient`).

1. **La stanza è tua** (q19).
   - Durante la serata, chi non ha una stanza prende la prima stanza di doppiaggio libera in cui entra.
   - L'host la segna nella serata (`FVoxEveningPlayer::Room`), e la targhetta sulla porta prende il nome del giocatore.
   - Una stanza è di un giocatore solo. Se chi ce l'ha esce dalla partita, la può prendere un altro.
   - `Vox.Stanza <id>` la cambia e `Vox.Stanza lascio` la lascia. Il computer del 026 avrà i suoi tasti.
2. **Lo schermo e il microfono.**
   - Ogni stanza di doppiaggio ha una postazione (`AVoxDubStation`, con il suo `RoomId`): lo schermo sulla parete di
     fondo, l'asta del microfono davanti, un cartello accanto allo schermo.
   - Su ogni PC lo schermo della propria stanza mostra la propria battuta.
   - Finché i modelli di Astra non sono nella casa in rete (il suo 024) sono forme semplici, messe dal gioco su ogni
     PC nelle stanze che non hanno una postazione.
   - Dopo, il modello di Astra estende `AVoxDubStation` (come `SM_Porta` con `AVoxDoor`) e sta nella mappa con il
     `RoomId` della stanza. La capsula la dà `GetCapsule()`, come `FVoxBoom::VoiceTarget()` nella sala prove.
3. **Il cartello** è testo fatto dal codice. Mostra:
   - la battuta e il personaggio;
   - la frase da dire, finché il copione non è sul leggio (027);
   - lo stato della take e il tempo che resta;
   - i tasti.
4. **I tasti**, solo nella propria stanza e durante il doppiaggio. Sono quelli del registratore del 2D, ma Spazio
   e T restano il salto e il push-to-talk.
   - R: registra. Di nuovo R: stop. Con una take già fatta, R la rifà: la nuova prende il posto della vecchia. Si
     registra solo al microfono, entro 1,5 m dalla capsula, come nella prova di Astra.
   - O: la scena con la voce originale della battuta, da un secondo prima fino alla fine della battuta.
   - P: la scena con la propria take al posto dell'originale.
   - Invio: invia la take e passa alla battuta dopo. All'ultima battuta: «ho finito».
   - Frecce sinistra e destra: la battuta prima e quella dopo.
   - Backspace: scarta la take non ancora inviata.
5. **Lo stato della take**, come nel 2D: nessuna take, registra, elaboro, da inviare, invio con la percentuale,
   inviata, invio fallito. Gli avvisi della rifinitura («Troppo forte…», «Troppo basso…») vanno sul cartello.
6. **Ho finito.** Con Invio sull'ultima battuta parte «ho finito» (`UVoxEveningClient::RequestDone`): arriva all'host
   quando le take sono tutte lì. Tornare indietro o registrare di nuovo lo ritira (`RequestNotDone`). Le battute
   senza take restano con la voce originale.
7. **Il tempo finisce** (il montaggio): una registrazione in corso si ferma, e le take fatte e non mandate partono da
   sole, come in VoxShow 2D.

Fuori:
- il computer della stanza (026) e il copione sul leggio (027);
- la lampada ON AIR e le visite (029): i visitatori, per ora, non vedono la scena di chi doppia;
- scartare una take già inviata: si rifà;
- i filtri voce (M2).

## Criteri (verificabili)
- [x] Test automatici senza mondo (`VoxShow.Doppiaggio.Registratore`):
  - le battute in ordine, avanti e indietro;
  - la take rifatta prende il posto della vecchia;
  - gli stati dell'invio;
  - «ho finito» solo all'ultima battuta, ritirato tornando indietro;
  - scarta.
- [x] Test automatici della serata (`VoxShow.Serata.Stanze`): una stanza a un giocatore solo, e chi è uscito la
  lascia a un altro.
- [x] Prova in rete (`Tools/rete.ps1 -SoloStanza`), un host e un ospite con il microfono finto e un pack con un video
  vero:
  - l'ospite entra in una stanza libera e la prende; l'host non la può prendere;
  - l'ospite registra la prima battuta, la riascolta, la rifà, la manda e finisce;
  - l'host ha la seconda take, quella giusta, e vede «ha finito».
- [x] `Tools/test.ps1` e `Tools/rete.ps1` completi restano verdi.

## Contratti usati
- «Take», «Take in rete», «Serata», «Scena», «Le classi base»; nuovo: «Doppiaggio nella stanza».

## Domande
- Per Astra: nel tuo 024 il modello dell'asta e dello schermo estende `AVoxDubStation` e dà la capsula con
  `GetCapsule()`. Le misure di adesso: quadro largo 3 m con il centro a 1,90 m, capsula a 1,45 m (appena sotto la
  bocca, che è a 1,48: così dal microfono non copre lo schermo) e a 3 m dalla parete, chi doppia 40 cm dietro. Se le
  tue sono diverse, cambiale nel figlio.

## Consegna

Ramo `claude/025-doppiaggio-stanza`, sopra `main` (e8273a3). Non dipende dal 032 (#31). Provato sul PC dell'utente il
17 dicembre 2026, con Unreal a turno con Astra.

**Cosa c'è**
- La stanza nella serata (`FVoxEvening`):
  - la richiesta `Stanza` (A = id della stanza, vuoto per lasciarla) e `FVoxEvening::TakeRoom`;
  - `FVoxEveningPlayer::Room` e `FVoxEveningView::RoomOwner`;
  - l'host accetta solo le stanze di tipo `dubbing` (`AVoxGameMode::IsDubbingRoom`).
- La postazione (`AVoxDubStation`, `Scene/VoxDubStation.h`): base, asta, capsula, schermo e cartello. Le funzioni
  che il modello di Astra può cambiare sono virtuali: `GetScreenTransform`, `GetCapsule`. Il gioco la mette da sé
  (`PlaceIn`) nelle stanze di doppiaggio che non ne hanno una, contro la parete lontana dalla porta.
- La targhetta della porta con il nome di chi ha la stanza (`AVoxDoor::ShowPlate`).
- Il registratore senza mondo (`FVoxDubDesk`, `Game/VoxDubDesk.h`): battute, stati della take, «ho finito».
- Il doppiaggio su ogni PC (`UVoxDubbing`, `Game/VoxDubbing.h`, uno per mondo):
  - prende la stanza in cui si entra, se è libera;
  - prepara la scena senza le proprie battute e legge a parte gli originali, per O;
  - accende lo schermo della propria stanza e mostra la battuta da un secondo prima;
  - R, O, P, Invio, frecce e Backspace, con le regole del 2D;
  - lo stato dell'invio viene da `UVoxTakeMail` e si controlla con l'impronta;
  - «ho finito» con `RequestDone`, ritirato con `RequestNotDone`;
  - nel montaggio la registrazione si ferma e le take da inviare partono da sole;
  - il cartello: battuta, personaggio, frase, stato della take, avvisi, tempo che resta e tasti.
- I tasti in `AVoxPlayerController` (azioni `Registra`, `Originale`, `TuaTake`, `Invia`, `BattutaPrima`,
  `BattutaDopo`, `Scarta`). Valgono solo nella propria stanza, a menu chiuso.
- I comandi `Vox.Stanza <id>|lascio` e `Vox.Doppia registra|originale|mia|invio|indietro|avanti|scarta`.
- `Vox.ProvaStanza` e la parte 10 di `Tools/rete.ps1` (`-SoloStanza`).
- La voce «Doppiaggio nella stanza» di `CONTRATTI.md`.
- Le foto della stanza: `Tools/foto.ps1 -Stanza` (`Vox.ProvaStanza foto`), cinque foto in `Saved/Foto/Stanza`: al
  microfono, dall'ingresso, la porta dal corridoio, mentre registra, con la take pronta.

**Come appare e come si usa** (l'utente ha chiesto di curare l'aspetto anche di quello che è ancora da rifinire)
- Il cartello è un pannello scuro accanto allo schermo, alto come il quadro, in quattro parti: il titolo in ambra
  («BATTUTA 1 DI 4 · UNO»), la frase da dire (senza il «[Nome]» dei sottotitoli: il nome è già nel titolo), lo stato
  della take nel suo colore (rosso mentre registra o se l'invio fallisce, ambra da inviare, verde inviata) e i tasti.
- I tasti sul cartello sono solo quelli che servono adesso, come i pulsanti del registratore del 2D: senza take «R
  registra» e «O ascolta l'originale»; con la take pronta «P riascolta», «Invio mandala e vai avanti», «R rifalla»,
  «Backspace scartala»; mentre registra solo «R ferma». Lontano dal microfono il cartello dice «Vai al microfono per
  registrare».
- Lettere da 7–8,5 cm: dal microfono si leggono a 1080p, dall'ingresso ancora.
- Entrando la prima volta in un giro, un avviso solo: «Questa è la tua stanza: N battute da doppiare. Vai al
  microfono, i tasti sono sul cartello accanto allo schermo.» Non si ripete a ogni rientro.
- La targhetta della porta su due righe, «Stanza 2» e sotto il nome (accorciato oltre 14 lettere): su una riga sola un
  nome lungo arrivava alla finestra accanto alla porta.
- L'asta è scura, la capsula a 1,45 m, sotto il bordo dello schermo: dal microfono si vede tutto il quadro.
- Le forme di base sono colorate con `BasicShapeMaterial` (il parametro `Color`): quelle dell'engine hanno il
  materiale a scacchi. La capsula è un cilindro: la sfera dell'engine restava bianca.

**Le scelte prese da sole**
- Chi esce dalla partita tiene la sua stanza finché un altro non la prende: se rientra la ritrova.
- Una take rifatta che non si fa (annullata, troppo corta) lascia quella di prima.
- Backspace scarta solo una take non inviata. Se la battuta aveva già una take all'host, torna quella.
- Una take già all'host da prima (si è usciti e rientrati) conta come inviata.
- Le frecce e Invio aspettano la fine della take che si sta registrando o rifinendo.
- Sul cartello niente frecce disegnate: il carattere di `UTextRenderComponent` potrebbe non averle. Si scrive
  «Frecce» e «Freccia sinistra».

**Provato**
- `Tools/test.ps1`, 53 su 53. Nuovi:
  - `VoxShow.Doppiaggio.Registratore`: ordine, avanti e indietro, take rifatta, take annullata che lascia quella di
    prima, stati dell'invio (con l'impronta giusta), Invio senza take, scarta, «ho finito» all'ultima battuta e
    ritirato tornando indietro o registrando, take già all'host, battute nuove che tengono le take.
  - `VoxShow.Serata.Stanze`: una stanza a testa, la stanza di chi c'è non si prende, chi è uscito la perde quando un
    altro la prende, lasciarla la libera.
- `Tools/foto.ps1 -Stanza`: le cinque foto, guardate una per una; da lì le correzioni dell'aspetto qui sopra.
- `Tools/rete.ps1 -SoloStanza`, 15 su 15. Un host e un ospite sullo stesso PC, suono acceso a volume zero, un pack con
  un video vero (Theora) e il microfono finto:
  - l'host porta l'ospite al microfono della stanza 2: l'ospite la prende, la targhetta dice il suo nome sulla seconda
    riga, l'host non la può prendere;
  - la scena della stanza è pronta senza le 2 battute dell'ospite, e lo schermo si accende;
  - l'ospite registra la prima battuta (ritardo misurato +1…+8 ms), la riascolta con O e con P, la rifà con un altro
    tono e la manda con Invio;
  - frecce indietro e avanti; registra la seconda, la scarta, la rifà e con Invio finisce;
  - all'host arriva la take rifatta, non la prima (impronte diverse), e vede «ha finito: 2 take su 2 battute».
- `Tools/rete.ps1` completo, 93 su 93 in 340 s: le parti di prima restano verdi con la stanza in più.

**Corretto strada facendo**
- Nella prima prova completa l'ospite usciva dal gioco 84 ms dopo «ha finito», prima che l'host lo controllasse: la
  prova ora aspetta 3 s prima di uscire.
- Con il microfono finto una take rifatta usava ancora la voce della prima: ora ogni take apre il microfono finto di
  adesso.

**Da provare con le persone**
- Il microfono vero, a schermo intero, nella casa con la luce vera.
- Due PC veri (Hamachi o Steam): la stanza, le take, «ho finito».
- Quando arrivano l'asta e lo schermo di Astra: le misure e la capsula (vedi Domande).
