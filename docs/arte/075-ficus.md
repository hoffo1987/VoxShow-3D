# Ficus elastica ‘Burgundy’

Il ficus ha una chioma alta e compatta su tre livelli. Fra i tre apici si vedono la parete e la luce radente dello studio. In una vista dal divano si distinguono i riflessi lunghi delle foglie coriacee e gli astucci rossi delle stipole. A distanza ravvicinata diventano leggibili gli anelli della corteccia, la nervatura sporgente sotto la foglia e le gemme all’ascella dei piccioli.

## Riferimenti reali

- [National Parks Board di Singapore, Ficus elastica](https://www.nparks.gov.sg/FloraFaunaWeb/Flora/2/9/2906). Le foglie crescono a spirale, con apice acuminato e molte nervature laterali sottili. Per il modello ho scelto lamine lunghe da 17 a 29 cm e larghe da 7,4 a 15 cm.
- [NC State Extension, Ficus elastica](https://plants.ces.ncsu.edu/plants/ficus-elastica/). Fotografia della pianta d’appartamento di Margaret Shear e descrizione di margine, costa e rovescio. Ho usato un tronco con due branche, una base fogliare arrotondata e una costa in rilievo soprattutto sotto la lamina.
- [Eureka Farms, Ficus Burgundy Bush](https://eureka-farms.com/products/ficus-burgundy). Il dettaglio del germoglio e del bordo color vino guida il disegno delle stipole terminali e il filetto sul margine.
- [Lively Root, Burgundy Rubber Tree](https://www.livelyroot.com/products/burgundy-rubber-tree). Dalle fotografie ravvicinate derivano il rosso delle coste giovani e il passaggio dal rame al verde scuro nella foglia adulta.

Le fotografie hanno guidato forma e colore. Tutte le superfici sono generate da [ficus.py](../../Modelli/ficus.py) con un atlante da 2048 × 2048 pixel. Tre regioni coprono le età della foglia e una il rovescio più opaco. Le altre quattro descrivono piccioli, stipole, corteccia e cicatrici.

## Quote e controllo della chioma

L’altezza dal pavimento è 173,2 cm, il raggio massimo 46,41 cm. Il tronco e cinque radici affioranti trasmettono al vaso i sei punti da cui sagomare il terriccio. La struttura ha 36 lamine su tre assi e 18 gruppi di flessione, con due foglie per gruppo. Una foglia e il relativo picciolo condividono il peso al ginocchio.

Il controllo geometrico in Python, prima di aggiungere il vaso, conta 148.066 triangoli. Ho verificato la chiusura degli spigoli, il verso dei volumi, l’innesto di tutti i piccioli e la separazione fra le lamine a riposo. I 18 gruppi superano ciascuno 100 posizioni distinte su una griglia da 2 cm. Gli otto campi dell’atlante producono valori finiti per colore, rilievo e ruvidità. Il montaggio e il controllo in Blender fanno parte del [compito 075](../../compiti/075-verde-studi.md).
