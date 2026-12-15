# 004 Prototipo della voce spaziale

Di: Claude · Stato: consegnato, da rivedere (Astra) · Tappa: M0, prima cosa di M1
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
  Intanto ci sono valori provvisori (sotto, «Riverbero»).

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
  - chi è ON AIR non sente nessuno (si accende con `Vox.InOnda`; il compito 012 lo collegherà alla registrazione).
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
- `Tools/voce.ps1`, **6 su 6**, in 20 secondi, senza microfono.
  - Come funziona: una voce finta passa dalla stessa strada di quella che arriva dalla rete, e si misura quello che
    esce dal mixer.
  - Sinistra: sulle alte a sinistra 9,9 dB più forte che a destra (su tutto il suono 3,5 dB: sulle voci basse la
    testa fa poca ombra). Destra: lo stesso, a destra.
  - Porta aperta: 16 dB più bassa e con le alte al 53%.
  - Porta chiusa, chiusa a chiave, ON AIR: silenzio.
  - Il suono è in `Saved/voce-prova.wav`: sei pezzi nell'ordine qui sopra, da ascoltare in cuffia.
- `Tools/rete.ps1`, **18 su 18**, di cui 12 nuove, con host e ospite su questo PC. L'host entra in una sala di
  doppiaggio, chiude la porta, la riapre e mette l'ospite ON AIR. Si controlla che l'host smetta di mandare la voce e
  ricominci, che tutti e due smettano di sentirsi a porta chiusa e che l'ospite abbia una voce sola, quella dell'host.
  `-SoloVoce` lancia solo questa parte.
- `Tools/test.ps1`, **10 su 10**, con le 4 nuove `VoxShow.Voce.Regole.*`: luoghi, stessa stanza, porte, bussare.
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

### Riverbero (provvisorio, aspetta Astra)
| Luogo | Pareti, pavimento, soffitto | Carattere |
|---|---|---|
| Stanza di doppiaggio (`studio`) | tende pesanti, parquet, pannelli fonoassorbenti | secca, raccolta |
| Corridoio | intonaco, linoleum, intonaco | eco chiara e un po' lunga |
| Foyer | intonaco, marmo, intonaco | ampio, rimbomba |
| Sala ristoro | legno, parquet, pannelli | viva ma calda |
| Stanza del proiettore | cemento dipinto, piastrelle | piccola, dura |
| Cinema | tende, tende, pannelli | asciutta |

### Da provare con le persone
1. **La direzione in cuffia.** Ascoltare `Saved/voce-prova.wav`, poi in partita girarsi verso un amico che parla.
2. **Il ritardo tra due PC.** Basta una serata: a fine serata nel registro di ogni PC ci sono le righe «voce: ritardo
   misurato». Il registro sta nella cartella del gioco, in `VoxShow/Saved/Logs/VoxShow.log`; oppure si chiede a Claude di
   leggerlo.
3. **Le casse.** Una persona con le casse invece delle cuffie: gli altri sentono l'eco della propria voce? Se sì, i
   rimedi sono le cuffie o «tieni premuto T».
4. **Bussare e chiave** in due: uno dentro, uno fuori.
