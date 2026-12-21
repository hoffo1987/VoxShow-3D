# 090 · Accordo, l’onda fra i rocchetti

**Inventario numerato e totali prima di modellare. Una voce per sessione, fotografie vere e brief prima della costruzione. Solo Blender tramite MCP, anche per varianti, appoggi e controlli. Dettagli da primo piano ovunque. Unreal e partita soltanto a foyer finito su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/090-accordo` da `79bfd1e` · voce 08 dell’[inventario](../docs/arte/inventario-ingresso.md). 13 oggetti, 8 strutture, 21 modelli unici e 23 istanze.

## Domande

Risolta la consultazione delle fotografie dalla sessione principale nel browser integrato. Riscontri in `Saved/090/viste.md` e nel [brief](../docs/arte/090-accordo.md).

## Perimetro

- [Accordo](../Modelli/Ingresso/SM_Accordo.py) è il pannello ornamentale da 220 × 110 cm sulla parete del banco. Resta un solo oggetto statico, senza UCX. I rocchetti sono parte del bassorilievo.
- In [VoxFoyer.cpp](../Source/VoxShow/Private/Character/VoxFoyer.cpp) il montaggio ha origine (−648, +309, 191) cm e imbardata 180°. La parete arriva a Y 310 e i suoi listelli in rilievo a Y 309,57. Controllare i quattro appoggi, la luce tra pannello e profili, la distanza dalle doghe e da Partitura e il passaggio dietro il banco.
- Conservare le scene in uso. Sorgente, ritorno FBX e composizione con il banco in scene private 090. Foto Cycles di insieme, dorso, taglio inferiore, imbocchi del nastro e fissaggi. Richiedere gli stessi contatti fra i solidi e la stessa associazione fra vertici, materiali e UV sul file reimportato.

## Riproduzione

Nella sessione Blender collegata tramite MCP, in modalità oggetto, caricare [lo studio](../Modelli/Ingresso/accordo_blender.py) con `runpy.run_path`. La funzione `run()` costruisce in una nuova scena, controlla il modello, esporta e reimporta l’FBX, salva il file Blender e ripristina la scena di partenza. Per gli scatti selezionare le camere con `views` e, per la verifica visiva dell’FBX, `comparison`. La camera 10 usa il gruppo `088 · Ficus e accoglienza` già aperto. Il parametro `counter` consente di indicare un'altra scena con gli stessi tre modelli.

Per riprendere da un modello già presente, caricare la scena indicata in `Saved/090/attiva.txt` oppure `gruppo.txt`. Con `pictures(s, [1,3])` si ottengono la vista completa e la bobina di sinistra. `pictures(s, [10])` richiede la scena del gruppo. Per il ritorno usare il nome in `esportazione.json`. Dopo ogni chiamata MCP ripristinare in `finally` la scena attiva all’avvio. Le prove precedenti restano separate dal set definitivo.

## Esito

`Saved/090/Accordo.blend`, `Saved/090/SM_Accordo.fbx`, scatti Cycles e resoconti `sorgente.json`, `ritorno.json`, `esportazione.json` e `banco.json`. Nelle [verifiche](../Modelli/Ingresso/controllo_accordo.py), 715 volumi collegati a quattro superfici di appoggio, 714 contatti rilevati e previsti, 0 mm di scarto al ritorno. [Correzioni e misure](../docs/arte/090-accordo.md). Nessun cambiamento a Unreal né prova in gioco.

`Saved/090/Accordo-e-banco.blend` raccoglie la sorgente, la scena di ritorno e il gruppo sopra il banco. La galleria autonoma `Saved/089/Rilievi.html` comprende i 13 render del trittico e i 14 dell’onda, con ingrandimento per telefono.
