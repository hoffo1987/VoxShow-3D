# 017 Il rullo e il cinema: le take a tutti e la proiezione insieme

Di: Claude · Stato: in corso · Tappa: M1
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
- [ ] L'orologio dell'host si stima bene anche con ping lenti e sbilanciati, con un test automatico.
- [ ] Le regole della proiezione (montare, aspettare i PC, partire, entrare in corsa, rivedere, fermare, tornare in
      attesa) con un test automatico.
- [ ] Il suono della scena agganciato a un istante parte dal punto giusto, con un test automatico.
- [ ] In rete su questo PC, con un host e un ospite:
  - l'ospite ha solo la sua take, prende dall'host le altre e lo dice; l'host monta il rullo;
  - la proiezione parte da sola quando l'ospite è pronto, e sui due PC la scena è allo stesso punto (scarto sotto
    i 40 ms);
  - l'ospite esce e rientra durante la proiezione: riparte al punto giusto;
  - rivedere fa ripartire tutti insieme; fermare ferma tutti.
- [ ] Test automatici e una parte nuova in `Tools/rete.ps1`.

## Contratti usati
- Serata (015), Scena agli ospiti (016), Take in rete (012), Scena (009). In `CONTRATTI.md` una voce nuova, «Rullo e
  cinema».

## Domande
Nessuna per ora.
