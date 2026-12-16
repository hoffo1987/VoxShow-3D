# 004 Prototipo della voce spaziale

Di: Claude · Stato: rivisto da Astra, corretto · Tappa: M0, prima cosa di M1
Brief: «Voce e audio», «Rischi» punto 1

## Cosa
La prova che decide la voce del gioco: VOIP di UE5, una sorgente posizionale per ogni giocatore (UVOIPTalker),
Steam Audio come spazializzatore. Due stanze, un corridoio, una porta a tre stati.

## Criteri (verificabili)
- [ ] Nella stessa stanza la voce viene dalla direzione giusta, in cuffia. *Misurato sì (`Tools/voce.ps1`); resta da
  sentirlo con le orecchie.*
- [x] Da una porta aperta arriva attutita; da una porta chiusa o chiusa a chiave non arriva niente.
- [ ] Ritardo della voce misurato tra due PC, scritto nella consegna. *Il gioco lo misura da solo; servono due PC.*
- [ ] Prova con le casse al posto delle cuffie: c'è eco? Scritto nella consegna. *Serve una serata vera.*
- [x] Se una parte non regge, una proposta alternativa in `DECISIONI.md`: la 22, Resonance Audio al posto di Steam
  Audio.

## Contratti usati
- `AVoxDoor`, `AVoxRoom`.

## Domande
- Per Astra: che riverbero vuoi per stanza di doppiaggio, corridoio, ristoro e cinema? Bastano tre parole per luogo.
  *Risposta nella revisione: studio asciutto, caldo, raccolto; corridoio breve, morbido, diffuso; ristoro caldo,
  vivo, intimo; cinema ampio, ovattato, controllato. Applicate (sotto, «Riverbero»), da confermare in cuffia su due
  PC.*

## Consegna

15 dicembre, Claude, ramo `claude/004-voce-spaziale`.

### Cosa fa il gioco adesso
- **Chi sente chi.** Ogni stanza, il corridoio e gli altri luoghi sono scatole (`AVoxRoom`); porte e aperture sono
  passaggi tra due luoghi (`AVoxDoor`). Le regole stanno in `FVoxAcoustics`, senza fisica:
  - nella stessa stanza la voce arriva dalla bocca di chi parla e cala con la distanza (da 1,2 m, sparisce a 26 m);
  - da un altro luogo arriva dal passaggio aperto più vicino a chi ascolta, lungo il percorso più corto (fino a 4
    passaggi): una porta aperta toglie 7 dB e taglia sopra i 2.500 Hz, un'apertura senza porta toglie 1,4 dB e
    taglia sopra i 9.000 Hz;
  - porta chiusa o chiusa a chiave: niente;
  - chi è ON AIR non sente nessuno (si accende con `Vox.InOnda`; il compito 010 lo collega alla registrazione della take).
- **La voce nello spazio.** Per ogni altro giocatore c'è una voce posizionata (`UVOIPTalker` del motore) che parte
  dalla bocca o dal passaggio da cui arriva. Resonance Audio la rende in binaurale (HRTF) con il riverbero della
  stanza in cui sei.
- **In rete.** L'host smette di mandare la voce a chi non la deve sentire (`GameplayMutePlayer`): a porta chiusa la
  voce non passa nemmeno in rete. Sul PC di chi ascolta il volume va comunque a zero.
- **Le porte.** Tre stati, replicati; l'anta gira in mezzo secondo.
  - E apre e chiude.
  - Se la porta è chiusa e dentro c'è qualcuno, E da fuori bussa invece di aprire. Chi è dentro sente bussare dalla
    porta e legge «Bussano alla porta: premi E per aprire».
  - L chiude a chiave, solo da dentro. Da fuori una porta a chiave non si apre. Quando la stanza si svuota, si
    sblocca da sola.
- **Il microfono.** Di base è sempre aperto. Dal menu (Esc) si passa a «tieni premuto T per parlare»; la scelta resta
  salvata.
- **Il ritardo.** Quando un giocatore comincia a parlare, lo dice all'host con l'ora del server. Chi lo sente annota
  quando la voce gli arriva davvero. Nel registro compare «voce: ritardo misurato da …: N ms (ping M ms)», e
  `Vox.Voce` mostra le ultime 10 misure. È una stima: comprende il buffer della voce del motore (`voice.JitterDelay`)
  e l'attesa per accorgersi che la voce è cominciata.
- **La mappa.** `Tools/genera_mappa.py` adesso costruisce anche le stanze dietro le aperture: pavimento, soffitto,
  muri e una luce. Le misure vengono da `kinds` in `Data/pianta.json`. Mette un `AVoxDoor` per ogni apertura e un
  `AVoxRoom` per ogni luogo.

### Le prove
- `Tools/voce.ps1`, **7 su 7** (dopo la revisione), in 20 secondi, senza microfono.
  - Come funziona: una voce finta passa dalla stessa strada di quella che arriva dalla rete, e si misura quello che
    esce dal mixer.
  - Sinistra: sulle alte a sinistra 9,9 dB più forte che a destra (su tutto il suono 3,5 dB: sulle voci basse la
    testa fa poca ombra). Destra: lo stesso, a destra.
  - Porta aperta: 16 dB più bassa e con le alte al 53%.
  - Porta chiusa, chiusa a chiave, ON AIR: silenzio.
  - ON AIR mentre l'altro parla, senza spostare niente: silenzio dopo 70 ms, via libera alla take dopo 107 ms e da
    lì 71 dB sotto la stessa stanza (serve almeno 50).
  - Il suono è in `Saved/voce-prova.wav`: sette pezzi (sinistra, destra, ON AIR mentre parla, porta aperta, porta
    chiusa, chiusa a chiave, ON AIR), da ascoltare in cuffia.
- `Tools/rete.ps1`, **18 su 18**, di cui 12 nuove, con host e ospite su questo PC. L'host entra in una sala di
  doppiaggio, chiude la porta, la riapre e mette l'ospite ON AIR. Si controlla che l'host smetta di mandare la voce e
  ricominci, che tutti e due smettano di sentirsi a porta chiusa e che l'ospite abbia una voce sola, quella dell'host.
  `-SoloVoce` lancia solo questa parte.
- `Tools/test.ps1`, **11 su 11**, con le 5 nuove `VoxShow.Voce.Regole.*`: luoghi, stessa stanza, porte, bussare,
  rispondere al colpo.
- Il gioco da solo (target Game) compila.

### Trovato strada facendo
- Senza finestra (`-nullrhi`) il motore non dice mai all'audio dove sta chi ascolta, e Resonance non parte. Nel gioco
  vero la finestra c'è; nella prova del suono lo fa la prova stessa a ogni fotogramma.
- Il client riceve il proprio PlayerState prima che il controller lo conosca. Per un attimo si prendeva per un altro
  giocatore e si creava una voce da solo. Adesso si riconosce dall'ID di rete; `rete.ps1` lo controlla.
- Resonance funziona solo con il suo spazializzatore **e** il suo riverbero insieme: è il riverbero che rende il
  suono binaurale. Tutti e due sono in `Config/DefaultEngine.ini`.
- Il VOIP del motore arriva al massimo a 24 kHz: basta per parlarsi. La take vera a 48 kHz passa da un'altra strada
  (compito 010).

### Riverbero (dalle parole di Astra)
| Luogo | Pareti, pavimento, soffitto | Carattere |
|---|---|---|
| Stanza di doppiaggio (`studio`) | tende pesanti, parquet, pannelli fonoassorbenti | asciutta, calda, raccolta |
| Corridoio | intonaco grezzo, linoleum, pannelli | breve, morbido, diffuso |
| Foyer | intonaco, marmo, intonaco | ampio, rimbomba (provvisorio) |
| Sala ristoro | legno, parquet, soffitto di legno | calda, viva, intima |
| Stanza del proiettore | cemento dipinto, piastrelle | piccola, dura (provvisorio) |
| Cinema | tende, tende, pannelli | ampio, ovattato, controllato: coda lunga ma bassa e scura |

### Dopo la revisione di Astra
- **Rispondere al colpo dal corridoio.** Chi aveva bussato poteva allontanarsi dalle porte, premere E entro 8 secondi
  e aprirsi da solo la stanza. Adesso `AnswerKnock` vuole chi risponde nella stanza della porta e dalla parte della
  stanza, e il colpo si annulla quando la porta cambia stato (aperta, chiusa a chiave). Prova:
  `VoxShow.Voce.Regole.RispondereAlColpo`, con chi bussa lontano dalle porte e chi è dentro che risponde.
- **ON AIR mentre qualcuno parla.** Andare ON AIR cambiava solo il valore: l'host se ne accorgeva fino a 250 ms dopo e
  la voce sfumava in un terzo di secondo. Adesso `RequestOnAir` spegne le voci subito sul PC del giocatore e l'host
  ricalcola subito chi manda la voce a chi. `IsQuietForTake()` dice quando la take può cominciare. La prova lo
  controlla con la voce che continua senza spostarsi (sopra, «Le prove»).

### Da provare con le persone
1. **La direzione in cuffia.** Ascoltare `Saved/voce-prova.wav`, poi in partita girarsi verso un amico che parla.
2. **Il ritardo tra due PC.** Basta una serata: a fine serata nel registro di ogni PC ci sono le righe «voce: ritardo
   misurato». Il registro sta nella cartella del gioco, in `VoxShow/Saved/Logs/VoxShow.log`; oppure si chiede a Claude di
   leggerlo.
3. **Le casse.** Una persona con le casse invece delle cuffie: gli altri sentono l'eco della propria voce? Se sì, i
   rimedi sono le cuffie o «tieni premuto T».
4. **Bussare e chiave** in due: uno dentro, uno fuori.
