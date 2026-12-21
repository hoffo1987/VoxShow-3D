# 108 · La cornice continua sul portone

**Prima l’inventario numerato con i totali. Una voce alla volta, foto reali e brief prima di modellare. Sempre Blender MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo alla fine e su richiesta esplicita.**

[Inventario 14 di 21](inventario-ingresso.md) · [Portone e sopraluce](096-portone.md) · [Raccordo dell’arco](107-corona-portale.md) · [Compito](../../compiti/108-corona-portone.md)

## Fotografie osservate nel browser integrato

- [Cinema Romuva a Kaunas](https://media.lrytas.lt/images/2022/04/29/164936823-82a7356b-f473-4d9c-8760-75fa67463575.jpg). Il traverso scuro fra due campi di vetro raccoglie i montanti del telaio. Riprendere la linea di ombra ai lati, lasciando leggibili i riquadri del sopraluce.
- [The Garden Cinema, Muzo](https://www.muzodesign.co.uk/the-garden-cinema). Sul fronte del bancone i bordi metallici riflettono la luce anche lontano dalle lettere. Conservare il cambio di piano agli angoli. Sulla parete di VoxShow il filetto opalino deve continuare fino alle due cornici longitudinali.
- [Optimum Brasses, profilo A280](https://optimumbrasses.co.uk/shop/mouldings-galleries/moulding-a280/). La sezione bombata e il breve passo delle piccole borchie danno continuità al riflesso. Adattare il profilo basso alle spalle del nuovo elemento.
- [The Wood Veneer Hub, dettaglio del noce](https://www.thewoodveneerhub.ca/cdn/shop/files/WVH-Website-Canada_Walnut-11.jpg?v=1742215431&width=352). Fondo scuro fra le canne e variazione di fibra lungo l’asse del legno. Nella traversa usare la vena orizzontale, in continuità con il coprifilo.

## Concept e misure

Nella vista di riferimento `Saved/107/Foyer/04-ingresso.png` la luce laterale finisce nel vuoto visivo sopra le doghe. Riprendere il ritmo dell’arco opposto su una fascia più bassa. Lasciare intatto il marchio sul vetro fumé e centrare sulla sua O una stella fra filetti d’ottone. Collegare l’opalino senza interruzioni a quota 304 cm. Sul retro, inserire un ventaglio di ottone sul verde, visibile alzando lo sguardo dal vestibolo.

- Assi e cerniere del 096. Il grezzo è compreso fra Y 4,55 e 24,55 cm. Verso la sala la fascia occupa l’intera larghezza di 620 cm, fra l’ottone a 302,36 e il soffitto a 316,1. Due risalti scendono sulle spalle fino a quota 296 cm. La profondità rispetto al muro è di 15,9 cm sul noce e 17 sul vetro. Preservare il gioco rispetto ai pannelli longitudinali e alle isole.
- Sul retro il rivestimento deve poggiare sul grezzo e toccare il cielo a quota 310. Non entrare nelle doghe che iniziano a Y 30,55. Conservare il varco utile a 90° di 162,70 cm. Le due ante devono restare libere anche vicino alla chiusura.
- Controllare su sorgente e FBX la continuità di ogni sede, il contatto col soffitto e con i profili, le due facce, gli angoli e il movimento delle ante. Ripetere i controlli in Unreal e in partita. Mostrare la stessa vista del 107 e fotografie dedicate ai raccordi.

## Posa e verifiche in Blender MCP

La [traversa del portone](../../Modelli/Ingresso/SM_Portone.py) copre i 620 cm fra le due pareti della sala. Una stella al centro e due alle estremità interrompono i tre filetti d’ottone. Il taglio luminoso gira sui due angoli a quota 304 cm. Ho accorciato di un centimetro i due profili inferiori d’ottone che entravano di 4 mm nei supporti laterali. Ora restano 6 mm per lato. Il risalto lascia una linea d’ombra di 0,8 mm sopra le doghe.

Dal vestibolo si vedono il ventaglio di 21 raggi e le due stelle a vite. Ho prolungato il bordo del vano di 25 mm verso il vestibolo fra i due fermagli, così il pannello posteriore ha una superficie di appoggio continua anche sopra le ante. Ho adattato al nuovo spessore le due spalle, gli zoccoli e la parte di soffitto sopra il diffusore.

Il [controllo del telaio](../../Modelli/Ingresso/controllo_telaio.py) e la [verifica del vano](../../Modelli/Ingresso/verifica_vano.py) riguardano il sorgente e il rientro FBX. Risultano 746 volumi collegati, 813 contatti compreso lo spigolo comune a pannello e architrave, 97 verifiche delle nuove sedi e 102 inserti con un margine minimo di 0,6597 mm. Le due ante sono state verificate ogni mezzo grado da 0° a 90°. Il minimo calcolato anche fra i campioni è di 2,42426 mm fra le ante. Restano 4,5 mm sotto il traverso, 2,645 mm sopra la soglia e 2,7 mm sopra la pedana. Nel [montaggio](../../Modelli/Ingresso/portale_quinte.py) le 35 coppie controllate danno lo stesso esito su entrambe le versioni.

87.957 vertici, 173.150 triangoli e 11 materiali. Scarto misurato dopo il rientro di 0 mm e coincidenza delle 140.511 combinazioni di vertice, materiale e coordinate UV. Lo [studio](../../Modelli/Ingresso/portone_blender.py) riproduce le viste Cycles tramite Blender MCP con `run([1, 2, 13, 15, 17, 18, 19, 20])`. Scene salvate in `Saved/108/Portone.blend`, rapporti e immagini nella stessa cartella.
