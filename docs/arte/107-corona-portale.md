# 107 · Il fregio sopra il portale

**Inventario numerato e totali prima della costruzione. Una voce alla volta, foto reali e brief prima di modellare. Sempre Blender MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo alla fine e su richiesta esplicita.**

[Voce 17 su 21](inventario-ingresso.md) · [Portale esistente](099-imbotte.md) · [Compito](../../compiti/107-corona-portale.md)

## Fotografie viste nel browser integrato

- [The Garden Cinema, Muzo](https://www.muzodesign.co.uk/the-garden-cinema). Sopra il bancone il bordo illuminato gira l’angolo racchiuso fra sottili profili di metallo. Nella [vista del foyer](https://static.wixstatic.com/media/c5a33f_e76374f76bd14ac2b96cdad6ad70063a~mv2.png/v1/fit/w_470,h_466,q_90,enc_avif,quality_auto/c5a33f_e76374f76bd14ac2b96cdad6ad70063a~mv2.png) la continuità del fondo scuro porta in primo piano la luce del vano. Far proseguire la linea delle pareti sulla traversa, tenendo il secondo filo più sottile di quello dell’arco.
- [Optimum Brasses, profilo A280](https://optimumbrasses.co.uk/shop/mouldings-galleries/moulding-a280/). La sezione poco sporgente concentra la luce sul bordo della modanatura. Riprendere il mezzo tondo e il ritmo delle incisioni nei terminali.
- [The Wood Veneer Hub, dettaglio in noce](https://www.thewoodveneerhub.ca/cdn/shop/files/WVH-Website-Canada_Walnut-11.jpg?v=1742215431&width=352). Il fondo scuro a vista fra le coste e la vena orientata secondo l’asse lungo rendono leggibile il passo. Chiudere le due spalle con coppie di capitelli a coste corte.

## Concept e vincoli

La vista di riferimento è `Saved/106/Foyer/01-foyer.png`. Sostituire il legno piatto e i due listelli sovrapposti al muro con una fascia verde petrolio incorniciata, sottili filetti d’ottone e un sole a ventaglio in asse con la chiave e il marchio. Evitare scritte o un secondo logo. Chiudere il salto di quota con il controsoffitto. Raccordare alla stessa altezza luce, gola e impiallacciatura, fino alle pareti. Sul retro arrestare il fregio prima delle doghe delle insegne.

- Misure in cm. Sulla sala, larghezza 620, quota di battuta 316,1. Al bivio larghezza inferiore a 562,8 e quota 320. Spessore a partire dalle superfici del muro a ±10. Posare un supporto a filo del retro del coprifilo a 10,25 sopra il grezzo a Z 266. Avviare il fregio sopra la curva a Z 273. Riunire le due luci laterali a Z 304, in una profondità di 16 cm sull’asse della cornice.
- Conservare l’apertura 498 × 253 e la soglia. Nessun volume dentro al muro, alle doghe o alle isole. Verificare anche la base, i risvolti e il retro. Controllare i contatti e le superfici di montaggio su sorgente e rientro FBX. Confrontare la vista centrale, le due estremità e il ritorno dal bivio, anche dopo l’importazione.

## Costruzione e controllo della posa

La nuova traversa di [SM_Imbotte](../../Modelli/Ingresso/SM_Imbotte.py) si appoggia sulle due facce del muro. Quella di sala va da spigolo a spigolo e sale a 316,1 cm sotto il rivestimento del soffitto. Sul retro, largo 560 cm e alto 320 cm, le due estremità si fermano a 14 mm dalle doghe delle insegne. Le due campiture verde petrolio hanno ciascuna un sole di 17 raggi, tre filetti per lato, due stelle in castoni bruniti e due capitelli di rovere. I capitelli hanno nove coste in sala e due sul lato bivio.

Dopo il primo controllo ho arretrato rispetto al bordo entrambi gli inserti del sole, che sconfinavano di 0,590 mm. La prima macro ha mostrato le facce piane sul raggio della cornice verde. Sono passato da quattro a venti suddivisioni per quarto di giro sia sul fondo che sul bordo metallico e ho allineato al noce la venatura del profilo orizzontale.

Il [controllo](../../Modelli/Ingresso/controllo_imbotte.py) verifica 34 ingombri esterni, compresi muro, rivestimento del soffitto, doghe, isole e battiscopa. Il taglio luminoso e il labbro scuro proseguono ai due angoli con le stesse sezioni dei profili di sala. Su entrambe le versioni risultano 981 volumi chiusi, 1.018 contatti, 1.002 impronte con scarto massimo 0,000238 mm, nessun distacco o incastro. Restano 1,3 mm fra la parte verticale del coprifilo e il rovere, 10 mm per lato sulla soglia e 1,795 mm di rientro delle viti più vicine al vano.

La mesh è una sola, con 111.012 vertici e 218.108 triangoli. Dopo il rientro FBX lo scarto massimo è 0 mm. Tornano le 174.712 combinazioni di posizione, materiale e UV e i sei materiali. L’FBX e i rapporti sono in `Saved/107`. Per riprodurre le viste Cycles tramite Blender MCP, eseguire `run([1, 2, 15, 16, 17, 18])` nello [studio](../../Modelli/Ingresso/imbotte_blender.py). Le due scene di sorgente e rientro sono in `Imbotte.blend`.
