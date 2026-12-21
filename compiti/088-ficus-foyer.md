# 088 · Ficus elastica del foyer

**Prima l’inventario numerato con i totali. Una voce per sessione, fotografie vere e brief prima di costruire, Blender sempre tramite MCP, anche per le varianti e i controlli. Qualità da primo piano per tutte le parti. Unreal e partita soltanto a foyer finito su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/088-ficus-foyer` da `6c7ea84` · voce 06 dell’[inventario](../docs/arte/inventario-ingresso.md).

## Domande

Risolta la consultazione delle dieci foto nel browser integrato. Riscontri in
`Saved/088/riscontro.md` e nel [brief](../docs/arte/088-ficus-foyer.md).

## Perimetro e verifiche previste

- [Pianta del foyer](../Modelli/Ingresso/SM_Ficus.py) con giara, sostegno, suolo e apparato radicale.
  Una sola istanza, statica, distinta dal Ficus degli studi. Non intervenire su `SM_PiantaFicus`.
- [Montaggio](../Source/VoxShow/Private/Character/VoxFoyer.cpp) a (−962, +244, 0) cm, imbardata
  +148°. Nell’anteprima Blender rispetto all’origine del foyer diventano (−962, −244, 0) e −148°.
  Il seminato finisce a 149,08 cm dall’asse longitudinale. Il piede poggia a quota zero.
- Conservare il perno e il convesso a 18 lati fino a quota 49 cm. Verificare su sorgente e
  FBX tutti i profili, il percorso dal pavimento alle stipole, le radici, la copertura del
  terriccio, i margini delle losanghe, lo spessore dei bordi e la distanza da parete, quinte,
  pannello musicale e passaggio. Per i piccioli controllare sia l’innesto nel ramo sia la
  continuità con la foglia.
- Separare le scene 088 per fonte, FBX e varianti. Ripristinare la scena attiva a ogni chiamata MCP.
  Foto Cycles frontale, posteriore, inferiori e di dettaglio in `Saved/088`.

## Modello verificato alla fonte e dopo la reimportazione

Nella scena MCP `088 · Ficus del foyer` ci sono 48 foglie distribuite su quattro palchi e
48 tessere a smalto. Il controllo finale della sorgente trova 1.581 volumi chiusi con
1.641 contatti, 320.912 triangoli e nessuna parte isolata. Altezza 181,299 cm.
I dettagli delle misure sono in `Saved/088/sorgente.json`.

Reimportato `Saved/088/SM_Ficus.fbx` nella scena `088 · Rilettura FBX.001`.
Scarto massimo sui vertici 0 mm compreso il convesso, UV coincidenti, stesso resoconto di
misura su sorgente e ritorno in `Saved/088/misure.json`.

## Consegna

`Saved/088/Ficus.blend` contiene la scena autonoma con le mappe incluse. Pronte le viste
Cycles da 01 a 15, con due viste 17 e 18 del set condiviso in `Saved/088/Insieme.blend`.
[Galleria e procedura](../docs/arte/088-ficus-foyer.md). Per la chat sono particolarmente
leggibili 01, 02, 04, 06, 07, 10 e 14. Concluse anche le otto viste di controllo
dell’FBX, con prefisso `fbx-` e numeri 01, 02, 04, 06, 07, 08, 10 e 15.
Verificati il contenuto del file Blender e il ripristino della scena precedente.
Voce 06 completata in Blender. Nessuna integrazione in UE e nessuna partita.
