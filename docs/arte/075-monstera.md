# Monstera deliciosa degli studi

Tre talee occupano il vaso. I piccioli allargano la parte mediana del cespo, mentre le ultime foglie emergono nella fascia alta. La vista principale da −Y lascia in primo piano la grande lamina inclinata verso il tavolino. Il punto più alto è a 144,53 cm dal pavimento e il raggio massimo è 49,67 cm, prima della scala di posa e della flessione.

## Riferimenti botanici e fotografici

- [NC State Extension, Monstera deliciosa](https://plants.ces.ncsu.edu/plants/monstera-deliciosa/). La galleria include pianta in vaso, rovescio e attacco del picciolo. Il modello ha una costa più rilevata sul dorso, un ginocchio breve e scanalato, un profilo a cuore e foglie intere nella fascia bassa.
- [Susan Mahr, University of Wisconsin–Madison](https://hort.extension.wisc.edu/articles/monstera-deliciosa/). Le fotografie della [pianta da interno](https://hort.extension.wisc.edu/files/2015/12/monstera-houseplant.jpg), delle [foglie](https://hort.extension.wisc.edu/files/2015/12/monstera-leaves.jpg) e delle [radici aeree](https://hort.extension.wisc.edu/files/2023/10/Monstera-deliciosa-roots1-683x1024.jpg) guidano la progressione dalle lamine intere alle aperture ovali, le cicatrici basali e le sei radici che scendono dai nodi. Il cespo da interno è privo di infiorescenze.
- [West Coast Gardens, How to Care for Your Monstera Plant](https://www.westcoastgardens.ca/blogs/tips-inspiration/how-to-care-for-monstera-plant). La luce laterale sulle lamine mature orienta la scelta della cera lucida con riflesso spezzato dalle nervature.

## Costruzione

In `Modelli/monstera.py` le venature definiscono sia i lobi sia gli spazi fra loro. Le due superfici sono unite anche sul bordo interno dei 48 fori. Ogni foglia ha il proprio gruppo di flessione, compresi il picciolo e la costa. I nodi e le basi nel terriccio rimangono fermi. Nove punti di contatto permettono al generatore del vaso di modellare la terra attorno ai tre fusti e alle sei radici.

L’atlante da 2048 × 2048 px distingue tre tinte della pagina superiore, il rovescio, i piccioli, il fusto e le radici. I canali di rilievo e ruvidità descrivono rilievi della costa, rete fine, pieghe sul ginocchio e piccole alterazioni dell’orlo. La geometria e le texture sono generate nel progetto.

Nel controllo numerico della chioma risultano 152.060 triangoli prima del vaso, nessun bordo aperto, nessuna faccia di area nulla e nessuna intersezione rilevata fra lamine diverse in posa di riposo. Il controllo usa il generatore con una riproduzione numerica dei tubi di `chiome.py`. Le verifiche di Blender fanno parte del collaudo congiunto del 075.
