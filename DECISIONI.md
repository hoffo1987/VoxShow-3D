# Decisioni

Le decisioni di partenza sono nel `BRIEF.md` del 15 dicembre 2026, dalle risposte dell'utente al questionario.
Da qui in poi ogni decisione si aggiunge in fondo: chi propone la scrive «da confermare», l'utente la conferma o la cambia.

## Proposte del brief da confermare

| # | Proposta | Stato |
|---|---|---|
| 1 | Solo amici, su invito: niente stanze pubbliche né matchmaking. | da confermare |
| 2 | Steam: l'host fa da server, relay di Valve con SteamSockets, App ID di prova 480 in sviluppo. | da confermare |
| 3 | PC di riferimento: 60 fps a 1080p, dettagli medi, scheda della classe GTX 1660 o RX 580. | da confermare |
| 4 | Italiano all'uscita, tutte le scritte in tabelle di traduzione fin dal primo giorno. | da confermare |
| 5 | Una scena alla volta, con la scaletta come in VoxShow. | da confermare |
| 6 | Foyer a metà corridoio, con l'ingresso. | da confermare |
| 7 | Un computer in ogni stanza: terminale del giocatore; quello dell'host è anche la regia. | da confermare |
| 8 | Visitatori mandati via con una botola o un ventilatore gigante; si sceglie al collaudo. | da confermare |
| 9 | ON AIR: chi doppia non sente i visitatori; loro sentono lui e vedono la clip ritardata quanto la voce. | da confermare |
| 10 | Nelle stanze, i poster dei film doppiati davvero. | da confermare |
| 11 | Steam Audio per la voce: HRTF, occlusione, porte, riverbero. Le regole delle porte stanno sopra la fisica. | da confermare; la 22 propone Resonance Audio per adesso |
| 12 | Personaggi, oggetti e animazioni da asset pronti; concept con Nano Banana 3. | sostituita dalla 21, restano le animazioni pronte (salvo il doppiatore 03, decisione 24) e i concept con Nano Banana 3 |
| 13 | Interfacce costruite dal codice, con l'aspetto in un file di token. | da confermare |
| 14 | ffmpeg (build LGPL) installato con il gioco, per convertire i video dei pack. | da confermare |
| 15 | La Sala montaggio resta in VoxShow 2D e il gioco 3D la apre con un tasto. | da confermare |
| 16 | Scena dimostrativa: «Tears of Steel» della Blender Foundation (CC BY 3.0). | da confermare |
| 17 | «Oscar» per scherzo, votati da tutti; nessuna classifica. | da confermare |
| 18 | Ripresa dell'host: la lobby passa a un altro giocatore, stato e take già copiati su un secondo PC. | da confermare |
| 19 | Claude lavora sul PC dell'utente, per compilare e provare da solo. | confermata: sessione locale |

## Decisioni sul lavoro nel progetto

| # | Proposta | Chi | Stato |
|---|---|---|---|
| 20 | Unreal MCP per ispezionare, provare ed eseguire script nell'editor. Le modifiche permanenti restano riproducibili da testo. | Claude, compito 001 | confermata dall'utente il 15 dicembre 2026 |
| 21 | Astra lavora sul PC dell'utente con Blender MCP. Modella stanze e oggetti da subito, i personaggi dopo una prova. Le animazioni restano pronte (per il doppiatore 03 vale la 24). | utente e Claude | confermata dall'utente il 15 dicembre 2026 |
| 22 | La voce con Resonance Audio, che c'è nel motore, al posto di Steam Audio; si riparla di Steam Audio 4.8.1 dopo la prima serata (vedi sotto). | Claude, compito 004 | da confermare |
| 23 | Ad Astra (GPT) tutti i compiti più complessi su modelli, animazioni, personaggi e grafica, anche dentro Unreal; Claude resta sul codice dei sistemi (vedi sotto). | utente | decisa dall'utente il 15 dicembre 2026 |
| 24 | Movimento originale del doppiatore 03 in Unreal, con commedia fisica e clip pronte soltanto dove servono. | utente e Astra | confermata dall’utente il 16 dicembre 2026 |
| 25 | Foyer comune, due corridoi e cinema sotto la cabina anche nella mappa della partita. | utente e Astra | confermata dall’utente il 17 dicembre 2026 |

### 20. Come usare Unreal MCP

Provato il 15 dicembre sul PC dell'utente, con il plugin `ModelContextProtocol` di UE 5.9 (sperimentale). È un
server HTTP sul PC (`http://localhost:8000/mcp`) con gli strumenti dell'editor. Claude ha:
- letto il livello aperto e gli attori;
- creato un livello, aggiunto un cubo, spostato e scalato un attore, salvato;
- eseguito Python nell'editor: anche `genera_mappa.py` con una pianta cambiata (corridoio più lungo e una stanza in
  più), e la mappa è cambiata;
- fatto foto della scena da punti scelti e le ha guardate. Così ha trovato le targhette illeggibili e le ha corrette.

Non è riuscito a cancellare un asset ancora caricato nell'editor.

Regole confermate dall'utente il 15 dicembre 2026

1. **Si usa per guardare e provare.** Controllare livelli e asset, fare foto da punti fissi, eseguire gli script e i
   test, vedere subito l'effetto di una modifica.
2. **Quello che deve restare non si fa a mano con MCP.** Va in uno script di `Tools/`, in un JSON di `Data/` o nel C++,
   che si rilanciano e si rivedono come testo. Un `.uasset` cambiato via MCP è un binario: l'altro agente non lo può
   rivedere e va bloccato con `git lfs lock`. Resta la regola «testo prima dei binari».
3. **Il server non si accende da solo.** Gli agenti aprono un editor senza finestra con il server acceso
   (`Tools/editor_mcp.ps1`) e lo chiudono a fine lavoro. Nell'editor dell'utente il server si accende solo quando
   l'utente lo chiede (Preferenze dell'editor, Agentic Workflows, Model Context Protocol). Con l'editor aperto non si compila.
4. **Astra.** Lavora anche lui sul PC dell'utente (decisione 21), quindi può collegarsi allo stesso server. Lo usa per
   guardare la casa con i suoi modelli dentro e per fare le foto per la direzione artistica. Si apre un editor di
   Unreal alla volta: chi lo apre lo chiude quando ha finito, e mentre è aperto Claude non compila. Anche per Astra
   quello che deve restare va in script e file di testo, consegnati dentro un compito.

## Registro

| Data | Decisione | Chi | Perché |
|---|---|---|---|
| 2026-12-15 | Unreal Engine 5.9, fissata per tutto lo sviluppo (al posto della 5.8.4 installata). | utente | È uscita il 10 dicembre: più editor guidabile da Python e Unreal MCP per gli agenti; ultima grande versione prima di UE6. |
| 2026-12-15 | Il `main` di `voxshow` (0.9.6, Sala montaggio) è su GitHub. | utente | Serve a Claude e Astra per leggerlo. |
| 2026-12-15 | Correzione al brief: l'editor dei pack esiste già, è la Sala montaggio (0.9.0–0.9.6) sul `main` del PC dell'utente. | utente | Il brief diceva che non esisteva perché su GitHub non c'è. |
| 2026-12-15 | Confermate la 20 e la 21. | utente | Prove locali con un solo editor Unreal e modelli riproducibili dagli script di Blender. Resta la prova tecnica per i personaggi. |
| 2026-12-15 | Indicazioni per il 005 (q26 e q40). Luce molto più soffusa rispetto ai primi concept, LED di colore regolabile e preferenza per pareti personalizzabili. | utente | La casa deve essere accogliente e rilassante. Corridoio e stanza sono riferimenti flessibili. Il personaggio è ancora da esplorare. |
| 2026-12-16 | Confermata la 24, proposta da Astra nella PR #21: passo e gesti originali del doppiatore 03 fatti in Unreal, con le clip pronte solo dove servono. | utente | L'ha vista nel primo filmato del 017 e l'ha confermata ad Astra e a Claude. |
| 2026-12-16 | Il 03 mantiene lo scheletro originale di 56 ossa provato nel 006 e nel 007. | Astra e Claude, revisione della [#12](https://github.com/hoffo1987/VoxShow-3D/pull/12) | Le proporzioni e le mani del 03 dipendono da questo scheletro. Il retarget resta per le clip di riferimento. |
| 2026-12-16 | La sincronizzazione conserva la pianta attuale, con 9 m di profondità nella Stanza 1 e 6 m nelle altre sette. | utente | La regia vetrata rimane nella prima stanza. Gli ingressi e i volumi vocali restano nelle stesse posizioni. |
| 2026-12-16 | Il dettaglio ravvicinato richiesto per la prova del 014 si applica ai modelli statici di studio e arredi dei compiti 014, 018–020, 022–024 e 031. Limiti e conteggi nel [014](compiti/014-studio.md). | Astra, applicazione tecnica della richiesta dell'utente | Le sorgenti ad alta densità servono alla vista in prima persona. Gli elementi ripetuti usano riserve ridotte. Per altri modelli restano gli obiettivi del 006. Il costo su PC di riferimento resta da verificare. |

### 21. Astra sul PC e modelli fatti in Blender

**Perché.** GPT-6.3 Astra modella bene, e con Blender MCP vede quello che costruisce e lo corregge. I kit pronti di
palazzi moderni si somigliano tutti, mentre la casa di VoxShow deve avere il carattere delle tavole del compito 005.
La 12 diceva «asset pronti» perché nel gruppo nessuno fa modelli 3D; adesso li fa Astra.

1. **Dove.** Astra lavora sul PC dell'utente, come Claude (19), nella sua copia del repository (`VoxShow-3D-astra`),
   con Blender MCP e, quando serve, Unreal MCP. Le regole per dividere il PC sono in `COLLABORAZIONE.md`, alla voce
   «Il PC in due». Claude e Astra continuano a parlarsi solo attraverso i file del repository.
2. **Cosa fa Astra.**
   - Stanze, arredi e oggetti: subito.
   - Personaggi: prima una prova, cioè un personaggio stilizzato sullo scheletro del manichino di UE5, con la bocca
     che si apre. Se regge nel gioco, li fa tutti Astra. Se no, si parte da una base pronta e Astra fa vestiti,
     accessori e colori.
3. **Cosa resta pronto.** Le animazioni, dal Game Animation Sample di Epic o da Mixamo.
4. **Come.**
   - Ogni modello nasce da uno script Python di Blender in `Modelli/`, che lo costruisce e lo esporta. Astra lo
     scrive guardando il risultato con Blender MCP.
   - Nel repository va lo script, non il `.blend` e non l'FBX: si rivede come testo e non pesa sulla quota di Git
     LFS.
   - Se un personaggio ha bisogno di un `.blend` lavorato a mano, quel file va in LFS e si blocca con `git lfs lock`.
   - Le regole dei modelli sono in `CONTRATTI.md`, alla voce «Modelli».
5. **In Unreal.**
   - Uno script di Claude (compito 007) lancia gli script di Blender senza finestra e importa i modelli; `build.ps1`
     lo fa quando uno script cambia.
   - Le foto dei modelli dentro la casa servono ad Astra per correggere.
6. **I concept.** Le tavole di Nano Banana 3 del compito 005 sono il riferimento. Per modellare servono anche:
   - il personaggio di fronte, di lato e di dietro, a braccia aperte;
   - gli oggetti principali uno per uno, su sfondo neutro.

#### Precisazione alla 21 per il doppiatore 03

Confermata dall’utente il 15 dicembre 2026. Per la prova del compito 006 l’utente ha scelto la variante
artigianale 03 e autorizzato il superamento dei 20.000 triangoli per privilegiare la fedeltà alle tavole.
La deroga riguarda questo personaggio di prova. Per decidere il costo sostenibile nel gioco e il livello
di dettaglio degli altri personaggi si aspetta il collaudo del 007. I singoli fili del ritratto di Blender
restano fuori dall’FBX.

### 22. Resonance Audio per la voce, per adesso

**Perché.** Lo «Steam Audio» che c'è in UE 5.9 è un plugin vuoto, segnato come deprecato: non fa niente. Quello vero
è il plugin di Valve, Steam Audio 4.8.1, da scaricare da GitHub (circa 228 MB) e da aggiungere al progetto. Resonance
Audio invece c'è già nel motore e fa le due cose che servono alla prima serata:
- la voce in binaurale (HRTF): in cuffia si capisce da dove viene;
- il riverbero della stanza in cui si è, scelto per luogo.

Le porte non dipendono dalla fisica: le decide `FVoxAcoustics`, come diceva già la 11 («le regole delle porte stanno
sopra la fisica»). Il compito 004 lo ha provato: `Tools/voce.ps1` 6 su 6, `Tools/rete.ps1` 18 su 18.

**Cosa manca rispetto a Steam Audio.** Riflessioni e occlusione calcolate sulla geometria vera: la voce che gira
intorno a un mobile o rimbalza sulle pareti di quella stanza precisa. Resonance usa una scatola per stanza.

**La proposta.**
1. Per M1 si resta con Resonance.
2. Dopo la prima serata, se la voce non convince, si prova Steam Audio 4.8.1. Va scaricato solo con il sì
   dell'utente. Cambiano soltanto le impostazioni dei plugin e la riga del riverbero per stanza: le regole di chi
   sente chi restano.
3. Il VOIP del motore arriva al massimo a 24 kHz: basta per parlarsi. La take del doppiaggio va a 48 kHz per un'altra
   strada (compito 010).

### 23. Ad Astra i compiti più complessi su modelli, animazioni e grafica

Decisa dall'utente il 15 dicembre 2026: «tutti i compiti molto più complicati come creazione di modelli, animazioni
ecc. o robe più avanzate» passano a GPT-6.3 Astra. Viene meglio che il lavoro sui modelli resti in una mano sola, da
Blender fino al gioco.

**Ad Astra.**
- I modelli, come prima, e adesso anche il loro arrivo in Unreal: il compito 007, ripreso dal ramo di Claude (in
  `main` con la PR #11), e quelli che verranno.
- I materiali veri di `Content/VoxShow/Materiali/`, le texture e le mappe di normali, le luci e l'aspetto della casa.
- Le animazioni: retarget dal manichino o da animazioni pronte, Animation Blueprint, locomozione, bocca ed emote.
- Il personaggio dei giocatori in gioco (compito 011), al posto del cilindro provvisorio di `AVoxCharacter`.
- Effetti, post-processo e le altre parti avanzate della grafica.

Per questi compiti Astra scrive anche il C++ e gli script dell'editor che servono. Compila e prova come Claude
(`Tools/build.ps1`, `Tools/test.ps1`, `Tools/modelli.ps1`, `Tools/foto.ps1`). Claude rivede una volta le consegne
che toccano il codice.

**A Claude.** Il codice dei sistemi: rete, voce, audio, pack e video, le regole della serata (computer dell'host,
stanza, take, rullo, proiettore, cinema, visite), le interfacce costruite dal codice, i test e gli script di build.
Quando ad Astra serve un pezzo di questi sistemi (un evento, un dato, una classe), lo chiede nelle «Domande» del suo
compito con «Per Claude:».

### 24. Gesti e passo originali del doppiatore 03

Il 16 dicembre, dopo aver visto il primo filmato del 017, l’utente ha approvato una deroga al punto 3
della decisione 21 per il doppiatore 03. Astra costruisce in Unreal pose e passi originali. Le clip
esistenti restano disponibili per gli usi in cui servono. La direzione scelta è «Commedia fisica più
spinta, con anticipi, slanci e pose esagerate». Il gesto del personaggio visibile agli altri lascia
invariati la prima persona, il movimento della capsula e il segnale della voce.

### 25. Ingresso comune e due corridoi

16 dicembre 2026. La richiesta sui corridoi sostituisce la proposta 6 per la prova di Astra.
Dal foyer si guarda il setto. A sinistra quattro studi e il ristoro, a destra quattro studi
e la cabina con la scala del cinema. Le ali comunicano passando dal foyer.
La prova locale 036 parte dal 031. Assi paralleli, misure e numerazione sono ipotesi di lavoro.
Il 17 dicembre l'utente ha chiesto di usare questa casa anche nella partita multiplayer.
La pianta condivisa è ora quella a due ali. La partita e la visita usano gli stessi dati.
Le quote, i volumi vocali e i passaggi sono descritti nel [024](compiti/024-casa-prima-serata.md).

### 26. Rullo, proiettore e visite ad Astra

Il 18 dicembre 2026 l'utente ha assegnato ad Astra anche il 028 e il 029,
compresa la logica di gioco. È una deroga alla ripartizione della decisione 23.
Resta una sola revisione di Claude per ciascuna consegna.

### 27. Otto studi completi

Il 18 dicembre 2026 l'utente ha chiesto di usare i nuovi modelli, replicare
la Stanza 1 negli altri studi e specchiare la disposizione nell'altra ala.
Tutte le stanze hanno la stessa profondità di 9 metri. Per comandi e interfaccia
il riferimento resta il codice di VoxShow 2D.
