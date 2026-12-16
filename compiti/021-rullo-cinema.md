# 021 Il rullo e il cinema: le take a tutti e la proiezione insieme

Di: Claude · Stato: consegnato, da rivedere · Tappa: M1
Brief: «La serata», punti 7 (il montaggio non fa un file), 8 (il rullo; la proiezione parte quando ogni PC ha tutte
le take) e 10 (si rivede); «Rete e tecnica» (la sincronia del video, gli orologi allineati con i ping)

## Cosa
A doppiaggio finito la serata ha il rullo (compito 015: battuta → impronta della take). Come il «Guarda» di VoxShow 2D
(`watch.js`, `server.js` 0.9.6: `enterWatchPrep`, `watchReady`, `startWatch`, `replay`; `net.js`: l'orologio del
server), ogni PC suona video e take a tempo, e tutti partono insieme:
1. chi registra una take se la tiene anche sul suo PC (`Saved/Serata/Take/<impronta>.wav`, come l'host);
2. appena c'è il rullo, ogni PC prende dall'host le take che non ha, con la via della scena (compito 016: a pezzi, con
   conferma e ripresa, alla velocità che la linea permette), e dice all'host a che punto è;
3. ogni PC allinea il suo orologio a quello dell'host con i ping, come `net.js` del 2D (il ping più veloce dell'ultimo
   mezzo minuto, al massimo 15 ms di spostamento per ping);
4. l'host monta il rullo (`Vox.Proietta`): la proiezione parte da sola quando ogni PC presente ha la scena e tutte le
   take pronte, a un istante dell'orologio dell'host, dopo tre bip; chi non è pronto dopo un minuto entra in corsa,
   appena può, al punto giusto;
5. sul PC di ognuno lo schermo del cinema suona la scena con le take (`FVoxScene`, compito 009) e la fa partire
   all'istante giusto: il suono si aggancia all'orologio quando la scheda audio chiede il primo blocco, il video insegue
   il suono come nella stanza;
6. l'host può rivedere (`Vox.Rivedi`: tutti ripartono insieme) e fermare (`Vox.Ferma`); `Vox.InAttesa` porta alla scena
   dopo, come oggi.

Lo schermo per ora sta nella stanza del proiettore della mappa grezza: il cinema vero, sotto, non c'è ancora. Se nella
mappa c'è un attore con il tag `VoxCinemaSchermo`, lo schermo va lì (larghezza dalla sua scala X, in metri).

Fuori:
- il rullo da prendere e il proiettore da montare con le mani (modelli e interazione: con la stanza, e la parte
  grafica è di Astra, decisione 23); il cinema nella mappa;
- le voci al cinema (q38: aperte o solo emote, lo decide l'host);
- salvare il doppiaggio e il video da esportare (M2).

## Criteri (verificabili)
- [x] L'orologio dell'host si stima bene anche con ping lenti e sbilanciati, con un test automatico.
- [x] Le regole della proiezione (montare, aspettare i PC, partire, entrare in corsa, rivedere, fermare, tornare in
      attesa) con un test automatico.
- [x] Il suono della scena agganciato a un istante parte dal punto giusto, con un test automatico.
- [x] In rete su questo PC, con un host e un ospite:
  - l'ospite ha solo la sua take, prende dall'host le altre e lo dice; l'host monta il rullo;
  - la proiezione parte da sola quando l'ospite è pronto, e sui due PC la scena è allo stesso punto (scarto sotto
    i 40 ms);
  - l'ospite esce e rientra durante la proiezione: riparte al punto giusto;
  - rivedere fa ripartire tutti insieme; fermare ferma tutti.
- [x] Test automatici e una parte nuova in `Tools/rete.ps1`.

## Contratti usati
- Serata (015), Scena agli ospiti (016), Take in rete (012), Scena (009). In `CONTRATTI.md` una voce nuova, «Rullo e
  cinema».

## Domande
Nessuna per ora.

## Consegna

Ramo `claude/017-rullo-cinema` (nato come 017, rinumerato 021: il 017 è il movimento del 03 di Astra, #21), sopra
`claude/016-scena-ospiti`. Usa la serata, la via della scena e le take in rete.
Ha dentro anche le correzioni del 015 e del 016 chieste da Astra. Provato sul PC dell'utente il 16 dicembre 2026, con
Unreal a turno con Astra.

**Cosa c'è**
- Le take su ogni PC (`UVoxTakeMail`):
  - chi manda una take se ne tiene una copia in `Saved/Serata/Take/<impronta>.wav`, come l'host;
  - `-VoxTakeDir=` cambia la cartella, per le prove con più istanze;
  - l'impronta di una take è `TakeHash`, il BLAKE3 a 40 cifre del rullo.
- Il rullo a tutti (`UVoxSceneMail`). Passa dalla via della scena, con un elenco a parte per ogni ospite: la scena e il
  rullo non si fermano a vicenda.
  - Sull'host, `HostReel`: quando la serata ha un rullo (`AVoxGameMode::PushEvening`), offre le sue take con i loro
    nomi d'impronta.
  - Sull'ospite, `WantReel`:
    - guarda quali take ha già nella sua cartella;
    - chiede all'host solo le altre;
    - controlla l'impronta di ognuna prima di tenerla;
    - riprende dopo una caduta.
- L'orologio dell'host (`UVoxHostClock`, `FVoxClockSync`, `Net/VoxHostClock.h`), dal `net.js` del 2D:
  - un ping al secondo sulla via di ogni giocatore;
  - tra gli ultimi 30 vale il più veloce;
  - al massimo 15 ms di spostamento per ping, salvo un salto oltre mezzo secondo;
  - l'ospite appena entrato aspetta il primo ping prima di dire l'ora.
- La proiezione nella serata (`FVoxEvening`):
  - la fase `Proiezione`;
  - le richieste `Proietta`, `Rivedi`, `Ferma` (solo l'host) e `HoIlRullo` (a che punto è ogni PC, `ReelLoad`);
  - nella vista: `ReelPrint` (l'impronta del rullo), `ShowStart` (l'istante d'inizio sull'orologio dell'host),
    `ShowPlay` (cambia a ogni partenza e fermata) e `bShowWaiting`.
  - La proiezione parte da sola quando tutti i presenti sono al 100%, oppure dopo 60 s (chi manca entra in corsa).
    Parte sempre 3,5 s dopo, il tempo dei tre bip.
- Il cinema su ogni PC (`UVoxCinema`, `Scene/VoxCinema.h`, uno per mondo):
  - segue la vista;
  - prende il rullo;
  - prepara la scena con le take (`FVoxScene::Prepare`) e i tre bip prima dello zero, come `watch.js`;
  - fa partire suono e video all'istante giusto (`UVoxSceneSound::StartAtTime`, `AVoxScreen::StartAtTime`), anche
    in corsa;
  - ogni secondo controlla di quanto la scena si è allontanata dall'orologio dell'host, e oltre 80 ms la riallinea.
- Lo schermo:
  - va dove c'è un attore con il tag `VoxCinemaSchermo`;
  - senza, sulla parete di fondo della stanza del proiettore della mappa grezza;
  - senza nemmeno quella, davanti al giocatore.
- Il suono agganciato a un istante (`FVoxSceneClock::RestartAt`): l'istante si fissa quando la scheda audio chiede il
  primo blocco, che parte dal punto giusto.
- I comandi `Vox.Proietta`, `Vox.Rivedi` e `Vox.Ferma`.
- `Vox.ProvaCinema` e la parte 9 di `Tools/rete.ps1` (`-SoloCinema`). `Start-VoxIstanza -ConSuono` accende il suono,
  ma a volume zero (`au.LinearGainScalarForFinalOutut 0`): l'orologio della scena è la scheda audio.
- La voce «Rullo e cinema» di `CONTRATTI.md`.

**Le scelte prese da sole**
- Il rullo ha la sua impronta (24 cifre, dalle impronte delle take in ordine): un PC dice di essere pronto solo per
  quel rullo.
- Si aspettano i PC per 60 s, poi si parte e chi manca entra in corsa (nel 2D si aspettava senza limite).
- Lo stacco prima dello zero è di 3,5 s: i tre bip a −3, −2, −1 s, più mezzo secondo perché la vista arrivi a tutti.
- Si riallinea oltre 80 ms. Sotto quella soglia un salto si sente più dello scarto.

**Provato**
- `Tools/test.ps1`, 43 su 43. Nuovi:
  - `VoxShow.Rete.Orologio` (l'orologio dell'host, con ping che ci mettono 20 ms all'andata e 20 al ritorno):
    - ping sbagliati scartati;
    - il primo ping pulito basta;
    - ping lenti e storti (200 ms all'andata, 10 al ritorno, sbaglierebbero di 95 ms) non spostano niente finché c'è
      quello pulito;
    - uscito il pulito dalla finestra di 30, l'orologio si sposta 15 ms alla volta;
    - una correzione di 50 ms arriva al quarto ping;
    - un salto oltre mezzo secondo arriva subito.
  - `VoxShow.Serata.Proiezione`, le regole:
    - il rullo ha un'impronta, e quanto è pronto un PC conta solo per quel rullo;
    - monta solo l'host, una volta;
    - si aspettano i PC, poi si parte 3,5 s dopo sull'orologio dell'host;
    - in proiezione le take si rifiutano;
    - rivedere e fermare cambiano il giro;
    - in attesa si dimentica tutto;
    - dopo un minuto si parte senza chi manca, e chi è uscito non si nomina.
  - `VoxShow.Scena.Aggancio`:
    - il primo blocco della scheda audio comincia da dove sarà la scena quando si sente, e lo zero arriva all'istante
      giusto;
    - chi entra in corsa parte dal punto degli altri;
    - una ripartenza normale non si aggancia;
    - i bip prima dello zero suonano.
- `Tools/rete.ps1 -SoloCinema`, 10 su 10 in 60 s. Le due istanze hanno il suono acceso a volume zero e ognuna la sua
  cartella delle take.
  - L'ospite ha già le sue 2 take e chiede all'host le altre 2 (0,3 MB).
  - La proiezione parte quando tutti e due hanno il rullo.
  - Lo zero della scena è lo stesso sui due PC: 0,2 e −0,3 ms nei due giri.
  - L'ospite stima l'orologio dell'host a 2,4 e −1,5 ms (sullo stesso PC dovrebbe essere 0).
  - La scena non si allontana dall'orologio dell'host più di 11 ms, e non si riallinea mai.
  - L'ospite esce a 8 s, rientra ed entra in corsa a 11,08 s della scena, con lo zero spostato di 0,3–1,6 ms nei giri fatti.
  - L'host rivede da capo e ferma; l'ospite segue.
- Con `-ConVideo` (l'host con la scheda video, in una finestra piccola), 10 su 10. Il video segue il suono:
  - alla prima partenza scarto medio 20 ms, 95% sotto 86 ms, un salto, partito con 83 ms di ritardo;
  - alla seconda partenza scarto medio 11 ms, 95% sotto 20 ms, nessun salto, partito con 3 ms di ritardo.
  Senza scheda video (`-nullrhi`, il resto delle prove) il lettore non decodifica l'H.264: lì si misura solo il suono.

**Cosa resta fuori**
- Non è provato su Steam tra due PC. Qui l'orologio si misura sullo stesso PC, dove lo zero vero è uguale per tutti;
  tra due PC conta il ping, e si vedrà con la prossima serata con un amico.
- La prima partenza del video è la più lenta (83 ms di ritardo e un salto, poi segue). Se in serata si vede, il video
  si può aprire e mettere in pausa al montaggio del rullo, prima dei bip.
- Il cinema vero nella mappa, il rullo da prendere e il proiettore da montare con le mani: parte grafica di Astra
  (decisione 23). Il codice cerca già l'attore con il tag `VoxCinemaSchermo`.
- Le voci al cinema (q38) e la stanza durante la proiezione.
- Le take restano in `Saved/Serata/Take/` finché non si cancellano a mano, come le scene ricevute.
- I bip sono un tono fatto dal codice (1 kHz, 0,1 s): un suono vero si mette con gli altri suoni del gioco.

## Revisione di Astra (PR #25) e risposta

Astra ha rivisto `3ab7c9e` il 16 dicembre: cinque punti da correggere e il numero del compito. Tutti corretti.

0. **Il numero.** Il 017 è il movimento del 03 di Astra (#21). Questo compito diventa il **021**: il file, i commenti
   del codice, `CONTRATTI.md`, `STATO.md` e `Tools/rete.ps1`. Il ramo resta `claude/017-rullo-cinema`, perché la PR è
   aperta su quel ramo.
1. **L'host proiettava un'altra versione della scena.**
   - Sull'host il cinema usa il pack scelto (`Scene.Key`), non il primo con la stessa impronta.
   - Un ospite non si fida più delle battute uguali. Chiede sempre all'host l'elenco dei file (016) e prende un pack di
     qui solo se è uguale file per file (`UVoxSceneMail::SameAsHost`):
     - gli stessi file usati, con misura e impronta;
     - lo stesso video di partenza, o lo stesso video convertito se è una scena ricevuta.
   - Se il pack di qui non è uguale, la scena si rimette insieme come nel 016: i file uguali da qui, gli altri
     dall'host. Il cinema dell'ospite usa quella.
   - L'host può non riuscire a fare l'elenco (per esempio il suo video non si converte). Allora l'ospite usa il pack
     di qui e lo scrive nel registro: è meglio che restare senza scena.
2. **Una take sbagliata con il nome giusto bloccava il rullo.** C'è un modo solo di scrivere una take,
   `UVoxTakeMail::StoreTake`:
   - prima in un file a parte, poi al suo posto, sostituendo quello che c'era;
   - vale solo se alla fine nel file c'è proprio quella take (impronta, non lunghezza).
   Lo usano tutti e tre i punti che scrivono una take: l'host quando arriva, la copia di chi la manda e l'ospite quando
   arriva il rullo. Una take troncata sull'host si sostituisce al nuovo invio. Sull'ospite, se la sostituzione non
   riesce, la take non vale e si richiede.
3. **Un ospite appena entrato perdeva 30 secondi.** Host o ospite lo dice la partita (`NM_Client`), non il
   collegamento dei file. Senza collegamento il rullo resta da chiedere, e la richiesta parte da `LinkUp`.
4. **«Rivedi» saltava l'attesa.** Finché la prima partenza aspetta i PC (o il minuto), «Rivedi» risponde «La
   proiezione parte quando tutti hanno il rullo.» e non fa partire niente.
5. **Il video non si riapriva dopo un errore.** Il cinema non si ricorda più il percorso. A ogni partenza chiede allo
   schermo `HasVideo`, che è vero solo se quel video è aperto, o si sta aprendo, senza errori. Un errore che arriva
   dopo, dal lettore, lo rende falso. Se non è aperto, il cinema lo riapre.

**Prove nuove**
- `VoxShow.Rete.Scena.UgualeAllHost`. Il pack dell'host e una sua copia sono uguali. Non sono uguali:
  - un'altra musica della stessa lunghezza;
  - niente musica;
  - un altro video;
  - un file usato in più.
  Se l'host ha l'altra musica, vale l'altro pack.
- `VoxShow.Rete.Take.FileGiusto`:
  - una take troncata si sostituisce;
  - una take della stessa lunghezza ma diversa, con il file aperto da un altro (la sostituzione non riesce), non si
    conferma;
  - chiuso il file, si sostituisce.
- `VoxShow.Serata.Proiezione`: «Rivedi» durante l'attesa lascia `ShowStart` a zero.
- `VoxShow.Scena.VideoDaRiaprire`: dopo un'apertura fallita, `HasVideo` è falso anche con lo stesso nome.
- `Tools/rete.ps1 -SoloCinema`, rifatta: host e ospite hanno ognuno la sua cartella di pack.
  - L'host ha il pack e una variante con le stesse battute e una musica, e sceglie la variante. L'ospite ha solo il
    primo. I due PC devono preparare la scena con la stessa musica, quella della variante.
  - Dopo il rientro l'ospite cancella le take avute dall'host, stacca il collegamento dei file e ricontrolla il
    rullo. Il rullo deve aspettare, non andare in errore, e arrivare appena l'ospite si ricollega.
- `Tools/rete.ps1 -SoloScena`: con «gia» la scena c'è uguale all'host, presa da qui senza scaricare niente.


**Provato dopo le correzioni** (16 dicembre, sul PC dell'utente)
- `Tools/test.ps1`: 46 su 46, con i quattro test nuovi.
- `Tools/rete.ps1 -SoloCinema`: 13 su 13.
  - L'host prepara «Prova cinema B».
  - L'ospite rimette insieme la scena: 2 file dall'host, 8 dai suoi pack, il video convertito da sé.
  - Tutti e due usano la stessa musica.
  - Senza collegamento il rullo aspetta; ricollegato, arriva in 1,2 s.
  - Zero della scena sui due PC: −2,4 e −0,1 ms.
- `Tools/rete.ps1 -SoloCinema -ConVideo`: 13 su 13. Il video si apre una volta sola e segue il suono: scarto
  medio 21 ms alla prima partenza, 12 ms alla seconda.
- `Tools/rete.ps1` completo: 78 su 78.
  - Nella serata l'host non può mandare la scena finta (il video non è un video): l'ospite usa la sua e lo scrive.
  - Con «gia» la scena c'è uguale all'host, presa da qui senza scaricare niente.
