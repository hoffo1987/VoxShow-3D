# 108 · La cornice sopra il portone

**Prima l’inventario numerato con i totali. Una voce alla volta, foto reali e brief prima di modellare. Sempre Blender MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo alla fine e su richiesta esplicita.**

Di Astra · ramo locale `astra/108-corona-portone` da `645d1a1` · [inventario 14 di 21](../docs/arte/inventario-ingresso.md)

## Domande

Nessuna. L’utente richiede il rifacimento sopra il portone d’ingresso con raccordo delle cornici laterali al soffitto come per il portale del 107, test e nuove fotografie in gioco.

## Riscontro della sottosessione di Astra

Leggere AGENTS e le letture iniziali in ordine. Ispezionare solo i sorgenti e i rapporti esistenti senza git, Blender, Unreal, avvio di altri programmi, modellazione o modifiche ai sorgenti. Scrivere il solo riscontro in `Saved/108/quote.md` per aiutarmi a raccordare luce, soffitto, pannelli e cornici sui lati del portone. Riportare gli ingombri da rispettare negli assi del modello SM_Portone in cm, comprese le parti più alte dei pannelli, gli eventuali incroci sul lato del vestibolo e le attenzioni per le prove delle due ante. La principale si occupa di tutte le altre attività. Coordinamento mediante file.

## Esecuzione di Astra

La sottosessione ha confrontato le misure di telaio, pareti, cornici e plafone in `Saved/108/quote.md`. Foto e criteri nel [brief 108](../docs/arte/108-corona-portone.md). In Blender MCP ho rifatto la parte sopra il sopraluce del [portone](../Modelli/Ingresso/SM_Portone.py) e il suo retro. L’FBX contiene anche il pannello superiore del vestibolo, il fregio e i risvolti sui lati. La [posa in partita](../Source/VoxShow/Private/Character/VoxFoyer.cpp) elimina le vecchie fasce e raccorda alle due estremità il noce, l’opale, il supporto e la gola. Ho riallineato anche le scene di verifica delle ante, del vestibolo e delle quinte.

In Blender sono rimaste aperte le scene esistenti, con `079 · Palma Elegans` attiva. Rapporti e otto viste Cycles in `Saved/108`. Nessun incastro fra telaio e architettura dopo avere accorciato i filetti inferiori. Corsa verificata per entrambe le ante sul sorgente e sull’esportazione. Il riscontro finale comprende il contatto col soffitto sui due lati della parete e le quattro sezioni delle cornici in ciascun angolo.

Compilazione di VoxShowEditor Development completata. Superati i 20 test dell’importatore. Blocco Git LFS sul solo portone e copia della versione precedente in `Saved/108/precedente.uasset`. Importato il solo `SM_Portone` con `Tools/modelli.ps1 -Modello SM_Portone -FbxIngresso -RiusaMateriali`. Tutti gli 11 materiali assegnati, normali FBX, Nanite attivo, 4.402 angoli corretti, una collisione e 173.150 triangoli. Nessuna mappa riscritta.

## Dati salvati e partita

Il [controllo delle superfici](../Tools/prova_superfici_ingresso.py) ha riletto i 21 modelli in un secondo processo di Unreal. Nel confronto con il 107 sono cambiate solo le misure del portone. Il foyer conta 4.206.644 triangoli e 170 slot. Nelle riserve sono state verificate 4.910.318 normali e altrettante tangenti e binormali. Nessun valore non valido nelle riserve o nelle basi di sorgente trattate. Il portone conserva la profondità da −29,18 a 12,97 cm in Unreal e raggiunge quota 316,1 cm. Rapporti in `Saved/108/importazione.json` e `Saved/108/superfici.json`.

`Tools/foto.ps1 -Casa -Profilo Epic -SenzaBuild` ha registrato le 19 viste della partita singola su `L_Casa`. A 1920 × 1080 le due medie locali sono 71,6 fps verso l’arco su 72 intervalli e 48,2 fps verso il portone su 60. Al 107 erano 70,5 e 48,1 fps. La seconda inquadratura taglia il profilo alto, quindi il percorso su `L_Bivio` include anche cinque nuove foto mirate al raccordo.

## Collaudo e immagini

`Tools/test.ps1 -SenzaBuild` ha superato 73 test su 73 in 49 s, incluso `VoxShow.Ingresso.BasiTangenti`. Nessun test saltato. Come nel 107, due avvisi delle prove video sulla conversione interrotta alla chiusura e sull’apertura del filmato di test. Nel registro di avvio restano 14 messaggi generici `Condition failed` prima della suite. Rapporto in `Saved/108/test-finale.txt`.

`Tools/demo.ps1 -Verifica -Ingresso -Profilo Epic` su `L_Bivio` ha verificato l’apertura delle due ante, il passaggio in atrio, il rientro e la richiusura, oltre al percorso fra portone, ingresso e bivio nei due sensi. Le due foto degli angoli mostrano il taglio luminoso continuo sotto le isole anche nelle zone più in ombra. Dall’atrio il fregio a ventaglio resta visibile sopra l’intradosso.

Le due foto del foyer prese dalla partita e le 53 della visita sono in `Saved/108/Foyer/index.html`. Le immagini da 51 a 55 mostrano la nuova cornice. Confronto della stessa vista con il 107 in `Saved/108/Foyer/confronto.html`. L’archivio verificato `Saved/108/VoxShow-foyer-108.zip` include anche l’inquadratura precedente. Rilasciato il blocco Git LFS. Inventario invariato, 21 voci completate, nessuna in attesa.
