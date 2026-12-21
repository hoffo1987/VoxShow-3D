# Palma da salotto · Chamaedorea elegans

La palma lascia filtrare la luce fra le foglioline. Una cima alta e due palchi laterali più bassi spezzano la linea dei pannelli acustici. Il quarto fusto, corto e rivolto verso il davanti, porta il verde fino a circa 55 cm dal pavimento. Sotto le fronde si vedono la terra e gli anelli delle canne. Un piccolo grappolo giallo, vicino al fusto maggiore, riprende il miele del gres.

## Riferimenti reali

- [NC State Extension, scheda botanica e fotografie](https://plants.ces.ncsu.edu/plants/chamaedorea-elegans/). La specie ha un fusto singolo. Per ottenere il cespo da vivaio il modello riunisce quattro individui con quattro colletti nel terriccio. La [fotografia della fronda di Shih-Shiuan Kao](https://s3.amazonaws.com/eit-planttoolbox-prod/media/images/Chamaedorea-elegans--Shih-Shiuan-Kao--CC-BY-SA.jpg) è il riferimento per lo sfalsamento delle pinne.
- [H. J. Quero, *Flora de Veracruz*, Palmae, pagina 44](https://libros.inecol.mx/index.php/FV/catalog/download/399/442/2444?inline=1). Le misure botaniche guidano il diametro delle canne, il passo delle cicatrici, la lunghezza del picciolo e il profilo lanceolato. Gli esemplari più bassi hanno fronde più corte e meno suddivisioni.
- [USDA, Identifying Commonly Cultivated Palms](https://idtools.org/tools/1041/index.cfm?entityID=3199&packageID=1109). La disposizione delle pinne segue il piano della rachide. La costa giallo verde ha un rilievo proprio. La lamina si torce verso l'apice.
- [Plant Circle, esemplare in vaso](https://plantcircle.com/products/chamaedorea-elegans-xl-parlour-palm). La silhouette alterna archi esterni bassi a getti centrali raccolti e di un verde più chiaro.
- [Casa e Jardim, fotografia dell'infiorescenza](https://revistacasaejardim.globo.com/Casa-e-Jardim/Paisagismo/Plantas/noticia/2021/12/chamaedorea-elegans-palmeira-indicada-para-jardins-pequenos.html). Le piccole sfere gialle sono inserite lungo rametti verdi che spuntano fra i piccioli.

## Costruzione e misure

Il generatore [palma.py](../../Modelli/palma.py) disegna 18 fronde con 470 foglioline chiuse e quattro lance in apertura. Il peso di ciascuna fogliolina parte da quello della rachide all'innesto. L'atlante da 2048 × 2048 px distingue quattro tinte della pagina superiore, il rovescio ceroso, le canne, le coste, le guaine, le cicatrici e i fiori. Colore, rilievo e ruvidità sono procedurali.

Alla scala di origine l'apice arriva a 156 cm dal pavimento e il raggio massimo è 55,1 cm. La parte vegetale richiede 143.086 triangoli prima di unire vaso e terra. La verifica numerica sulle lamine a riposo ha controllato la chiusura dei bordi, il verso delle facce e le intersezioni fra le pagine delle pinne. Tutti i 18 gruppi hanno almeno 214 celle distinte di 2 cm sulla chioma alla risoluzione di partenza.
