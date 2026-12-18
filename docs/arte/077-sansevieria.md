# 077 · Sansevieria ‘Laurentii’

## Direzione

Usare sempre riferimenti reali prima di modellare e Blender tramite MCP. Dal divano la pianta deve leggersi come una famiglia di rosette. L'asse più alto è arretrato, due ciuffi si aprono ai lati e davanti le foglie più basse lasciano intravedere il terreno. Da vicino si devono distinguere la sezione carnosa del bordo, la pruina, le bande verdi sfrangiate, il callo delle punte mature e la guaina più chiara che affiora dalla terra. Il bordo giallo cambia spessore lungo ciascuna foglia.

## Riferimenti osservati

- [NC State Extension, Dracaena trifasciata](https://plants.ces.ncsu.edu/plants/dracaena-trifasciata/) per portamento eretto, rosette, larghezza e lunghezza delle lamine succulente. [Grow Nature](https://www.grownaturemy.com/product-page/sansevieria-laurentii-snake-plant) per il confronto con l'asta graduata e le altezze diverse nella stessa pianta.
- [Botaniful](https://www.botaniful.ca/product/sansevieria-laurentii-snake-plant-/659) e [Urban Tropicana](https://urbantropicana.co.uk/products/sansevieria-laurentii-snake-plant-19cm-pot) per la pendenza delle foglie esterne e la distribuzione irregolare delle punte.
- [Dettaglio di feey](https://feey.ch/products/grosse-schwiegermutterzunge) e [Mountain Crest Gardens](https://mountaincrestgardens.com/snake-plant-laurentii/) per le chiazze trasversali che si interrompono fra le fibre, le due bande di giallo e le variazioni di lucentezza.
- [Sequenza di crescita e rinvaso](https://note.com/sororo/n/n6e7f53deefac) e [Vivero Bs As](https://www.phylovivero.com.ar/productos/sansevieria-trifasciata/) per il pollone vicino al bordo, piccolo, chiaro e ancora raccolto.
- [Wolf Ceramics](https://wolfceramics.com/products/wolf-planter-with-tray) per il profilo del piatto, [rePotme](https://www.repotme.com/products/snake-plant-imperial-potting-soil-mix) per la miscela. [Scheda di vaso e terra](077-vaso.md).

## Criteri di accettazione

Ciascuna foglia deve essere un volume unico, chiuso dalla base all'apice. La parte sepolta deve restare fissa sotto la quota del terreno anche quando la punta si piega. Verificare su geometria triangolata tutte le radici, i dettagli di ceramica, i grani di terriccio e il contatto fra vaso e piatto. Controllare le foglie a coppie a riposo e ripetere sull'esportazione il conteggio dei pezzi. Confrontare in Cycles con la versione 075 a luce e scala costanti.

## Modello consegnato

La versione 075 aveva tre rosette e 18 foglie. Il 077 ha tre gruppi alti, uno più corto davanti e il pollone vicino al bordo. Le 29 lamine condividono i 18 gruppi di flessione esistenti. La sezione è costruita a partire da un arco, con lo spessore misurato sulla normale locale e le due facce unite anche lungo il margine dorato. I primi 6 cm restano immobili. Dodici zone dell'atlante distinguono le fasce verdi, il bordo, le abrasioni sulle foglie più vecchie e la tinta dei germogli. La ceramica e il suolo hanno un altro atlante. Ognuno comprende tre mappe 2048 × 2048 per tinta, normale e ruvidità.

| Controllo | Esito |
|---|---|
| Ingombro | Altezza 148,67 cm, raggio massimo 34,71 cm |
| Modello in Blender | 179.244 triangoli per le foglie e 103.360 per ceramica e substrato. 282.604 totali |
| Superfici | 1.521 volumi chiusi con orientamento positivo. Nessun bordo aperto, nessuna adiacenza invertita |
| Chioma a riposo | 406 coppie di foglie, nessuna intersezione reciproca o piega che attraversi la stessa foglia |
| Attacchi | Il colletto immobile di ciascuna lamina interseca il suolo. Verificati 174 spostamenti di 23 cm sui sei versi degli assi con i pesi e la torsione di `VoxFoliage.cpp` |
| Controllo sull'FBX | 29 lamine intere, 89.680 vertici nella chioma. La base meno profonda penetra nella terra di 2,26 cm. Verificata anche la quota di ciascuno dei 1.468 elementi del terreno |
| Unreal | `SM_PiantaSansevieria` con `MI_Sansevieria` e `MI_GresSansevieria`. Nanite attivo, 42.390 triangoli di riserva, una collisione del vaso. 2.804 sonde su tutti i 18 gruppi |

La pianta resta in regia negli studi 01 e 07, presso la vetrata negli studi 02 e 08, accanto alla lampada negli studi 04 e 06 e nell'angolo dello studio 05. La combinazione della 03 resta invariata. Nelle pose a riposo restano almeno 26 cm rispetto al paralume e oltre 108 cm fra la chioma e la vetrata. Rimane la quota comune degli arredi a 0,3 cm, 0,15 mm sopra la finitura del parquet. Controlli geometrici e automatici senza partita.

## Fotografie

In Blender tramite MCP, in modalità oggetto, eseguire `Modelli/sansevieria_blender.py` con `runpy.run_path`. Il file autonomo `Saved/077/Sansevieria-Laurentii.blend` contiene le sei immagini dei materiali. Per il confronto lasciare aperta la galleria originale 075. Per il ritratto con gli arredi, tenere aperto anche il set 02 e avviare `Modelli/lettura_botanica.py` dalla scena della Laurentii. Il set ricostruisce le posizioni della sala 06 con fondali e luci fotografiche.
