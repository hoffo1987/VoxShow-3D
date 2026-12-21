# Per gli agenti (Astra e chiunque lavori qui)

## PRIORITÀ MASSIMA · Modelli 3D, da leggere per prima in ogni sessione

**Prima l'inventario numerato con i totali. Poi un modello alla volta, fotografie reali prima di modellare,
sempre Blender tramite MCP e qualità da primo piano per ogni parte. Prove in Unreal e in gioco solo alla
fine e solo su richiesta esplicita dell'utente.** Riporta queste regole in testa a ogni compito di
modellazione, comprese varianti, correzioni e sottosessioni.

**Prima consegna per ogni ambiente.** Dopo le letture iniziali, ricava dai sorgenti della scena l'elenco
completo di ciò che va rifatto. Prima di modellare, salvalo in Markdown in `docs/arte/` e mostralo in chat.
Numera le voci e separa oggetti e arredi dalle strutture della mappa, da affrontare per ultime. Indica
i subtotali e il totale dei modelli unici. Annota a parte le copie dello stesso modello e gli accessori
inclusi, senza contarli due volte. Se l'elenco esiste già, riprendilo. Dopo ogni modello aggiorna lo stato
della voce e comunica quanti sono completati, quanti restano e qual è il prossimo.

1. **Delimita il lavoro.** Individua l'oggetto nel gioco, il suo script e i punti di contatto con ciò che lo
   circonda. Lavora sul modello scelto e sui suoi accessori fino alla verifica finale. In una stanza parti
   dagli oggetti e lascia le strutture della mappa per ultime. Se l'utente divide il lavoro, assegna a ogni
   sottosessione un modello distinto con gli stessi criteri.
2. **Studia il vero.** Cerca e osserva foto reali d'insieme e di dettaglio, anche dei componenti secondari.
   Prima di intervenire scrivi in `docs/arte/` il brief del modello con i link, cosa ricavare da ciascuna fonte,
   proporzioni, misure, materiali, finiture, concept per VoxShow e criteri visivi di riuscita.
3. **Usa Blender tramite MCP.** Ispeziona la scena aperta e preserva il lavoro presente. Costruisci e controlla
   il modello nella sessione collegata. Mantieni riproducibili gli script in `Modelli/`. Se MCP è scollegato,
   ripristina la connessione prima di modellare. L'esportazione automatica da sola non sostituisce questa fase.
4. **Cura l'intero oggetto.** Verifica la silhouette dalla distanza di gioco e la costruzione da vicino,
   anche sul retro e sotto. Dai spessore ai bordi e cura giunzioni, ferramenta, cuciture, cavi, superfici,
   oggetti appoggiati e contenuti secondo il soggetto. Rispetta scala, venature, rugosità e usura dei materiali.
5. **Controlla ogni attacco.** Cerca distacchi, parti sospese, incastri errati e compenetrazioni da più lati.
   Se emerge un difetto, controlla tutte le parti analoghe. Verifica anche le pose in movimento quando previste
   e ripeti i controlli sulla geometria esportata. Conserva perni, collisioni, passaggi e funzioni in Unreal.
6. **Mostra il risultato.** Confronta i render Cycles con le foto reali e correggi i difetti prima della consegna.
   Invia in chat una vista intera e primi piani leggibili anche da telefono. Per ogni modello esegui i
   controlli e i render in Blender tramite MCP, senza avviare Unreal o il gioco per le prove intermedie.
7. **Riserva le prove UE alla fine.** A remaster dell'ambiente concluso, esegui i test in Unreal e la
   prova in gioco soltanto quando l'utente li chiede esplicitamente. La fine dell'elenco o la sola
   richiesta di integrazione in UE non autorizzano automaticamente i test.

Per calibrare il livello di dettaglio consulta gli esempi del [microfono](docs/arte/microfono.md),
del [divano](docs/arte/divano.md) e degli [innesti del Ficus](docs/arte/076-ficus.md).
Per il foyer usa il [passaggio alla sala d'ingresso](docs/arte/avvio-ingresso.md).

## Letture iniziali e regole del progetto

Questo repository è VoxShow 3D. Prima di fare qualsiasi cosa leggi, in quest'ordine:

1. `BRIEF.md`: cosa facciamo e perché.
2. `COLLABORAZIONE.md`: chi fa cosa e le regole di lavoro.
3. `CONTRATTI.md`: nomi, cartelle, classi base, formati dei dati.
4. `STATO.md` e `DECISIONI.md`: a che punto siamo.
5. I tuoi compiti aperti in `compiti/`, a partire dalle domande rivolte a te.

Si lavora sul PC Windows dell'utente, ognuno nella sua copia del repository (Astra in `VoxShow-3D-astra`). Come
dividere il PC con Claude (Unreal, Blender, RAM) è scritto in `COLLABORAZIONE.md`, alla voce «Il PC in due».

Le regole che non si saltano mai (tutte le altre in `COLLABORAZIONE.md`):

- Con l'altro agente comunichi solo attraverso i file del repository.
- Un compito, un ramo (`astra/NNN-titolo` o `claude/NNN-titolo`), una richiesta di merge, una revisione sola.
- Una scelta che cambia il brief si propone in `DECISIONI.md` e la conferma l'utente.
- Testo prima dei binari. Prima di toccare un `.uasset` o un `.umap`: `git lfs lock`.
- Documenti e scritte del gioco in italiano; nomi nel codice in inglese.

## Il gioco 2D: guardalo, non inventarlo

Il gioco 2D da cui si parte è nel repository `hoffo1987/voxshow`, e sul PC dell'utente c'è già, accanto a questo
repository. Si legge e si prova soltanto: non si modifica niente, non si fanno commit e non si lancia `npm install`
lì dentro.

- Il codice di VoxShow 2D: `%USERPROFILE%\Desktop\The Choicer Voicering`. L'architettura, il protocollo di rete e la
  storia delle correzioni sono in `README.md`; le regole della serata, del doppiaggio e della rete in `src/main/`; le
  schermate, i token dell'interfaccia (`src/renderer/styles.css`) e i caratteri (`src/renderer/assets/fonts/`) in
  `src/renderer/`; i valori di riferimento nei test di `test/`.
- VoxShow 2D da lanciare, per vedere come si comporta davvero: `%USERPROFILE%\Desktop\VoxShow-win32-x64\VoxShow.exe`
  (le istruzioni per chi gioca sono nel suo `LEGGIMI.txt`).

Prima di decidere come funziona qualcosa che VoxShow 2D ha già (le fasi della serata, i personaggi, il doppiaggio, il
copione, le take, il rullo, l'interfaccia, la rete), guarda come lo fa il 2D e fai lo stesso, adattato alla stanza 3D.
Un modello che si usa nel gioco (un leggio, un computer, un mixer) nasce già pensando a che cosa serve: guarda nel 2D
che cosa ci fa chi gioca. Se una cosa non si trova, non si inventa: si chiede nelle «Domande» del compito.
