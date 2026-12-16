# 014 La scena a chi non ce l'ha: pack e video dall'host

Di: Claude · Stato: in corso · Tappa: M1
Brief: «La serata», punto 3 (l'host sceglie la scena); «Pack e contenuti» (il video convertito in MP4); «Rete e
tecnica» (i file a pezzi, con conferma e ripresa)

## Cosa
Quando l'host sceglie una scena (compito 015), chi non ce l'ha sul suo PC la riceve dall'host, come in VoxShow 2D
(`server.js` 0.9.6: `prepareNext`, i file per impronta; `localpack.js`: quello che c'è già non si scarica):
1. l'host prepara la scena: i file del pack (le clip, i loro testi, le immagini, la musica, `_pack_info.ini`) e il
   video già convertito in MP4 (con l'audio dentro solo se il pack non ha la musica, come `keepAudio` del 2D);
2. a chi non ha la scena manda l'elenco dei file, con misura e impronta; il PC dell'ospite risponde quali gli mancano
   (quelli già arrivati in un'altra serata non si rimandano);
3. i file viaggiano a pezzi, con le regole del 012 nell'altra direzione: conferma di ogni pezzo, ripresa dopo una
   caduta, impronta controllata all'arrivo;
4. sul PC dell'ospite la scena finisce in `Saved/Serata/Scene/<impronta della scena>/` come un pack normale, con il
   video pronto (`dub_video.mp4`, che non si riconverte). Il pack si legge come gli altri, ha la stessa impronta della
   scena dell'host, e la serata lo vede: «su questo PC c'è»;
5. la linea va più veloce di oggi (50 KB/s per le take): un video da 20–40 MB deve arrivare in un tempo da serata.

Diverso dal 2D: l'host non fa da server HTTP, c'è solo la connessione del gioco. I file passano sulla via di ogni
giocatore (`AVoxFileLink`, compito 012) e non fermano la voce: la linea non si satura mai.

Fuori: la scaletta (preparare la scena dopo mentre si gioca), i file dell'host per aggiornare il gioco, ffmpeg dentro il
gioco (proposta 14: oggi ogni PC ne ha bisogno per leggere l'audio delle clip).

## Criteri (verificabili)
- [ ] Le regole dei pezzi reggono file grandi (decine di MB) senza tenerne una copia per ogni ospite, con un test
      automatico.
- [ ] Il lettore dei pack legge una scena ricevuta (video `dub_video.mp4` pronto) e le dà la stessa impronta.
- [ ] In rete su questo PC, con un host e un ospite che non ha il pack:
  - l'host sceglie la scena, l'ospite la riceve tutta, con le impronte giuste, e la serata dice che ce l'ha;
  - la connessione cade a metà: l'ospite rientra e riprende da dove era;
  - una seconda volta la scena non si scarica più;
  - la linea dell'ospite non si satura e il ping resta normale; si misura quanto va veloce.
- [ ] Test automatici e una parte nuova in `Tools/rete.ps1`.

## Contratti usati
- Take in rete (012), Serata (015), Pack (008). In `CONTRATTI.md` una voce nuova, «Scena agli ospiti».

## Domande
- Per l'utente: la proposta 14 (ffmpeg installato con il gioco). Oggi chi riceve la scena ha bisogno di ffmpeg per
  l'audio delle clip, come per leggere i suoi pack; con la 14 non servirebbe niente di installato a mano.

## Consegna
