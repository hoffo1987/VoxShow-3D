# Per gli agenti (Astra e chiunque lavori qui)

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

## Modelli 3D

- Per ogni modello usa sempre Blender tramite MCP, anche per le varianti. Controlla la scena aperta e conserva il lavoro già presente.
- Prima di modellare consulta sempre riferimenti reali. Scrivi nel brief del modello i link e quali dettagli seguire per forma, proporzioni, materiali e finiture.
- Riporta entrambe le indicazioni in ogni nuovo compito di modellazione, anche quando lo affidi a una sottosessione.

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
