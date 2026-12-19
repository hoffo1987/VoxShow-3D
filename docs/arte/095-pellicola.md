# 095 · La bobina del cinema

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

[Inventario 13](inventario-ingresso.md) · [Modello](../../Modelli/Ingresso/SM_Pellicola.py) · [Posa](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L149)

## Fotografie viste nel browser integrato

- [Bobina da proiezione Goldberg in alluminio](https://www.ebay.com/itm/165581409268), [fotografia in dettaglio](https://i.ebayimg.com/images/g/jscAAOSwO5Zi0uUP/s-l1600.webp). Le flange sottili sono distinte, il mozzo ha più battute e la bronzina ha una tacca per l’albero. I rombi con il centro in rilievo occupano la parte piena tra i fori. Riprendere questi particolari conservando le cinque aperture del segnale di VoxShow. Nessuna scritta commerciale.
- [National Film and Sound Archive, identificazione dei formati](https://www.nfsa.gov.au/preservation/technical-preservation-guides/handbook/what-is-film/film-identification). Nella [macro del trascinamento](https://cdn.sanity.io/images/dhoneoxg/production/007d0829df594c5a2cbb2515a75f57e1b58c13ac-394x239.jpg/1.6%20-%20Perforations%20meshed%20with%20sprocket%20teeth.jpg?w=320&h=194&auto=format) i denti attraversano i bordi della pellicola a passo regolare. Trafitti entrambi i lati, angoli raggiati e quattro aperture per lato per fotogramma.
- [Freccia ABI, vista obliqua](https://media.abiinteriors.com/8266KQUL/at/3sfzwf65f6w67csx6n6n4gfq/Arrow_60mm_Angled_BB.png?format=webp&trim=0,0.03,0,0.02&width=1080). Doratura continua sulla costa, con satinatura fine lungo l’asta. La freccia è il riflesso della sua compagna sul lato del ristoro.
- [Montaggio Metal Letters](https://www.metalletters.co.uk/fixings/). Nel dettaglio del montaggio si vede la sede più larga che raccorda il perno al dorso. Riprendere la stessa successione di sede, collo e piede delle insegne 11 e 12.

## Disegno e quote

La bobina è un’insegna fissa. Il suo centro sta a −33 cm nell’asse orizzontale locale. Diametro 118 cm, cinque fori su una circonferenza di raggio 34 cm, freccia verso destra fino a +92 cm. In mappa il perno è a (−2,19, 169, 166) cm, rotazione 90°, scala 0,571. Larghezza prevista 105,06 cm, altezza 67,38 cm, distanziali a 1,9 mm dietro il perno per raggiungere il feltro. Restano 14,68 mm fra punta e bordo. Mantenere la profondità entro 4 cm e l’assenza di collisione.

Ottone satinato, costa brunita, smalto avorio e accenti petrolio come sulla tazzina. Raggi con losanghe e viti a taglio, anelli torniti, asse aperto e bordo ripreso in luce. Una breve sequenza del sole sul lago ricorda il trittico del salotto. Il nastro esce da sotto la flangia, resta ancorato al setto e si incurva senza uscire dalla sagoma in altezza.

## Criteri di riuscita

- La lettura a distanza deve separare la freccia dalla ruota e lasciare visibile il feltro attraverso le cinque finestre e il foro centrale.
- Da vicino verificare i bordi di tutte le forature, il passaggio della coda dietro la bobina, le due estremità del nastro e le impronte di tutti i distanziali. Verificare anche la ghiera, le finiture sui cinque raggi e i piccoli fotogrammi.
- Confrontare sorgente e FBX reimportato per geometria, materiali, UV, contatti e margini. Affiancare gli FBX di marchio e ristoro alle quote di mappa e verificare listelli e fondale. Riprese Cycles in Blender tramite MCP, anche del dorso e in luce radente.

## Costruzione e correzioni

Ho conservato la sagoma a cinque finestre del gioco e separato le due flange con cinque colonnine e il mozzo. Sul fronte ho riportato il motivo a losanga della bobina reale, con smalto color petrolio e ribattini color ambra. Sul dorso ogni apertura ha il proprio rinforzo e le cinque viti della piastra sono in asse con quelle sul fronte. Il dardo ruotato verso il cinema deriva per riflessione da quello del ristoro. Anche sul rovescio le posizioni dei suoi fissaggi sono speculari.

Il primo montaggio presentava interferenze fra le cinque cornici e i due giri di metallo presso il bordo e il mozzo. Un filetto non poggiava sulla corona brunita. Ho separato gli anelli e allargato le superfici piane di appoggio. Ho poi misurato una sporgenza di 0,75 mm della boccola al bordo dell’intaglio. Rivista la svasatura dell’intera sede, ho ricontrollato tutti i riporti sulle due mesh.

## Verifiche in Blender tramite MCP

- **FBX** con 55.408 vertici, 110.480 triangoli e cinque materiali. Scarto geometrico misurato di 0 mm e 85.620 combinazioni di vertice, materiale e UV invariate. Sorgente ed esportazione hanno gli stessi 242 volumi collegati, con 245 contatti, senza intersezioni, ripiegamenti, normali invertite o collegamenti inattesi rilevati.
- **Undici fissaggi** sulla parete, cinque per il disco, due per la coda e quattro per la freccia. La minima impronta anulare sul feltro è 112,23 mm². La testa più vicina a un bordo ha 8,28 mm di margine. Ho proiettato i vertici e le mezzerie degli spigoli di 174 elementi sulle facce che li sostengono. Il margine minimo è 0,34 mm sulle viti del mozzo.
- **Passanti** controllati con raggi attraverso le cinque finestre, il foro dell’albero e la sua tacca. Su ciascuna delle 106 perforazioni del nastro ho provato nove raggi e la presenza di materiale accanto al foro. In vista frontale risultano liberi 76 centri e gli altri 30 passano dietro la flangia.
- **Posa** di 105,06 × 67,38 cm e sporgenza di 3,56 cm dal feltro. Distanze libere di 14,68 mm al bordo del setto, 38,38 mm dal listello ocra, 79,68 mm dal divisorio e 257,35 mm dal marchio. Verificati insieme i tre FBX e i filetti verticali. Tutti gli 84 attacchi raggiungono il fondale. Le due frecce coincidono per riflessione con scarto misurato di 0 mm.

[Studio fotografico](../../Modelli/Ingresso/pellicola_blender.py) · [Controllo](../../Modelli/Ingresso/controllo_pellicola.py) · [Consegna](../../compiti/095-pellicola.md). Le viste Cycles usano gli FBX reimportati e materiali di studio.
