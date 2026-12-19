# 097 · Il battente mobile del cinema

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

[Voce 15](inventario-ingresso.md) · [telaio e cardini fissi](096-portone.md) · [compito](../../compiti/097-anta.md)

## Riferimenti osservati nel browser integrato prima di disegnare

- [Cinema Romuva, porte del foyer](https://media.lrytas.lt/images/2022/04/29/164936823-82a7356b-f473-4d9c-8760-75fa67463575.jpg). Il telaio largo e le ante centrali condividono la stessa quota del vetro. Il metallo sottile sul vetro fa leggere la simmetria da lontano. Nella luce resta molto spazio vuoto.
- [Handelsstandens Hus, Trondheim, Bergersen](https://skogen2.fra1.cdn.digitaloceanspaces.com/bergersen/tilbakefort-dor-utgangsdor-eldre-originalt-utseende-handtak-beslag-dormiljo-handelsstandens-hus-naeringsforeningen-i-trondheimsregionen-trondheim.jpg). Maniglioni scuri appena distanziati, attacchi a più risalti, zoccolo in ottone satinato avvitato ai margini. Conservare una linguetta di legno intorno alla protezione.
- [Lanex 32, vista e profilo](https://www.designerdoorware.com.au/products/lanex-32). Distinguere il collo dalla presa, con rosetta più larga della mensola e spazio per le dita. Realizzare una spianatura sul terminale per la testa del supporto.
- [Cerniera in ottone a cuscinetti, dettaglio](https://www.itfitz.co.uk/cdn/shop/files/hin1433_11sb.jpg?v=1775046428&width=1080). Seguire lo stacco fra barilotto, anellini e ali. I fori sulla piastra lasciano posto alle linguette. Per VoxShow il perno e i due terminali rimangono sul telaio.
- [Grasshopper, campioni di vetro cannettato](https://www.grasshopper-bespoke.com/reeded-glass-insert). Il rilievo si legge grazie al riflesso che cambia in profondità. Usare un vetro opalino petrolio rigato sulle due facce, con battuta scura e fermavetro profilato.

## Concept e vincoli

Dal corridoio due archi più ampi riprendono il ritmo dei fianchi del [portone](../../Modelli/Ingresso/SM_Portone.py). In alto un ventaglio di ottone con un piccolo sole centrale, a mezza altezza tre linee continue da un fianco all’altro. In basso canne di noce a dorso piano fra due listelli, poi una scarpa in ottone spazzolato. Da vicino si devono distinguere le fibre longitudinali della presa, la gola brunita, i filetti, le viti a taglio e i piccoli cambi di raggio. Stessa cura dal vestibolo, in controluce e sotto.

- [VoxFoyer.cpp](../../Source/VoxShow/Private/Character/VoxFoyer.cpp) e [VoxDemoRoom.cpp](../../Source/VoxShow/Private/Character/VoxDemoRoom.cpp) determinano la posa. Una sola `SM_AntaIngresso`, duplicata a specchio, con origine a terra sotto i perni. In cm, assi del telaio X ±102,18 e Y 6,10. Cerniere a Z 29, 111 e 193. Invariato il volume UCX di 101,63 × 5,60 × 220,50.
- Massello da X 0 a 102, spessore 5,6. Da Z 0,65 a 221,15, bordo libero rifilato per la corsa. Luce passante da Z 50 a 211,5, centro X 46 e larghezza 73. Presa in asse a X 92 con interasse di 86 cm e due attacchi per faccia.
- Verificare che ogni parte arrivi ai cardini, che i listelli prendano sulle battute e che nessuna testa di vite esca dalla sede. Misurare i giochi sul perno e alle estremità delle boccole. Esaminare in Cycles anche il taglio laterale e il sottoporta.
- Confrontare geometria, materiali, UV, perno e collisione al ritorno FBX. Provare le due copie da 0° a 90° in Blender contro telaio, soglia, pedana e pareti. Misurare anche il minimo fra gli spigoli durante i primi gradi di apertura.

## Costruzione e correzioni

Ho conservato i cinque materiali del battente. La finestra è un foro nel massello, con guarnizioni su due piani e una singola lastra rigata anche sul retro. I tredici trafori del ventaglio lasciano visibile il vetro. I maniglioni sono torniti per sezioni successive. I quattro bracci terminano su piani fresati nei pomi. Le tre ali mobili sono avvitate solo sul lato del vestibolo, con una linguetta che arriva al manicotto forato.

Il controllo visivo ha suggerito otto scarpette sotto i montanti, che inizialmente prendevano solo sulle tre traverse. La prova dell’impronta ha poi trovato una sporgenza di 0,48 mm agli estremi dei listelli del tamburo. Ho ridotto il raggio della piastra e il bisello su entrambe le facce. Ora ogni listello ha almeno 0,62 mm all’interno del supporto. Nella verifica del maniglione si proietta il piede della mensola sulla spianatura del pomo. Il resto del pomo rimane libero di sporgere come nella presa vera.

## Riscontro in Blender tramite MCP

- 546 volumi raggiungibili da ciascuna delle tre boccole, 578 contatti, 73.292 vertici e 144.624 triangoli. Nessun contatto inatteso o mancante, elemento isolato, incastro, bordo aperto, volume invertito, piega o triangolo degenere. Verificate 245 impronte selezionate sui due lati, comprese rosette, piedini delle viti, applicazioni e piastre.
- Dopo il rientro FBX lo scarto massimo fra i vertici omologhi è 0 mm, anche sugli otto vertici dell’unico UCX. Coincidono gli slot e 118.249 associazioni di vertice, materiale e UV.
- [Generatore](../../Modelli/Ingresso/SM_AntaIngresso.py), [verifiche](../../Modelli/Ingresso/controllo_anta.py) e [studio](../../Modelli/Ingresso/anta_blender.py). In Blender MCP la funzione `run()` dello studio usa le scene elencate in `Saved/096/set.json` del portone, già presenti nella sessione. La prima è il sorgente, la seconda il ritorno FBX. Per rigenerarle da zero eseguire prima `portone_blender.run()` tramite MCP. Le viste isolate usano `pictures(fb, range(1,13))` e quelle montate `pictures(room, range(13,19), MATCH)`.
- In `Saved/097` si trovano `Anta.blend`, `SM_AntaIngresso.fbx`, indice delle scene, JSON con contatti, impronte, quote, corsa ed esportazione, e i PNG Cycles. Nel set montato, fotogramma 1 chiuso e 91 aperto. I materiali di presentazione vengono riassegnati dopo la verifica della mesh. Le luci sono quelle dello studio Blender.

## Prova del movimento

Con entrambe le istanze speculari sul portone 096 ho provato 181 angoli per lato a intervalli di mezzo grado, sia sui due sorgenti sia sui due FBX. Non sono emerse collisioni con la ferramenta fissa, i rivestimenti o le spalle. La distanza minima in mezzeria è calcolata in continuo sui vertici, includendo il massimo della proiezione fra due campioni. Vale 2,42426 mm a 1,976519°. A 90° rimangono 162,70 cm fra le prese. Il bordo passa 2,645 mm sopra la soglia e 2,7 mm sopra le coste della pedana. In alto restano 4,5 mm. Ciascuna boccola ha 1,3 mm sopra e sotto e almeno 0,506 mm di gioco radiale sul perno. Sulla spianatura di ciascun pomo restano circa 2,99 mm oltre l’impronta del braccio.

Nel confronto con le porte del Romuva si leggono le due maniglie affiancate e i bordi in legno. Il ventaglio e la stella riprendono i fianchi del portone di VoxShow. Come nella foto di Trondheim, una fascia di legno separa la protezione inferiore dal pavimento. Le viste 8 e 9 isolano la parte mobile, la 16 mostra l’accoppiamento alla parte fissa. Le viste 17 e 18 controllano la soglia e il bordo sotto il battente.
