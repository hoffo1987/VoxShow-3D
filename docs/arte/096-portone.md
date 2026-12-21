# 096 · Portone fisso e sopraluce

**Prima l’inventario numerato con i totali. Una voce alla volta, foto e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti e i controlli, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

[Inventario 14](inventario-ingresso.md) · [Telaio](../../Modelli/Ingresso/SM_Portone.py) · [Posa](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L188) · [Battente di riferimento](../../Modelli/Ingresso/SM_AntaIngresso.py)

## Fotografie viste nel browser integrato

- [Cinema Romuva a Kaunas, Lrytas](https://media.lrytas.lt/images/2022/04/29/164936823-82a7356b-f473-4d9c-8760-75fa67463575.jpg). La porta vetrata centrale ha due fianchi stretti, una cornice scura sotto il sopraluce e tre cerniere per lato. Le griglie in metallo lasciano gran parte dei vetri a vista. Riprendo la continuità fra ante e fianchi e l’ombra sottile attorno a ciascuna lastra.
- [Bergersen Arkitekter, ingresso a Trondheim](https://skogen2.fra1.cdn.digitaloceanspaces.com/bergersen/tilbakefort-dor-utgangsdor-eldre-originalt-utseende-handtak-beslag-dormiljo-handelsstandens-hus-naeringsforeningen-i-trondheimsregionen-trondheim.jpg). Il paracolpi ha un bordo netto con una fila di piccole viti. Sotto resta una linea di luce. La venatura è verticale sui montanti e cambia verso sull’architrave.
- [Grasshopper Bespoke, vetro cannettato](https://www.grasshopper-bespoke.com/reeded-glass-insert). Il campione bronzato mostra il filo scuro alla base, fra il fermavetro e le coste. Voglio una lastra con righe continue anche negli angoli arrotondati e una battuta in ombra davanti al legno.
- [Cerniera in ottone satinato, Itfitz](https://www.itfitz.co.uk/cdn/shop/files/hin1433_11sb.jpg?v=1775046428&width=1080). Sul barilotto si distinguono anelli e cappelli arrotondati. Le ali terminano prima delle parti mobili e hanno teste a filo nelle sedi svasate. Riprendo il taglio dei collari, usando il numero e le posizioni dei cardini del gioco.
- [M-D 08763, Jeske](https://shop.jeskehardware.com/MD08763). Coste diritte, vite a raso e raccordo inclinato sui due lati. Adatto il profilo basso alla fuga già disponibile sotto le ante.

## Concept e vincoli

Dal salone si deve leggere una cornice di noce continua. Le canne di vetro opalino sui fianchi sono interrotte dalle tre righe all’altezza delle maniglie e dal ventaglio. Un medaglione brunito riprende la stella delle ante. In alto il marchio in ottone con la O rubino si stacca dal vetro fumé. Sul retro, rivolto al vestibolo, il vano è incorniciato da imbotti ferrati e dalla soglia scanalata. Le spalle e il traverso in muratura nascondono i dorsi dei fianchi e del sopraluce. Le viti e i fissaggi a vista devono restare coerenti da ogni lato.

Conservare origine al centro della soglia, rotazione di posa −90°, luce 204,92 × 221,60 cm, assi dei cardini a X ±102,18 e Y +6,10 cm. Le tre quote sono 29, 111 e 193 cm. Parete a Y 4,55 e vano grezzo di 208 × 222 cm. Le ante attuali ruotano in verso opposto verso il vestibolo. Mantenere perno, collisione e ingombro delle ante e le funzioni che il loro script importa dal telaio. Nessuna modifica alla voce 15.

## Criteri

Nella macro della cerniera Itfitz il metallo dell’ala continua fino al barilotto. Formare le due linguette insieme alla piastra avvitata, con il centro libero per l’anello mobile. Verificare su tutte e sei le cerniere il contatto fra linguette e boccole e la corsa senza interferenze.

Controllare le battute reali tra pannelli, vetri, fregi, medaglioni, viti e profili, compresi i terminali delle scanalature. Verificare appoggi a pavimento, soglia e raccordo con muro, cornicione, imbotte e cardini. Controllare le due ante da 0 a 90 gradi contro la parte fissa, i bordi del passaggio e la mezzeria. Ripetere le verifiche sull’FBX reimportato. Ispezionare i render Cycles di insieme, retro e particolari in Blender attraverso MCP.

## Esito in Blender

Ho seguito i montanti del cinema Romuva, il bordo ribattuto degli zoccoli e le teste ribassate dei cardini. I due fianchi hanno ciascuno 14 coste di vetro, dodici canne in noce, una griglia con ventaglio di undici raggi, un medaglione con otto viti e ventiquattro tacche. Le tre fasce a quota 108, 111 e 114 cm seguono quelle del battente. La lastra fumé del sopraluce ha 74 coste e una sede piana per le lettere. La stella e la spia portano risvolti propri. I dorsi sono piani di appoggio sulla muratura, con fibra longitudinale sui montanti e trasversale in testa.

- **Cerniere.** Al primo controllo l’anello mobile intercettava il nuovo rivestimento interno. Ho arretrato di 2,6 mm la parete del risvolto e introdotto due sedi spianate per ciascuna delle sei cerniere fisse. Nella vista ravvicinata rimanevano 6,8 mm fra le sedi e la piastra avvitata. Ho costruito le due linguette insieme alla piastra per ciascun cardine, lasciando libero l’anello al centro. I due collari sono separati dalla boccola mobile con un gioco assiale nominale di 1,3 mm a ciascuna estremità.
- **Contatti.** Ho corretto un ripiegamento sulle due calotte dei ventagli e controllato le impronte delle viti anche per proiezione delle facce piane. Tutti i 651 volumi risultano collegati, con 715 contatti previsti e 15 superfici di appoggio a pavimento. Nessuna interferenza inattesa, faccia invertita, piega o triangolo degenere rilevati.
- **Inserti.** Ho confrontato la proiezione dei bordi di 102 particolari sui rispettivi supporti. Fra questi ci sono le finiture dei medaglioni, i ventagli e il marchio sul sopraluce. Il margine più piccolo di 0,66 mm è sul marchio. Verifica ripetuta alle dimensioni reali del portone anche dopo la reimportazione.
- **In posa.** Il telaio misura 351,60 × 302,36 cm e il suo ingombro in profondità è di 36,80 cm compreso il risvolto. Verificate le spalle, il traverso, le fodere, la soglia e la pedana alle quote di mappa. Il dorso di ogni fianco poggia su 1,529 m² di spalla. Al di sopra del vano il contatto con l’architrave è di circa 2,622 m².
- **Corsa dei battenti esistenti.** Su sorgente e rientro ho esaminato entrambe le ante in 181 pose ciascuna, da 0° a 90° con passo di 0,5°. Nessuna collisione rilevata nei campioni. Le distanze minime in verticale sono 2,645 mm sopra la soglia, 2,7 mm sopra il livello massimo della pedana e 4,50 mm sotto la testa del vano. Fra le ante il minimo campionato è 2,429 mm. La [verifica analitica](../../Modelli/Ingresso/verifica_vano.py) sulle traiettorie dei vertici, in `Saved/096/vano.json`, dà 2,426 mm a 2,10° di apertura. A 90° il varco utile fra gli ingombri, maniglioni compresi, misura 162,70 cm.
- **FBX.** Il solo telaio mantiene il perno, dieci materiali, 77.811 vertici, 153.238 triangoli e 124.275 combinazioni di vertice, materiale e UV. Scarto geometrico misurato di 0 mm.

[Studio fotografico](../../Modelli/Ingresso/portone_blender.py) · [Verifiche](../../Modelli/Ingresso/controllo_telaio.py) · [Consegna](../../compiti/096-portone.md). Le viste di posa includono il battente esistente a titolo di confronto. L’illuminazione e i materiali Cycles sono di studio. Il render del retro è a telaio isolato, così si vedono anche le superfici normalmente nascoste dal muro.
