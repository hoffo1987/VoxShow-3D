# 086 · Tavolino a calice · Voce 04

**Prima l’[inventario numerato con i totali](inventario-ingresso.md). Una voce per sessione,
fotografie e brief prima della modellazione, Blender sempre tramite MCP, qualità da primo piano
per ogni parte. Unreal e partita soltanto alla fine del foyer su richiesta esplicita.**

## Ingombro e vincoli

[DressVoxFoyer](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L151) colloca il tavolino
a (−642, −171, 0) cm, ruotato di −12° rispetto al setto. Nella
[raccolta Blender](../../Modelli/Ingresso/raccolta.py#L95) il centro è quindi a
(−642, 171, 0), con rotazione +12°. Rispetto al divano lo scarto è (+35, −94, 0).
La quota del piano è 47,50 cm, il bordo raggiunge 47,98 cm, l’ingombro massimo in pianta
ha raggio 30,06 cm, il piede resta dentro un cerchio di raggio 19,48 cm.
Mantenere i tre volumi convessi di collisione del tavolino, con vano per i piedi.

Il vecchio disegno del piano cominciava a 25,90 cm dal centro. Per ogni accessorio
misurare il contorno intero contro la corda del primo filetto in ottone. Verificare
l’impronta delle pagine e la curva del biglietto sotto di esse. Controllare anche la
stabilità della matita, la tangenza di coppa e manico del cucchiaino, il raccordo dell’ansa,
il piede della tazza nel piattino e il contatto fra granella, frolla, carta e legno.

## Concept

È rimasto un posto libero al divano. Qualcuno ha segnato la pagina con il tagliando e ha
lasciato il caffè prima di entrare in sala. Il segno distintivo è il passaggio del traghetto
davanti al sole basso, con la scia che si trasforma nell’onda sonora di VoxShow. Il profilo
del calice si ritrova nella tazzina. Riprendere il petrolio e l’ottone della lampada nei
filetti della porcellana. Sul bordo del tavolino sedici losanghe segnano il ritmo dei solchi.

## Studio fotografico

Prima di modellare Astra ha osservato queste foto nel browser integrato della sessione
principale. Le note originali sono in `Saved/086/riscontro.md`.

| Fotografia | Dettagli da riprendere |
|---|---|
| [Tavolino in noce, Chairish](https://www.chairish.com/product/26582388/1960s-vintage-tulip-style-pedestal-side-table-in-walnut-mid-century) | Tenere il disco basso e il collo concavo che si apre verso il sottopiano, con fibra longitudinale sul collo. |
| [Guéridon, 1stDibs](https://www.1stdibs.com/furniture/tables/gueridon/french-walnut-gueridon-brass-gallery-marquetry/id-f_17945982/) | Tasselli a vena alternata, fila di bottoni grandi e piccoli e labbri metallici continui. |
| [Programma del 1951, Etsy](https://www.etsy.com/listing/863493474/henry-fonda-starring-in-mr-roberts) | Grana avorio, testata e riquadri a filetto rosso, puntinati e bordo alzato. Creare un’illustrazione originale per Il traghetto. |
| [Biglietto del 1957, Etsy](https://www.etsy.com/listing/887657565/around-the-world-in-80-days-1957-movie) | Tagliando arancio, stampa a corpi diversi, interruzioni dell’inchiostro e bordo staccabile. |
| [Matita rossa, Freeimages](https://www.freeimages.co.uk/galleries/workplace/office/slides/objectpencil1018.htm) | Esagono laccato con HB oro, nervature assiali e circolari della ghiera e gomma usurata. |
| [Tazzina Minton, Vintage & Antiques](https://vintage-and-antiques.co.uk/products/minton-floral-china-brocade-h5066-coffee-cup-and-saucer-1956) | Petrolio e filetto d’oro, parete quasi diritta, ansa a goccia, anello del piede nella sede chiara. |
| [Cucchiaini dorati, Bontemps](https://www.bontempslocation.com/es/product-page/juliana-6-cuill%C3%A8res-%C3%A0-moka-dor%C3%A9es) | Bordo lucido sulla vasca ovale. Assottigliare il collo, allargare a goccia la coda. |
| [Frollino con confettura, Pastry by Saloni](https://pastrybysaloni.com/jam-filled-butter-cookies-eggless/) | Creste oblique lasciate dalla bocchetta, colorazione irregolare ai bordi e centro lucido. |
| [Tovagliolo, WebstaurantStore](https://www.webstaurantstore.com/images/products/extra_large/37125/2677565.jpg) | Goffratura diagonale, piega sul bordo e veli sfalsati all’angolo. |
| [Crema del caffè, Cafetière](https://www.cafetiere.ch/blog/art-du-latte-techniques-conseils/) | Corona bruna, cuore bianco bordato da archi di latte e superficie granulosa. |

## Criteri prima della costruzione

Conservare il programma di circa 17,5 × 23,6 cm con il suo tagliando, due punti metallici
e le pagine. Sul piano lasciare libera la linea d’ottone attorno a tutti gli accessori.
La luce deve far leggere in primo piano la grafite nella punta, le impronte della ghiera,
lo spessore della porcellana e la differenza di superficie fra crema, pasta e confettura.
Verificare il collo e il sottopiano dal basso, il contatto col pavimento, la coerenza di
ciascun attacco e tutta la circonferenza degli appoggi prima e dopo l’esportazione.
Fotografare il modello intero da entrambi i lati e i particolari con Cycles.

## Costruzione e correzioni

- **Tavolo.** Sul fusto in noce, 18 scanalature finiscono fra due collari. La corona del
  piano ha 32 settori di impiallacciatura con fibra obliqua alternata e 16 losanghe.
  Nella prima vista dall’alto i tasselli chiari si confondevano col piano di rovere.
  Ho usato noce su tutta la fascia e orientato separatamente le coordinate di ogni settore.
  Sotto il piano, otto viti a taglio con rondelle su una piastra. Sotto il piede, un anello
  di feltro e un fondo con l’onda del banco. Ho accorciato tutte e sei le viti inferiori
  dopo aver rilevato che oltrepassavano il coperchio.
- **Programma.** Otto fogli con tagli sfalsati fra copertine da 0,46 e 0,44 mm.
  La grafica è parte della triangolazione della copertina. Ho disegnato caratteri e sagome
  per la stampa a tre inchiostri. Il dorso è rialzato sul bordo della quarta di copertina,
  con due punti metallici. Il tagliando da 0,28 mm scende fra il quarto e il quinto foglio
  e si distende sul legno. Il bordo strappato ha quattordici denti.
- **Espresso.** Tazzina a losanghe con doppio filetto e ansa a sezione ellittica. Il primo
  controllo del volume trovava entrambi i contatti, ma alcuni punti delle sezioni finali
  non entravano nella parete. Ho sagomato entrambe le radici in funzione del profilo reale
  della tazza e raccordato le dieci sezioni adiacenti. La crema ha un cuore a più contorni
  e piccole bolle distribuite a gruppi, come nella fotografia del caffè.
- **Cucchiaino e matita.** La vasca d’ottone si raccorda al manico curvo con inserto
  smaltato. La matita posa su una faccia dell’esagono e sulle creste della ghiera.
  Ho rifatto entrambe le chiusure della laccatura per evitare triangoli ripiegati fra
  vertici allineati. La punta mostra il legno vivo fra grafite e lacca. L’indicazione
  della durezza è in oro. La ghiera ha 36 righe e quattro gole. La prima macro mostrava
  un riflesso duro sulla gomma. Ho separato la finitura opaca della gomma in Cycles dalla
  porcellana e rifatto le viste della matita, del piano, dei due lati e dei mobili insieme.
- **Frollino.** Tre veli di carta con 112 impronte sul bordo. Undici creste oblique sulla
  frolla, centro di confettura e 51 cristalli di zucchero. Un raggio proiettato sul
  biscotto determina la quota di ogni cristallo. Le misure sul ritorno verificano
  separatamente che ogni granello tocchi la superficie.

## Risultati in Blender tramite MCP

| Misura | Sorgente | FBX reimportato |
|---|---:|---:|
| Vertici | 77.226 | 77.226 |
| Triangoli della mesh visibile | 153.372 | 153.372 |
| Materiali di esportazione | 11 | 11 |
| Volumi chiusi con orientamento positivo | 271 | 271 |
| Contatti previsti e trovati | 282 | 282 |
| Contatti imprevisti e ripiegamenti | 0 | 0 |
| Vertici del feltro a quota pavimento | 288 | 288 |
| Convessi di collisione | 3 | 3 |
| Scarto massimo sulle posizioni, inclusi i convessi | — | 0 mm |

Per ogni gruppo si confrontano tutti i vertici col cerchio inscritto nel primo filetto.
Il raggio di riferimento è quindi l’apotema del poligono a 256 lati. Il margine riportato
è prudenziale e comprende le parti alte, dal manico della tazza alla gomma della matita.

| Gruppo | Margine dal filetto | Appoggio |
|---|---:|---|
| Programma | 32,76 mm | 20 vertici sulla tavola |
| Tagliando | 65,50 mm | 100 vertici sulla tavola |
| Tazzina, espresso e piattino | 36,33 mm | 288 vertici sulla tavola, 384 sulla sede della tazzina |
| Cucchiaino | 17,07 mm | 72 vertici alla vasca, 2 all’estremità del manico |
| Matita | 68,97 mm | 52 vertici sul fusto, 8 sulla ghiera |
| Tovagliolo | 36,53 mm | 20 vertici per velo |
| Frollino e confettura | 55,03 mm | 176 vertici sull’ultimo velo |

La verifica verticale di ciascun appoggio usa i triangoli della superficie di riferimento.
Il piede della tazza ha **4,78 mm** di gioco nella sede. Anche l’ansa rimane entro il
piattino, con **4,66 mm** liberi in pianta. La crema si ferma **7,98 mm** sotto il bordo.
La frolla resta almeno **2,43 mm** all’interno della cornice del tovagliolo. La sigla HB
lascia **0,32 mm** sul piano della matita. Le sei battute concentriche fra piede, stelo e
piano si impegnano da **0,20 a 0,30 mm**. Controllati anche i 32 bottoni della fascia,
le due serie di viti e i margini di tutti gli otto fogli.

Proiettando i contorni convessi su 360 direzioni ho controllato anche le 19 coppie
indipendenti di accessori. La più vicina è piattino e cucchiaino, separati in pianta
da almeno **10,88 mm**. Fra piattino e programma restano almeno **16,80 mm**.
Le radici dell’ansa lasciano **2,54 mm** fino al lato interno della tazza. La cornice
goffrata del tovagliolo ha **1,70 mm** di margine. Risultati coincidenti sulle due mesh.

## File e riproduzione

- [Costruzione](../../Modelli/Ingresso/SM_TavoloLettura.py) e [controlli e fotografia](../../Modelli/tavolo_lettura_blender.py).
- In `Saved/086/` si trovano `Tavolino.blend`, `SM_TavoloLettura.fbx` e `misure.json`.
- `perimeter_report(nome, verifiche["scena_fbx"])` confronta entrambe le mesh anche dopo
  l’assegnazione dei materiali fotografici. Scrive `Saved/086/perimetri.json`.
- Da Blender tramite MCP usare `runpy.run_path` sullo script dei controlli, in modalità
  oggetto con i nomi del tavolino e dei suoi tre UCX liberi. Chiamare `prepare(final=True)`
  per generare una scena separata e una seconda per l’FBX di ritorno. Il valore restituito
  contiene il nome della scena e le verifiche. Con il nome ottenuto, `shoot(nome, [1], save=True)`
  registra la prima fotografia e il file Blender della sola scena. Usare le altre camere
  con `shoot(nome, [2,3])` e così via. Per i riscontri sull’esportazione passare il nome
  alla chiave `scena_fbx` e `quick=True`. Ogni chiamata ripristina la scena precedente.
- Le finiture per Cycles sono locali. La triangolazione della stampa e i filetti fanno parte
  dell’FBX, mentre luci, sfondo, resa del legno e grana fotografica dei materiali sono
  specifici della scena di presentazione. La gomma e la ceramica condividono ancora lo
  slot chiaro nell’FBX. Il costo in gioco resta da misurare.

## Camere Cycles

| File in `Saved/086/` | Particolari |
|---|---|
| `01-tavolino.png`, `02-retro.png` | Viste intere dai lati opposti |
| `03-piano.png` | Distribuzione degli oggetti entro l’intarsio |
| `04-traghetto.png`, `07-tagliando.png`, `16-rilegatura.png` | Stampa, carta, curva del tagliando e punto metallico |
| `05-espresso.png`, `14-crema.png` | Attacchi dell’ansa, piattino e crema |
| `06-frollino.png` | Piega della carta, rilievi della frolla, granella e confettura |
| `08-matita.png`, `13-ghiera.png`, `15-punta.png` | Lacca, gomma, grafite e taglio del legno |
| `09-cucchiaino.png` | Vasca, raccordo e inserto terminale |
| `10-fondo.png`, `11-sottopiano.png`, `12-calice.png` | Feltro e fondo, piastra avvitata, fusto e collari |

Confrontate anche le viste Cycles 01, 02, 03, 07, 10, 11 e 14 sul ritorno FBX.
Questi sette file ridotti hanno il prefisso `fbx-`.

## Accostamento al divano

Lo [script di riscontro](../../Modelli/lettura_blender.py) lavora sulle due riletture
FBX conservate nella stessa sessione. In Blender tramite MCP, dopo i controlli 085 e 086,
`assemble(nome_scena_divano)` duplica i due arredi e i sette convessi in una nuova scena.
Usare il nome restituito alla chiave `scena` con `shoot(nome, [13,14], save=True)` del
[set del divano](../../Modelli/salotto_blender.py).

La posizione viene da [VoxFoyer.cpp](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L151).
La separazione minima lungo Y è 26,47 cm fra gli arredi e 27,33 cm fra i loro convessi.
Il campione di vertici sulle superfici opposte misura 28,20 cm in 3D. Nessun incrocio.
I 240 vertici dei sei feltrini e i 288 dell’anello poggiano sul pavimento a quota zero.
Il piede del tavolino si ferma 2,44 cm prima del seminato e la sua impronta in feltro
resta a 4 cm dalla fascia rialzata.

In `Saved/085` sono disponibili `salotto-calice.json`, `Lettura.blend`, `13-lettura.png`,
`14-distanze.png` e la galleria autonoma `Lettura.html` con 30 viste. Nessuna integrazione
in Unreal e nessuna prova in gioco. Segue la felce, voce 05, in un compito distinto.
