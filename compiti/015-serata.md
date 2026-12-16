# 015 La serata sull'host: scena, cast e fasi

Di: Claude · Stato: in corso · Tappa: M1
Brief: «La serata», punti 1, 3, 4, 5, 6 e 7; «La stanza di doppiaggio», il computer dell'host come regia

## Cosa
Le regole della serata, che tiene l'host e che vedono tutti. Vengono dalla sala del VoxShow 2D (`server.js` 0.9.6:
`selectPack`, `claim`, `startDubbing`, `done`, `maybeAllDone`, `toLobby`), con una differenza che viene dal brief: si
doppia tutti insieme, ognuno nella sua stanza, e non a turni.
1. **In attesa** l'host sceglie la scena tra i pack del suo PC. Ogni PC dice se ha la stessa scena: confronta le
   battute, i loro tempi e i personaggi, non il nome della cartella.
2. **Il cast** funziona come nel 2D. Ognuno prende un personaggio libero o lo lascia; l'host lo può dare a chiunque o
   toglierlo. Una scena nuova azzera il cast.
3. **Si comincia** quando l'host dà il via, anche con un timer in minuti. Ogni battuta va a chi ha il primo dei suoi
   personaggi, se è nella serata. Se nessuno ha preso un personaggio, o qualcuno non ha la scena, il via non parte e
   l'host legge il perché.
4. **Il doppiaggio:**
   - ognuno doppia solo le sue battute, e una take arriva all'host solo se la battuta è sua (la `Policy` del 012);
   - chi entra durante il doppiaggio guarda, e doppia dalla scena dopo;
   - chi esce e rientra ritrova le sue battute e le sue take.
5. **Il montaggio** comincia quando tutti quelli con battute hanno finito, quando scade il timer o quando lo decide
   l'host:
   - chi ha finito l'ha detto quando le sue take erano già tutte all'host;
   - dopo la fine si aspettano le take ancora in viaggio, al massimo 90 s;
   - chi è uscito si aspetta 60 s;
   - le battute senza take restano originali.
6. **Il rullo è pronto** quando il montaggio ha tutte le take che arriveranno. Lo stato dice, per ogni battuta,
   l'impronta della take o «originale». La proiezione e il cinema sono un altro compito.
7. L'host può sempre tornare in attesa: si tiene la scena e si rifà il cast.

Fuori:
- l'interfaccia del computer: qui ci sono le regole, i comandi della console e lo stato che l'interfaccia userà;
- la stanza (clip sullo schermo, copione, registrare e rifare), il rullo, il proiettore e il cinema;
- il video e il pack a chi non li ha (014);
- la scaletta e le espulsioni.

## Criteri (verificabili)
- [ ] Le regole senza rete reggono i casi del 2D e quelli nuovi, con un test automatico:
  - cast: chi prende, chi lascia, un personaggio già preso, l'host che assegna;
  - via: senza cast, con qualcuno senza scena, con un timer;
  - doppiaggio: battute assegnate, chi entra a metà, chi esce e rientra;
  - fine: tutti hanno finito, timer scaduto, attesa massima, take in ritardo;
  - `Policy` e ritorno in attesa.
- [ ] In rete su questo PC, con un host e un ospite:
  - l'host sceglie una scena che c'è su tutti e due i PC; l'ospite prende un personaggio e l'host l'altro;
  - al via ognuno manda le take delle sue battute, e una battuta non sua è rifiutata;
  - tutti e due vedono il rullo pronto, con le stesse impronte.
- [ ] Ogni passo della serata scrive una riga `serata:` nel registro. `Tools/rete.ps1` ha una parte nuova.

## Contratti usati
- Rete (002), Pack (008), Take in rete (012). In `CONTRATTI.md` una voce nuova, «Serata».

## Domande
- Nessuna per ora. Le scelte prese da sole, cioè 90 s per le take in viaggio e 60 s per chi è uscito, sono nella
  consegna.

## Consegna
