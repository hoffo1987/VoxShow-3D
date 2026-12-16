# 016 La scena a chi non ce l'ha: pack e video dall'host

Di: Claude · Stato: consegnato, da rivedere · Tappa: M1
Numero: era il 014, riservato nei compiti 008, 010 e 012; il 014 è diventato lo studio di Astra (PR #17), quindi questo
è il 016.
Brief: «La serata», punto 3 (l'host sceglie la scena); «Pack e contenuti» (il video convertito in MP4); «Rete e
tecnica» (i file a pezzi, con conferma e ripresa)

## Cosa
Quando l'host sceglie una scena (compito 015), chi non ce l'ha sul suo PC la riceve dall'host, come in VoxShow 2D
(`server.js` 0.9.6: `prepareNext`, i file per impronta; `localpack.js`: quello che c'è già non si scarica):
1. l'host prepara la scena: i file del pack (le clip, i loro testi, le immagini, la musica, `_pack_info.ini`) e il
   video già convertito in MP4, muto come quello dell'host; se il pack non ha la musica, il suono del video va a parte
   (`dub_video.m4a`), perché nel 3D la scena lo suona per conto suo (compito 009) e non dal video;
2. a chi non ha la scena manda l'elenco dei file, con misura e impronta; il PC dell'ospite risponde quali gli mancano
   (quelli già arrivati in un'altra serata non si rimandano);
3. i file viaggiano a pezzi, con le regole del 012 nell'altra direzione: conferma di ogni pezzo, ripresa dopo una
   caduta, impronta controllata all'arrivo;
4. sul PC dell'ospite la scena si mette insieme in una cartella a parte (`Saved/Serata/Scene-in-arrivo/`) e, finita,
   passa in `Saved/Serata/Scene/<impronta della scena>/` come un pack normale, con il video pronto (`dub_video.mp4`,
   che non si riconverte). Il pack si legge come gli altri, ha la stessa impronta della scena dell'host, e la serata
   lo vede: «su questo PC c'è»;
5. la linea va più veloce di oggi (50 KB/s per le take): un video da 20–40 MB deve arrivare in un tempo da serata.

Diverso dal 2D: l'host non fa da server HTTP, c'è solo la connessione del gioco. I file passano sulla via di ogni
giocatore (`AVoxFileLink`, compito 012) e non fermano la voce: la linea non si satura mai.

Fuori: la scaletta (preparare la scena dopo mentre si gioca), i file dell'host per aggiornare il gioco, ffmpeg dentro il
gioco (proposta 14: oggi ogni PC ne ha bisogno per leggere l'audio delle clip).

## Criteri (verificabili)
- [x] Le regole dei pezzi reggono file grandi (decine di MB) senza tenerne una copia per ogni ospite, con un test
      automatico.
- [x] Il lettore dei pack legge una scena ricevuta (video `dub_video.mp4` pronto) e le dà la stessa impronta.
- [x] In rete su questo PC, con un host e un ospite che non ha il pack:
  - l'host sceglie la scena, l'ospite la riceve tutta, con le impronte giuste, e la serata dice che ce l'ha;
  - la connessione cade a metà: l'ospite rientra e riprende da dove era;
  - una seconda volta la scena non si scarica più;
  - la linea dell'ospite non si satura e il ping resta normale; si misura quanto va veloce.
- [x] Test automatici e una parte nuova in `Tools/rete.ps1`.

## Contratti usati
- Take in rete (012), Serata (015), Pack (008). In `CONTRATTI.md` una voce nuova, «Scena agli ospiti».

## Domande
- Per l'utente: la proposta 14 (ffmpeg installato con il gioco). Oggi chi riceve la scena ha bisogno di ffmpeg per
  l'audio delle clip, come per leggere i suoi pack; con la 14 non servirebbe niente di installato a mano.

## Consegna

Ramo `claude/016-scena-ospiti`, sopra `claude/015-serata` (usa la serata e la sua impronta della scena). Provato sul
PC dell'utente il 16 dicembre 2026, con Unreal a turno con Astra.

**Cosa c'è**
- `UVoxSceneMail` (`Net/VoxSceneMail.h`, GameInstance): la scena dall'host a chi non ce l'ha.
  - Sull'host: appena la serata ha una scena (`AVoxGameMode::PushEvening` → `HostScene`) prepara l'elenco dei file
    con misura e impronta, il video MP4 muto (lo stesso lavoro di conversione della scena dell'host) e, senza musica
    nel pack, il suono del video in AAC (`dub_video.m4a`, in `Saved/Cache/Audio/`). Manda a ogni ospite solo quello
    che gli manca, 4 file alla volta, da una copia sola mappata dal disco.
  - Sull'ospite: `UVoxEveningClient` la chiede quando la scena scelta non c'è (in rete, a pack letti). Prima cerca
    quello che c'è già (scene arrivate prima, file uguali nei pack di questo PC, lo stesso video di partenza da
    convertire qui), poi chiede il resto. Ogni file si controlla con l'impronta e si scrive in un altro thread; a scena
    completa la cartella passa tra le scene ricevute e i pack si rileggono.
  - Ripresa: chi esce e rientra riprende i file a metà; l'host aspetta che dica cosa gli manca prima di rimandare. Chi
    non torna per 15 minuti si dimentica. Uscire e giocare da soli non ferma la scena a metà.
  - L'ospite dice all'host a che punto è: `FVoxEveningPlayer::SceneLoad` (0–100, -1 se non arriva), per lo schermo
    del computer che verrà.
- `FVoxLine` e `FVoxLineRate` (`Net/VoxLine.h`): la velocità che si regola sulla coda della linea (come LEDBAT, RFC
  6817), per la scena e per le take. `FVoxPieceBytes`: i byte di un invio, condivisi o mappati da un file.
- `DefaultEngine.ini`: il motore lascia correre una connessione fino a 1 MB/s (prima 100 KB/s), sia su Steam sia in
  rete locale.
- Il lettore dei pack: la cartella `serata` (`FVoxPacks::ReceivedDir`, `-VoxSceneDir=`), `dub_video.mp4` pronto al
  posto di `dub_video.ogv` (`FVoxVideo::Ready`), il suono del video a parte (`VideoSoundPath`), che la scena suona
  se non c'è la musica.
- `AVoxFileLink`: le RPC della scena (`ServerSceneAsk`, `ClientSceneManifest`, `ServerSceneWant`,
  `ClientScenePiece`, `ServerSceneReply`).
- `Vox.ProvaScenaRete` e la parte 8 di `Tools/rete.ps1` (`-SoloScena`).
- La voce «Scena agli ospiti» di `CONTRATTI.md`; aggiornate «Pack» e «Take in rete».

**Le scelte prese da sole**
- L'host prepara la scena appena è scelta, non quando qualcuno la chiede: chi non ce l'ha aspetta meno. Costa un
  ffmpeg breve per il suono (pochi secondi) e le impronte dei file, che restano in cache.
- Il video va già convertito (MP4 H.264, di solito più piccolo dell'OGV) e muto; il suono a parte in AAC 192k, come
  il 2D faceva dentro il video.
- Al massimo 400 file per scena (un elenco più lungo non sta in un messaggio del motore) e 1 GB per file.
- La velocità parte da 64 KB/s, sale finché la coda resta sotto i 60 ms e non supera metà della connessione: la voce
  e la serata hanno sempre posto.
- Un file arrivato con l'impronta sbagliata si richiede, al massimo 3 volte; poi la scena «non arriva» e si riprova
  dopo 30 s.

**Provato**
- `Tools/test.ps1` 37 su 37, con i nuovi:
  - `VoxShow.Rete.Pezzi.FileGrandi`: un file da 40 MB a due ospiti da una copia sola, identico, con i pezzi giusti;
    un file mappato dal disco; i limiti delle take (non cambiano) e quelli della scena;
  - `VoxShow.Rete.Linea`: su una linea finta con la strozzatura (256, 100 e 40 KB/s, ritardo di base 20, 120 e 250
    ms) la velocità usa almeno il 75% della linea con una coda media sotto 80 ms; su una linea larga arriva al tetto
    in 5 s;
  - `VoxShow.Rete.Scena.Nomi`: i nomi di file che arrivano da un altro PC;
  - `VoxShow.Pack.Ricevuto`: una scena arrivata si legge come pack, con e senza il suono a parte.
- `Tools/rete.ps1 -SoloScena`, 7 su 7, con un pack vero (video Theora di 12 s fatto con ffmpeg e una battuta da 10 MB,
  10,7 MB in tutto):
  - l'host prepara la scena in 0,7 s (video convertito, suono a parte);
  - un ospite che non ce l'ha la riceve, esce a un terzo, rientra e riprende i 3 file a metà: 12 file uguali a quelli
    dell'host, 10,7 MB in 28,5 s con l'uscita (circa 400 KB/s, 0 byte rimandati), ping medio 2 ms, linea mai satura
    (0 giri su 236, e 0 su 254 dal lato dell'host);
  - rientrando con la scena già arrivata non scarica niente;
  - con un pack quasi uguale (un tempo cambiato: un'altra scena) prende 8 file dal suo PC, converte il video da sé e
    scarica solo 0,2 MB.
- `Tools/rete.ps1` intero, 60 su 60. Le take del 012 ora vanno a 244 KB/s (prima 52 KB/s), linea mai satura.
- `Tools/build.ps1 -Gioco`: editor e gioco compilano.

Al primo giro la prova in rete ha trovato un errore, ora corretto: uscendo, l'ospite finiva in una serata da solo
senza scena e lo prendeva per «la scena non serve più»; al rientro ricominciava da capo e l'host rimandava due file
prima di sapere cosa mancava. Il risultato era giusto per caso; ora la scena a metà resta, e l'host aspetta.

**Cosa resta fuori**
- Su Steam la linea non va oltre 256 KB/s per connessione (è il valore di Steam: il plugin del motore non lo cambia).
  Un video da 40 MB arriva in circa 3 minuti; alzarlo vuole Steamworks nel nostro codice: si vedrà con la prima
  serata vera tra due PC.
- Non è provata su Steam tra due PC (la prova è su questo PC, in rete locale).
- Lo schermo del computer che mostra a che punto è ognuno (`SceneLoad`): con l'interfaccia della stanza.
- La scaletta (la scena dopo preparata mentre si gioca) e i file per aggiornare il gioco.
- Chi riceve una scena ha bisogno di ffmpeg per leggere l'audio delle clip, come per i suoi pack (proposta 14).
- Le scene ricevute restano in `Saved/Serata/Scene/` finché non si cancellano a mano: con la Cineteca si deciderà come
  tenerle.

## Revisione di Astra (PR #20) e risposta

Corretti tutti e quattro i punti, il 16 dicembre 2026.
- **L'host mandava tutta la cartella.**
  - Chi legge un pack (`FVoxPacks::LoadDubPack`) ora segna in `FVoxDubPack::Files` i file che usa davvero: le info,
    l'autore e il sottotitolo se si leggono da lì, l'icona, la musica, e di ogni battuta tenuta l'audio, il testo e
    l'immagine.
  - L'host fa l'elenco da lì, non dalla cartella: appunti, copie e battute senza tempi restano a casa.
  - Un file che serve con un nome che non si può mandare è un errore della scena. Prima veniva saltato, e l'ospite
    avrebbe letto un pack diverso.
- **L'elenco in un messaggio solo.**
  - `FVoxSceneManifest::WireBytes` stima quanto pesa l'elenco nel messaggio: ogni testo come lo scrive FArchive, in
    UTF-16 se c'è una lettera fuori dall'ASCII.
  - Sopra 48 KB, o sopra 400 file, l'host non lo manda (`UVoxSceneMail::ManifestProblem`). All'ospite arriva solo il
    perché, in una riga, senza la lista dei file.
- **La scena di prima che continuava ad arrivare.**
  - Se l'host sceglie un'altra scena, `UVoxEveningClient` ferma quella che si stava prendendo
    (`UVoxSceneMail::NotNeeded`), anche se la nuova c'è già su questo PC.
  - Fuori dalla serata non si ferma niente: quello che è arrivato riprende al rientro, come prima.
- **File rimasti da prima nella scena finita.**
  - In `CheckLocal` un file dell'elenco vuoto si svuota, se c'era con dei byte.
  - Arrivato tutto, prima di passare tra le scene ricevute:
    - dalla cartella in arrivo si tolgono i file che non sono nell'elenco di adesso;
    - ogni file si rilegge con misura e impronta. Il video convertito su questo PC deve solo esserci, perché è uguale a
      quello dell'host solo con lo stesso ffmpeg.
  - Un file che non torna si cancella e si richiede all'host, al massimo 3 volte.
- **Provato.**
  - `VoxShow.Pack.FileUsati`, nuovo test:
    - un pack con appunti, una copia e una battuta senza tempi;
    - l'elenco ha solo i 7 file usati;
    - quei file da soli, in un'altra cartella, danno lo stesso pack.
  - `VoxShow.Rete.Scena.Elenco`, nuovo test:
    - la stima non sta mai sotto quello che scrive FArchive, con nomi ASCII, accentati e giapponesi;
    - 80 file normali e 400 nomi corti passano;
    - 400 nomi lunghi accentati no, con un perché di una riga.
  - `Tools/rete.ps1 -SoloScena`:
    - nella cartella del pack dell'host ci sono degli appunti: non sono nell'elenco e non arrivano;
    - il file vuoto del pack arriva vuoto;
    - con «cade», da fuori, l'ospite lascia nella cartella in arrivo una musica vecchia e riempie il file vuoto. Nella
      scena finita la musica non c'è (il registro dice «tolti … file rimasti da prima»), il file è vuoto, il pack non
      ha musica né autori, e nella cartella ci sono tanti file quanti nell'elenco;
    - nuovo modo «cambia»: l'host sceglie una seconda scena e, quando l'ospite l'ha presa al 10%, torna alla prima, che
      l'ospite ha già. Dopo 3 s la seconda è ferma: stato «niente», nessuna richiesta, e nel registro «non serve più».
