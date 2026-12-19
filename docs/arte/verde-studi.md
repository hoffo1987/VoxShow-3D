# 075 · Il verde degli otto studi

## Brief

Usare sempre **Blender tramite MCP** e consultare **riferimenti reali** prima di modellare, anche per le varianti. Annotare le fonti e il dettaglio osservato. Presentare le immagini in Blender. Conservare la scena che l'utente ha aperto.

Il primo colpo d'occhio deve far riconoscere la stanza già sulla soglia. Una chioma larga e traforata lascia passare il controluce. Quella a lame verticali lascia respirare il mobile accanto. In regia serve una pianta più raccolta. A fianco della lampada le foglie prendono la luce calda del paralume senza coprirne la base. Il collegamento visivo fra gli studi è il tramonto in rilievo sulla ceramica.

## Riferimenti e costruzione

- [Ficus elastica ‘Burgundy’](075-ficus.md). Dal [National Parks Board](https://www.nparks.gov.sg/FloraFaunaWeb/Flora/2/9/2906) il portamento a spirale. Dalle [foto della cultivar](https://eureka-farms.com/products/ficus-burgundy) le stipole rosse e il filetto sul margine. Tre assi, 36 lamine e cinque radici affioranti.
- [Monstera deliciosa](075-monstera.md). Le [foto della University of Wisconsin–Madison](https://hort.extension.wisc.edu/articles/monstera-deliciosa/) guidano il passaggio dalle foglie giovanili intere ai tagli nelle foglie mature. Diciotto lamine, 48 fori passanti, sei radici aeree.
- [Chamaedorea elegans](075-palma.md). Dalla [galleria botanica di NC State](https://plants.ces.ncsu.edu/plants/chamaedorea-elegans/) il profilo e il ritmo delle foglioline. Quattro individui nel vaso con fusti anellati, fronde arcuate e infiorescenza gialla.
- **Dracaena trifasciata ‘Laurentii’**. La [scheda di NC State](https://plants.ces.ncsu.edu/plants/dracaena-trifasciata/) guida le rosette e il profilo delle foglie. Dall'[esemplare fotografato da Plantizia](https://plantizia.cz/obchod/sansevieria-trifasciata-laurentii/) riprendere la diversa larghezza dei due bordi gialli e le bande verdi sfrangiate. Tre rosette e 18 foglie carnose a sezione curva, con torsione, fibre verticali ed estremità brunite.
- [Strelitzia e ceramica del 042](strelitzia.md). Sul gres riprendere le variazioni di smalto e i punti di ossido osservati nel [vaso di Pottery by Cam](https://www.potterybycam.com.au/product-page/planter-bright-turquoise). Tenere separati piedi e piatto. Sagomare la terra su ogni nuovo colletto, con corteccia, perlite e fibre.

| Modello con vaso | Altezza in cm | Raggio massimo in cm | Triangoli |
|---|---:|---:|---:|
| Ficus | 173,19 | 46,41 | 273.844 |
| Monstera | 144,53 | 49,66 | 278.972 |
| Palma | 155,98 | 55,05 | 269.114 |
| Sansevieria | 145,25 | 32,74 | 250.224 |

Misure di Blender alla scala di origine. Ogni mesh è chiusa e le facce sono orientate coerentemente. Per ciascuna specie usare le proprie mappe di tinta, normale e ruvidità da 2048 × 2048 pixel. Osservare anche il rovescio delle foglie e i bordi in controluce. Le UV aggiuntive codificano diciotto gruppi mobili. Il sottovaso, la terra e le parti legnose restano fermi. La visita allo studio ricava i punti di contatto dalla geometria di ogni singola pianta.

## Disposizione

Per il gioco corrente seguire il [compito 080](../../compiti/080-verde-in-gioco.md). Ogni studio ora contiene le cinque specie. La tabella seguente documenta la disposizione iniziale del 075.

| Studio | Vetrata | Angolo sala | Regia | Lampada |
|---|---|---|---|---|
| 01 | Ficus | Palma | Sansevieria | Strelitzia |
| 02 | Sansevieria | Strelitzia | Ficus | Monstera |
| 03 | Monstera | Ficus | Strelitzia | Palma |
| 04 | Strelitzia | Monstera | Palma | Sansevieria |
| 05 | Palma | Sansevieria | Monstera | Ficus |
| 06 | Monstera | Palma | Ficus | Sansevieria |
| 07 | Ficus | Strelitzia | Sansevieria | Palma |
| 08 | Sansevieria | Ficus | Strelitzia | Monstera |

La [tabella delle pose](../../Source/VoxShow/Private/Character/VoxStudioPlants.h) è deterministica. La seconda ala segue la riflessione della stanza. Nel 075 fra il davanzale largo 452 cm e la collisione del vaso rimanevano almeno 105 cm, misurati lungo X sui volumi esportati. Le foglie più sporgenti riducevano il varco visivo a 76 cm. Le chiome guardano verso il centro della stanza. Nella 01 resta il fiore accanto alla lampada, nella posa della prova di contatto con la rivista.

Il divano corre parallelo alla parete. Il tavolino avanza di 21 cm verso la seduta e si sposta di 7 cm sul lato, con la tazza, il piattino e le letture solidali alla posa iniziale. La [guida di Crate & Barrel](https://www.crateandbarrel.com/ideas-and-advice/how-to-arrange-furniture) propone circa 46 cm dalla seduta. Qui rimangono circa 56 cm per il passaggio del personaggio. La sedia si allinea alla tastiera e al monitor, con una leggera rotazione verso il banco.

## Riproduzione

Con Blender MCP in una sessione libera dai materiali delle piante, eseguire `Modelli/verde_studi_blender.py` con `runpy.run_path` e `init_globals={"options":["mappe"]}`. La scena iniziale rimane disponibile. In `Saved/075` compaiono le misure, i ritratti, i dettagli, la tavola e il file Blender con le 15 mappe incorporate. Attendere la riga «Fine» di `mcp.log`. Dalla scena delle quattro piante si può poi eseguire `Modelli/angolo_verde_blender.py` con le finiture degli arredi già generate. Le foto di composizione degli studi 02 e 03 usano il parquet, i mobili del gioco e un fondale fotografico.

Per Unreal la conversione automatica del progetto usa gli stessi generatori delle chiome. Il gres condiviso viene generato da `SM_Pianta`. L'importazione delle varianti conserva quel materiale.
