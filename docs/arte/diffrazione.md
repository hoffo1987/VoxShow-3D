# Il diffusore a blocchi della regia

## Concept e obiettivi

Il quadrato di legno è il contrappunto alle campiture di tessuto dello studio.
Dal leggio deve vedersi un unico rilievo di legni caldi, con ombre decise fra
i gradini. Da un metro si distinguono il cambio di essenza, i piccoli smussi
illuminati e l'inclinazione di alcune facce. A venti centimetri si devono
poter seguire gli anelli nel passaggio dalla testa al lato di ogni tassello.
La sottile linea di ottone segue il telaio di noce. Il colore petrolio
rimane nelle battute interne e nella targhetta di produzione.

## Riferimenti reali

- [Next Generation Acoustics, Sonic Diffuser in noce](https://www.nextgenerationacoustics.com/products/sonic-diffuser-special-walnut-2ft-x-2ft).
  Nella [fotografia di tre quarti](https://www.nextgenerationacoustics.com/cdn/shop/products/Special_Walnut_-_Galaxy_R.jpg?v=1530024539&width=1946)
  le sezioni terminali del legno cambiano da un pezzo all'altro. Riprendere
  l'aspetto dei masselli e l'alternanza dei pieni, conservando il telaio Vox.
- [RPG Skyline W764](https://www.rpgacoustic.com/product/skyline-w764/).
  Prendere a riferimento la costruzione in due direzioni, le finiture
  da mobile e la gamma di essenze, fra cui ciliegio, acero e noce.
  [Artnovion Logan W](https://www.artnovion.com/product-categories/4-diffusion/products/11-logan-w-diffuser)
  per il rapporto tra campo di elementi e bordo del modulo.
- [The Wood Database, Juglans nigra](https://www.wood-database.com/black-walnut/).
  Nella [sezione trasversale](https://www.wood-database.com/wp-content/uploads/juglans-nigra3.jpg)
  i pori cambiano dimensione attraversando le fasce di accrescimento.
  Includere pori, raggi, piccoli nodi e scarti di tinta fra i tagli.
- [Monarch Metal, profili a Z](https://www.monarchmetal.com/products/monarch-z-clips/).
  Usare l'incastro tra due estrusi ribaltati, fissaggi svasati e rigature
  sul piano delle viti, con distanziali sul fondo.

## Vincoli del modello

Sei istanze per studio. Ingombro di riferimento 112 × 112 cm, origine alla
base e fronte verso −Y in Blender. Conservare il volume di collisione e la
sequenza di 15 × 15 elementi del modello della sala. La quota di profondità
deriva dal resto della divisione per 17 di i² + j² + 2i + 6j.
Le facce inclinate occupano i livelli intermedi. Rispetto alla radice della
boiserie laterale restano 6 cm, di cui 4,91 occupati dalla costa dei listelli.

Il disegno e la targhetta sono originali di VoxShow. La geometria ha funzione
visiva nel gioco. Nessuna prestazione acustica è attribuita al dispositivo.

## Taglio e finitura

Ogni tassello ha una sezione di 68,6 mm e un passo di 71 mm. Il raccordo
laterale ha un raggio di 2,05 mm e il bordo di testa è addolcito su 1,49 mm.
La lunghezza massima del pezzo prima del tappo varia fra 24,5 e 168,5 mm.
Per le quote intermedie si asporta materiale su un lato, preservando la
misura maggiore sull'altro. Le ultime due quote hanno una spina tornita in
un'essenza a contrasto. Il lato massimo finito dell'intero diffusore in
profondità è 195,68 mm, compresi tamponi e tappi.

Due atlanti da 4096² raccolgono le teste e le coste. Ogni campione quadrato
ha 256 pixel di lato con un margine per il filtraggio. La costa si sviluppa
in senso antiorario a partire dallo spigolo in alto a destra. Nel calcolo
della fibra la distanza dal taglio tiene conto della pendenza della testa.
Ogni coppia di campioni conserva lo stesso asse del tronco, le stesse
irregolarità delle cerchie e la stessa posizione dei rami. Il seme cambia
per pezzo. Gli elementi trasversali del telaio hanno la vena orizzontale,
i montanti verticale. Le chiavi sono in ottone come il filetto e il marchio.

Due coppie di profili a Z sul dorso si separano per osservare la sede delle
viti. Le distanze dei tamponi si riferiscono alla boiserie laterale. Nella
vista composta il fondale neutro ha un rialzo a scomparsa. La posizione dei
moduli riprende la destra del telo di regia. Rispetto al centro inferiore
del diffusore, le basi dei pannelli sono 8 cm più basse e 7 cm più indietro,
con gli assi spostati a sinistra di 117 e 183 cm. Il fondale e le luci
fotografiche rimangono nella scena Blender.

## Consegna

[Modello, comandi di rigenerazione e controlli](../../compiti/062-diffrazione.md).
In Blender le teste sono numerate per fila e colonna, dal basso a sinistra.
Ogni massello ha il proprio perno al centro della base incollata.
Il campo completo in FBX rimane una sola mesh con una collisione.
