# 076 · Ficus elastica ‘Burgundy’

## Direzione

Usare sempre Blender tramite MCP e riferimenti reali prima di modellare. Una specie alla volta, partendo dal ficus sulla sinistra nella tavola 075. Conservare il modello precedente nella scena di confronto.

Accanto alla lampada il ficus deve avere una chioma piena, leggibile per piani. Lasciare piccoli vuoti tra i rami che facciano intravedere il fondo. Il punto più luminoso è la piega di una foglia che si apre. Alla base il motivo del tramonto resta sulla ceramica in scala ridotta. Da vicino si devono distinguere la costa, la curva del picciolo, l'attacco al fusto e il punto in cui ogni radice affonda nel terriccio.

## Riferimenti osservati

- [Promise Supply](https://promisesupply.ca/products/burgundy-rubber-plant-bush-ficus-elastica-12-inch-pot-4-5-foot-tall) e [Melbourne Indoor Plants](https://www.wearemelbourneindoorplants.com.au/product/rubber-plant-burgundy-/174) per la massa a cespuglio, le altezze sfalsate degli apici e la distribuzione irregolare dei palchi inferiori.
- [National Parks Board di Singapore](https://www.nparks.gov.sg/florafaunaweb/flora/2/9/2906) e [NC State Extension](https://plants.ces.ncsu.edu/plants/ficus-elastica/) per la disposizione a spirale, le proporzioni della lamina ellittica, la punta e il rilievo della nervatura centrale.
- [Dettaglio di feey](https://feey.ch/pages/gummibaum) e [QP Seedlings](https://www.qpseedlings.com.au/products/ficus-rubber-tree-burgundy) per le stipole rosse avvolte intorno alla foglia nuova e la differenza di riflesso tra le due facce.
- [Particolare del fusto](https://medium.com/thought-thinkers/is-that-an-aerial-root-or-are-you-just-happy-to-see-me-7ad1917bf452) per le lenticelle e le cicatrici. [Riferimenti di ceramica e substrato](076-vaso.md) per smalto, tornitura, sottovaso e granulometria.

## Costruzione

Quattro assi portanti e 54 foglie contro i tre assi e le 36 foglie del 075. Ogni foglia ha un proprio attacco, un profilo superiore e inferiore, un bordo chiuso e un orientamento scelto per evitare compenetrazioni. I getti passano dal rame al verde scuro con la maturazione. Sugli internodi spogli restano gli anelli delle stipole e le cicatrici dei piccioli. Sei radici emergono dal colletto e guidano il rilievo del suolo.

Il vaso ha 36 coste smaltate, fascia avorio puntinata, piede in pasta rossa, foro di scolo e piatto. Le 1.103 inclusioni del substrato comprendono scaglie di corteccia, perlite, carbone e fibre. Le superfici della pianta e quelle del vaso usano due serie indipendenti da 2048 × 2048 pixel, ciascuna con colore, normale e ruvidità. Le altre specie conservano i loro materiali.

## Riscontro in Blender e in Unreal

| Controllo | Esito |
|---|---|
| Ingombro alla scala di origine | Altezza 170,92 cm, raggio massimo 47,36 cm |
| Mesh chiusa | 301.498 triangoli, di cui 107.306 per vaso, piatto e substrato. Nessun bordo aperto, nessuna adiacenza invertita |
| Intersezioni a riposo | Confronto delle 54 foglie a coppie in Blender e delle lamine con i rami. Nessuna intersezione rilevata |
| Interazione | 18 gruppi di flessione, 4.241 sonde rilevate in UE, collisione unica di 31 × 31 × 35 cm |
| Importazione | `SM_PiantaFicus`, Nanite attivo, 45.224 triangoli di riserva, `MI_Ficus` e `MI_GresFicus` agganciati |
| Posizioni esistenti | Vetrata 01 e 07, regia 02 e 06, angolo 03 e 08, lampada 05. La 04 mantiene la sua combinazione senza ficus |

Le misure sull'esportazione nelle pose del gioco lasciano circa 85 cm fra chioma a riposo e vetrata nel punto più stretto, oltre 109 cm considerando il solo ingombro solido. Nello studio 05 restano più di 31 cm fra chioma e paralume alla sua altezza. Verifiche geometriche e automatiche senza avviare una partita.

## Ripresa degli innesti

Nella macro del getto una lamina sembrava staccata. Il vecchio picciolo si inseriva per 2 mm in un guscio separato. Per la nuova base ovale e il passaggio alla nervatura seguire la [foto di QP Seedlings](https://www.qpseedlings.com.au/products/ficus-rubber-tree-burgundy) e il [dettaglio delle foglie nuove](https://plantehjelp.ceeia.net/2015/01/gummifiken.html). Ogni picciolo e la sua foglia ora condividono 42 vertici. I due apici fogliari principali si aprono ai lati della guaina rossa. La piega conserva il proprio spessore anche dopo la triangolazione.

Il controllo in Blender via MCP richiede il contatto fra ciascun picciolo e il suo ramo e verifica anche le 46 gemme. Le gemme e le nove cicatrici seguono l'inclinazione del legno. Per ogni foglia provare in più la flessione di 23 cm sui sei versi degli assi con i pesi del materiale. In tutte le 324 pose di prova il picciolo resta a contatto con il ramo. Il controllo sull'FBX ha confermato che ciascuna delle 54 foglie forma un unico pezzo con il picciolo.

Sulla mesh triangolata 1.248 volumi risultano collegati al sottovaso tramite superfici in contatto. Gli altri tre sono granuli interni al terriccio. Verificati anche i sei contrafforti radicali, le quattro ramificazioni delle radici, il foro e i rilievi della ceramica. Il vaso appoggia sul piatto a 1,49 cm. Il piatto parte da quota zero locale. Nella stanza si conserva la posa comune degli arredi a 0,3 cm, 0,15 mm sopra la finitura del [parquet](parquet-studio.md), come previsto dalla prova sulle piante.

## Fotografie

In Blender via MCP, in modalità oggetto, eseguire con `runpy.run_path` il file `Modelli/ficus_blender.py`. La scena è separata e le texture sono incorporate nella copia `Saved/076/Ficus-Burgundy.blend`. La galleria 075 originale aperta nella stessa sessione consente il prima e dopo sotto le stesse luci. Con il set di lettura 02 aperto, `Modelli/ficus_lettura_blender.py` ricostruisce anche l'angolo 05 alle quote della stanza, con fondali e luci da studio. Le immagini sono render Cycles.
