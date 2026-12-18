# 078 · Monstera deliciosa

## Direzione

Usare sempre riferimenti reali prima di modellare e Blender tramite MCP. Creare un cespo adulto con tre tralci, una corona superiore sfalsata, foglie basse ancora intere e una nuova foglia arrotolata verde chiaro. Lasciare vedere le articolazioni e il percorso delle radici aeree. Il verde profondo deve staccarsi dal vaso blu inchiostro e dalla luce calda del salotto. A distanza ravvicinata le aperture hanno un bordo continuo, le vene corrono al centro di ogni lobo e la costa si raccorda al picciolo sul rovescio.

## Riferimenti osservati

- [University of Wisconsin–Madison](https://hort.extension.wisc.edu/articles/monstera-deliciosa/) e [NC State Extension](https://plants.ces.ncsu.edu/plants/monstera-deliciosa/) per lo sviluppo dei tralci, le cicatrici fogliari, le radici aeree che si interrano e il passaggio dalla foglia giovanile intera alla foglia fenestrata.
- [Sydney’s Plant Market](https://sydneyplantmarket.com.au/products/monstera) e [Urban Tropicana](https://urbantropicana.co.uk/products/monstera-deliciosa) per l'apertura della chioma in vaso. [Cornell Farm](https://cornellfarms.com/products/monstera-deliciosa-split-leaf-4in) per il disegno dei lobi, il colore dei margini e le aperture vere, irregolari, allungate.
- [Articolazione del picciolo, prima vista](https://commons.wikimedia.org/wiki/File:Monstera_deliciosa_geniculum_01.jpg) e [seconda vista](https://commons.wikimedia.org/wiki/File:Monstera_deliciosa_geniculum_02.jpg) per il tratto corrugato prima della costa e il suo profilo carnoso.
- [Ceramics by Court](https://ceramicsxcourt.com/products/planter-pot-with-built-in-saucer-21067) per le variazioni di smalto e [scheda di vaso e substrato](078-vaso.md) per i dettagli e le fotografie.

## Modello e controlli

Il picciolo si inserisce in una finestra sul dorso. Condivide un anello di 16 vertici con la lamina e si allarga progressivamente sotto la costa. Il nodo sul tralcio è dentro una parte del picciolo con peso di flessione nullo. La continuità fra le due superfici non dipende dal movimento.

| Controllo | Esito |
|---|---|
| Ingombro | Altezza 156,31 cm, raggio massimo 50,13 cm |
| Modello in Blender | 182.984 triangoli di vegetazione, 103.410 per vaso e terra, 286.394 totali |
| Superfici | 951 volumi chiusi con orientamento positivo, tutti collegati fino al piatto. Gli spigoli dell'FBX hanno sempre due facce con verso opposto |
| Foglie | 18 lamine con i loro piccioli. 62 aperture passanti, oltre alle incisioni esterne. Verificate le 153 coppie a riposo |
| Attacchi | 18 inserzioni a peso zero e 108 prove di flessione, con spostamenti di 23 cm sui sei versi degli assi. Pesi e torsione di `VoxFoliage.cpp` |
| Innesti nella terra | Tre tralci e sei radici aeree intersecano il terriccio. Penetrazione minima 2,29 cm misurata sull'FBX. Verificati singolarmente anche i 913 frammenti |
| Unreal | `SM_PiantaMonstera` con `MI_Monstera` e `MI_GresMonstera`. Nanite, 42.958 triangoli di riserva, una collisione del vaso. 3.729 sonde sui 18 gruppi |

Il primo controllo sulla geometria triangolata ha individuato una piega di circa 0,03 mm sul fianco di un lobo della decima foglia. Ridotto il rientro sulle foglie più piccole e verificati di nuovo sia i triangoli Blender sia quelli esportati. Il controllo si ripete in `controlli_botanici.py` a ogni nuova tavola della Monstera.

Le sei pose di `VoxStudioPlants` restano invariate. La Monstera si trova alla lampada degli studi 02 e 08, presso la vetrata negli studi 03 e 06, nell'angolo della sala 04 e nella regia 05. A riposo il margine minimo rispetto al paralume è 30,55 cm e rispetto alla vetrata è 82,28 cm. La quota comune dei vasi rimane 0,3 cm, 0,15 mm sopra la finitura del parquet. Controlli automatici senza partita.

## Fotografie

In Blender tramite MCP, in modalità oggetto, eseguire `Modelli/monstera_blender.py` con `runpy.run_path`. Per il confronto tenere aperta la galleria originale 075. Per il ritratto con gli arredi aprire anche il set 02 ed eseguire `Modelli/lettura_botanica.py` dalla scena della Monstera. Il set usa le posizioni della sala 02 con luci e fondali fotografici.

In `Saved/078` si trovano `Monstera-Deliciosa.blend` con sei mappe incorporate, i render Cycles, `Monstera-foto.zip` e `misure.json`. Le immagini di confronto inquadrano a sinistra la versione 075 e a destra la 078 alla stessa scala.
