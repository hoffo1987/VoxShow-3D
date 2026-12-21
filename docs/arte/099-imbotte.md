# 099 · Il portale delle due ali

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

[Inventario 17](inventario-ingresso.md) · [compito](../../compiti/099-imbotte.md) · [pianta](../../Data/pianta.json#L41) · [struttura](../../Tools/genera_mappa.py#L448) · [rivestimenti](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L98)

## Fotografie viste nel browser integrato

- [The Garden Cinema, Londra, Muzo](https://www.muzodesign.co.uk/the-garden-cinema). Nella [foto del foyer](https://static.wixstatic.com/media/c5a33f_e76374f76bd14ac2b96cdad6ad70063a~mv2.png/v1/fit/w_470,h_466,q_90,enc_avif,quality_auto/c5a33f_e76374f76bd14ac2b96cdad6ad70063a~mv2.png) il tratto di luce basta a disegnare la curva a distanza. La striscia si ferma sullo zoccolo. Una lama di ottone si stacca dall'ombra sottile ai lati.
- [Rex di Berkhamsted, proscenio](https://commons.wikimedia.org/wiki/File:Berkhamsted_Rex_proscenium1.jpg). La parte in ombra distingue i piani della cornice e i raggi separano i campi sugli angoli. Riprendere il ritmo dei raccordi in una gola più stretta adatta al foyer, senza caricare tutto il vano di decori.
- [Optimum Brasses, A280, macro della modanatura](https://optimumbrasses.co.uk/shop/mouldings-galleries/moulding-a280/). La luce corre sul mezzo tondo. Cadenza di piccole borchie, parole e segni superflui esclusi. Portare il rilievo sui tratti esterni con una variazione di passo agli angoli.
- [Oliver Knights, Anthony, piastra in ottone anticato](https://oliverknights.com/products/anthony-kick-plate). Bordo a gradino, finitura satinata più scura nei risvolti, viti arretrate dai bordi. Riprendere il rapporto fra cornice sottile e campo pieno, anche sul fianco interno del montante.

## Concept e misure

Un arco ribassato incornicia il marchio e le due frecce dal punto di arrivo. Dal bivio verso l’ingresso deve guidare lo sguardo al portone. Sui due lati riprendo la stella in ottone del battente come chiave, con alette a scalare, listelli in noce e rovere, gola brunita e luce opalina calda. Nei fianchi del passaggio la fibra segue il giro dell’arco. Le scarpe proteggono il piede senza invadere il filetto a pavimento.

- Origine sul pavimento a X −418 cm, rotazione di 90° in mappa. Y locale di Blender negativo verso la sala. Conservare modello unico senza UCX, passaggio di 498 cm e quota centrale di 253 cm. Grezzo largo 520 cm, alto 266 cm, spesso 20 cm. Centri di curvatura a X locale ±211 cm e Z 215 cm, raggio interno 38 cm.
- Le parti esterne devono arrivare prima dei pannelli a ±268,5 cm. Tenere conto della copertura esistente che parte da 266 cm e sporge a ±10,25 cm, dei due profili a 284 e 301 cm e della soglia larga 496 cm. Obiettivo di ingombro entro ±16 cm sulle facce, quota massima 273 cm.
- Verificare spessore dell’imbotte e dei tamponamenti in curva, spazio per le piastre e impronta delle viti, continuità dei diffusori e contatto di ogni modanatura. Controllare anche il dorso e l’intradosso a luce radente. Confrontare sagoma, appoggi, materiali e UV dopo il rientro dell’FBX. Provare le geometrie alla posa reale in Blender con gli elementi vicini e le quinte.

## Costruzione e riscontro

Le due facce hanno la stessa gerarchia di lettura. Dalla sala si vede il profilo luminoso sul legno, come nella foto del Garden Cinema. Di fianco si distinguono losanghe, borchie e raggi come nella cornice del Rex. La luce scorre sui bordi dei listelli e si interrompe nelle gole brunite. Le protezioni riprendono il gradino e le viti arretrate della piastra Anthony. L’intradosso ha coordinate UV sviluppate lungo l’arco per far girare la fibra senza tagli in diagonale.

- Ingombro finito **536,74 × 29,34 × 272,37 cm**. Luce fra i piedritti 498 cm e altezza al centro 253 cm. Undici impronte a pavimento. La fascia interna è scavata di 8,5 mm. Le teste delle viti più vicine al passaggio rientrano di 1,795 mm. Rimangono 10 mm per lato fra soglia e piedritto e 1,3 mm fra coprifilo e pannello di rovere della mappa.
- Ho ricalcolato le estremità dei quattro pennacchi per ogni strato del rilievo e tolto le facce di area nulla sulle ali delle chiavi. I 28 fermagli delle due fasce luminose ora scavalcano il vetro con due piedi ciascuno sul fondo metallico. Il controllo dedicato misura il gioco sui quattro tratti di opalino, sia in verticale sia in orizzontale. Rimangono 1,3 mm sopra il diffusore e 1,88 mm a ogni lato.
- [Controllo](../../Modelli/Ingresso/controllo_imbotte.py) su sorgente e FBX reimportato. **861 volumi chiusi, 896 contatti, 882 impronte di montaggio e 14 riscontri esterni**. Le due piastre interne sono verificate sulla battuta dell’incavo perché il volume d’ingombro dell’arco racchiude anche il vuoto del passaggio. Nessun distacco, contatto inatteso, bordo aperto, triangolo degenere o compenetrazione rilevata.
- Una mesh, 99.392 vertici, 195.348 triangoli. Scarto massimo dopo il ritorno 0 mm. Identici i cinque slot e le 156.768 combinazioni uniche di vertice, materiale e UV. Uniformato lo zero con segno delle UV prima di esportare. La collisione del vano resta quella della mappa.

## Riproduzione

[Modello](../../Modelli/Ingresso/SM_Imbotte.py) e [studio Cycles](../../Modelli/Ingresso/imbotte_blender.py). In Blender tramite MCP, eseguire `run(range(1,15))` dallo studio. Le scene isolate e le quattordici viste si trovano in `Saved/099`, con `Imbotte.blend`, `SM_Imbotte.fbx`, `esportazione.json`, `ponticelli.json` e i rapporti delle sedi e del vano. Le fotografie sono dell’FBX reimportato, con materiali di studio. Nessuna integrazione o prova in Unreal.
