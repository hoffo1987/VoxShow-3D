# 076 · Le coste del gres, il terriccio del ficus

## Brief

Sempre riferimenti reali prima di modellare e Blender tramite MCP. Astra cura il montaggio e il render congiunto del ficus nella scena separata del 076. Dal corridoio si devono distinguere la massa verticale del gres petrolio, la fascia chiara sotto il labbro e un piccolo sole rame e miele all'orizzonte. Da vicino si leggono le impronte del tornio, i solchi, il bordo del piatto e la terra intorno alle radici. Il disegno del tramonto è originale dello studio.

## Riferimenti osservati

- [Anna di Strömshaga, vaso da 25 cm in gres crema](https://www.frokenfraken.se/kruka-anna-25-cm-kramvit-25-x-h23-cm). Riprendere il ritmo verticale del rilievo e il passaggio morbido dalla spalla al labbro.
- [Vaso turchese al tornio con piatto](https://www.etsy.com/listing/1558636445/large-ceramic-planter-turquoise-handmade). Riprendere le striature scure nello smalto e il varco d'ombra fra fondo e sottovaso. [Foto del gres di Hartley Home](https://images.squarespace-cdn.com/content/v1/5abfa6ed75f9ee7f29ef8068/26d00589-c794-4707-b4a9-6b5a854ce45c/IMG_8566.jpeg) per il puntinato disomogeneo della fascia avorio.
- [Soil Ninja, miscela per Ficus](https://www.soil.ninja/products/premium-ficus-soil-mix) e [rePotme, miscela per ficus e albero della gomma](https://www.repotme.com/products/fig-and-ficus-imperial-potting-soil-mix). Terra scura, fibre di cocco, scaglie di pino più chiare e carbone poroso. Nella [foto ravvicinata della miscela da rinvaso](https://www.ebay.co.uk/itm/335005310276) i granuli di perlite sono irregolari, di taglia variabile e parzialmente interrati.

## Profilo e controlli

Il generatore `Modelli/vaso_ficus.py` costruisce 36 coste sulla parete, dal piede in pasta rossa alla fascia con tre tramonti equidistanti. Il fondo ha un foro di drenaggio passante di 21 mm. Il sottovaso poggia sul pavimento e sostiene il piede a 14,9 mm di altezza. Il diametro massimo è di 39,02 cm, la luce del collo è di 34,56 cm e l'orlo sale a 36,11 cm nel punto più alto. Il terriccio si assesta intorno a quota 32,8 cm e risale in prossimità delle radici.

L'atlante `GresFicus` conserva la ripartizione delle UV del 042. Ha una terna dedicata di mappe da 2048 × 2048 pixel. Il deposito dello smalto segue le scanalature e varia di spessore in prossimità dei piccoli crateri d'ossido. La collisione del vaso misura 31 × 31 × 35 cm.

Con i 23 punti di contatto delle sei radici e del colletto, la prova numerica ha contato 107.306 triangoli fra vaso, piatto e substrato. I bordi risultano tutti chiusi e ogni volume ha orientamento positivo. La verifica delle 1.103 inclusioni, dalle scaglie alle fibre, ha trovato almeno un punto sotto la superficie del terreno per ciascuna. Le misure del modello assemblato e i render Blender sono nel collaudo congiunto del 076.
