# 107 · Il raccordo sopra l’arco

**Prima l’inventario numerato con i totali. Poi un modello alla volta, fotografie reali e brief prima di modellare, sempre Blender tramite MCP anche per le varianti e qualità da primo piano per ogni parte. Prove in Unreal e in gioco solo alla fine e solo su richiesta esplicita dell’utente.**

Di Astra · ramo locale `astra/107-corona-portale` · [inventario 17 di 21](../docs/arte/inventario-ingresso.md)

## Domande

L’utente segnala il raccordo incompleto sopra l’arco nella foto di partita del 106. Rifare la parte superiore di SM_Imbotte, collegarla alle pareti e controllare entrambi i lati. Resta in corso la consegna richiesta di test e fotografie aggiornate del foyer.

## Riscontro della sottosessione di Astra

Leggere AGENTS e le letture iniziali in ordine. Solo ispezione dei sorgenti e rapporti, senza git, Blender, Unreal, avvio di altri programmi, modellazione o modifiche ai sorgenti. Scrivere il solo riscontro in `Saved/107/quote.md` per aiutarmi a raccordare entrambe le facce dell’arco con le cornici longitudinali del salone e le ali. Riportare gli ingombri da rispettare in cm negli assi del modello SM_Imbotte, le incoerenze degli attuali Box e gli eventuali vincoli per adattare le prove di importazione del 106 a una sola mesh modificata. La principale si occupa di tutte le altre attività. Coordinamento mediante file.

## Correzione

[Fotoriferimenti, concept, modello e misure](../docs/arte/107-corona-portale.md). Il riscontro della sottosessione in `Saved/107/quote.md` ha distinto lo spazio per la traversa di sala da quello fra le due insegne sul retro. Il vecchio rivestimento attraversava l’architrave della mappa, incrociava i due pannelli di rovere e terminava 40 cm prima delle pareti.

[Il montaggio della sala](../Source/VoxShow/Private/Character/VoxFoyer.cpp) elimina il blocco e i due listelli precedenti. Il nuovo profilo appartiene alla voce 17. Il legno laterale si arresta a 14,9 cm dall’asse del portale. Il labbro e il vetro si fermano a 16 cm, sulle estremità della stessa sezione trasversale. Una spalla di noce collega la gola scura alla cornice. La schiena dei listelli verticali è a contatto col rovere e i pannelli arrivano a Z 273 cm. I battiscopa di sala terminano sulla battuta. [Al bivio](../Source/VoxShow/Private/Character/VoxWings.cpp) lo zoccolo e il filetto lasciano 1,3 mm al coprifilo.

- In Blender MCP, `make()` in [portale_quinte.py](../Modelli/Ingresso/portale_quinte.py) ha verificato 35 coppie su sorgente e altrettante sul ritorno. Nessuna interferenza. Per ogni anta 181 pose, riserva di 4,453 mm fra i campioni. Distanza minima dalle quinte di 65,74 cm con entrambe le ante aperte. Le scene precedenti sono rimaste aperte.
- La compilazione di `VoxShowEditor Development` è riuscita. Importatore 20/20. Acquisito il blocco LFS sulla sola imbotte e conservata la precedente in `Saved/107/precedente.uasset`. Importazione con `Tools/modelli.ps1 -Modello SM_Imbotte -FbxIngresso -RiusaMateriali`. Normali FBX, sei materiali assegnati, Nanite attivo con tutti i 218.108 triangoli anche in riserva. Nessuna modifica alle mappe. Rapporti in `Saved/107`.

## Basi tangenti e dati salvati

L’imbotte del 099 era fra gli otto modelli senza errori al 106. Nella prima riserva costruita con il nuovo fregio, il [controllo](../Tools/prova_superfici_ingresso.py) ha trovato 28 tangenti e 28 binormali non valide. Il rapporto è in `Saved/107/prima-delle-basi.json`.

Aggiunta la voce 17 al gruppo dell’[importatore](../Tools/modelli.py) che conserva le basi corrette. La nuova importazione ha corretto 28 angoli. Dopo la chiusura del processo di importazione, la prova in un altro processo ha verificato le 21 riserve e le basi di sorgente dei 14 modelli trattati. Nessun errore. I dati misurati per gli altri 20 modelli coincidono con il 106. Il totale aggiornato è di 4.186.732 triangoli e 169 slot. Sono state lette 4.888.125 normali, altrettante tangenti e altrettante binormali nelle riserve. Rapporti in `Saved/107/importazione-finale.json` e `Saved/107/superfici.json`.

## Prove dopo la revisione

`Tools/foto.ps1 -Casa -Profilo Epic -SenzaBuild` ha registrato le 19 viste della partita singola su `L_Casa`. A 1920 × 1080, media locale di 70,5 fps verso l’arco e 48,1 fps verso il portone, rispettivamente su 71 e 60 intervalli. Le stesse viste del 106 davano 70,9 e 48,2 fps. Le misure riguardano queste singole inquadrature. Dalla posizione indicata dall’utente si vede la luce girare sui due angoli. Sotto il soffitto il verde e i filetti risultano più scuri che nello studio Cycles.

`Tools/test.ps1 -SenzaBuild` ha superato 73 test automatici su 73 in 53 s, compreso `VoxShow.Ingresso.BasiTangenti`. Nessun test saltato. Rimangono i due avvisi delle prove video sulla conversione interrotta alla chiusura e sull’apertura del filmato di prova. Il registro di avvio dell’editor contiene anche messaggi generici `Condition failed` già presenti nel 106 prima dell’esecuzione della suite. Rapporto in `Saved/107/test-finale.txt`. Rilasciato il blocco Git LFS.

Il percorso di `Tools/demo.ps1 -Verifica -Ingresso -Profilo Epic` su `L_Bivio` ha registrato apertura di entrambe le ante, uscita in atrio, rientro e richiusura. Completato il passaggio fra portone, sala e bivio nei due sensi. Le due foto della partita e le 48 della visita sono in `Saved/107/Foyer/index.html`, tutte a 1920 × 1080. Il confronto con la stessa posizione del 106 è in `Saved/107/Foyer/confronto.html`. L’archivio `Saved/107/VoxShow-foyer-107.zip` comprende anche la foto precedente in una sottocartella.
