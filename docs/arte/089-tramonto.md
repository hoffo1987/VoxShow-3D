# 089 · Il trittico del lago

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

[Inventario 07](inventario-ingresso.md) · [Punto di posa](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L160) · [Generatore](../../Modelli/Ingresso/SM_Tramonto.py)

## Fotografie studiate nel browser integrato

- [Paesaggio italiano a intarsio](https://i.etsystatic.com/16077041/r/il/d1f343/6900093212/il_794xN.6900093212_4qt6.jpg). Il colore del legno descrive i piani della conca. Mantenere una zona calma attorno alla luce del cielo e un primo piano quasi nero.
- [Particolare della tarsia](https://i.etsystatic.com/16077041/r/il/e6f3ee/6948067569/il_794xN.6948067569_299z.jpg). Cambiare il verso della fibra fra i singoli ritagli. Acqua lavorata per lungo, profili delle rive spezzati, giunti della cornice a 45°, filetto sottile e contrastato.
- [Tavola e sospensione](https://i.etsystatic.com/16077041/r/il/edc438/6900093204/il_794xN.6900093204_lef9.jpg). Il verso resta rifinito, con il dorso in legno, lo spessore leggibile e l’attacco arretrato. Per le nostre dimensioni ripartire il carico.
- [Smalto e oro, Julie Glassman](https://cdn.shopify.com/s/files/1/0072/1299/0575/files/IMG_2962_large.JPG?v=1541480289). Riprendere il bordo arrotondato che trattiene un riflesso chiaro intorno alla campitura satura, in particolare lungo l’orbita e sulla lanterna.
- [Profilati per quadri, Lion](https://lionpic-cdn.b-cdn.net/products/9293/Z-Bar-Picture-Hangers-01-min.jpg?class=Large) e [montaggio ravvicinato](https://lionpic-cdn.b-cdn.net/products/9293/Aluminium-French-Cleat-Insitu-7498-02.jpg?class=Large). Due labbri contrapposti, appoggio orizzontale, luce per l’inserimento, teste di vite fuori dalla zona d’innesto. Due coppie per tavola e due battute inferiori morbide.

## Concept e vincoli

L’ultima traversata. Dalla sponda del faro il battello del programma *Il traghetto* attraversa la luce che si rompe sull’acqua. All’altra estremità, la piccola stazione del borgo e il campanile. Il sole, i cerchi concentrici e le linee spezzate del riflesso richiamano i solchi del disco. Ritagli originali in rilievo su tre fondi di noce. Cielo argilla, miele e ocra, monti viola, lago verde smaltato, avorio caldo e ottone brunito. Usare i dieci materiali già previsti.

In cm, centri a −67, 0 e 67. Ogni telaio misura 62 × 100, con luce 57 × 95, 5 di aria tra i telai, ingombro complessivo 196 × 100. Fronte verso −Y. Perno a (−683, −308, 176), bordo inferiore a quota 126, muro a Y locale +2. Posa fissa, senza collisioni o animazioni aggiunte. I giunti di parete sporgono fino a +1,57. Rispettare anche le applique ai lati e lo spazio sopra il salotto.

## Criteri di riuscita

- A distanza di seduta si devono distinguere faro, sole, traghetto e borgo. Tagliare lo stesso profilo delle montagne nei tre campi, mantenendo anche la porzione nascosta fra i telai.
- In macro mostrare il taglio dei singoli pezzi, gli smussi, la ringhiera della lanterna, gli oblò, le imposte e le increspature. Nessun riflesso oltre la luce della cornice.
- Fianchi e dorso con battute, giunti in squadra, ordine dei pannelli, viti e tamponi. Verificare la superficie reale degli appoggi a muro, la continuità del carico e le sporgenze anche sotto e di taglio.
- Ripetere su FBX reimportato il controllo di quote, normali, connessioni e materiali. Confrontare i render Cycles di insieme e dettaglio, includendo il rapporto con gli arredi già finiti.

## Costruzione e correzioni

Ogni cornice ha quattro aste tagliate a 45°, con due profili di ottone, una gola scura e un listello avorio. Le venature seguono le aste e cambiano direzione ai tagli del paesaggio. La composizione si sviluppa su fondi di noce. Il disegno prosegue per i 10 cm di distanza fra i due campi figurati di tavole vicine, compresa la larghezza dei due bordi.

Il retro ha sei coppie di profili ad aggancio, 24 viti a taglio per le staffe, sei distanziali torniti col feltro e tre targhette numerate con altre sei viti. Ogni risvolto ha 0,8 mm di gioco. Fra la tavola e il muro rimangono i 2 cm del montaggio.

La prima prova ha evidenziato un riflesso e una lama di vegetazione staccati. Si è misurata l’area di contatto sulle facce piane di ciascuna tessera. Sotto i rilievi a ponte sono stati inseriti tasselli arretrati, con margine per i biselli. Sulla destra un filetto di cipresso sbucava sotto la casa ocra. Ora i filetti retrostanti si fermano entro le facciate, tutte le case hanno lo zoccolo e la base è raccordata alla banchina.

## Riscontro in Blender tramite MCP

| Misura | Sorgente e FBX |
|---|---|
| Costruzione | 77.632 triangoli. Tre gruppi indipendenti di 351, 364 e 553 volumi, tutti collegati fino al muro. Nessun bordo aperto, volume invertito, ripiegamento, triangolo degenere o inserto isolato. |
| Incastro delle staffe | Su ciascuna coppia di profili, due battute orizzontali da 3,52 cm² a Z locali 36,5 e 37,5. Contatto di ogni staffa col muro 32,032 cm², di ogni feltro 3,192 cm². |
| Sporgenze | Le parti più avanzate del paesaggio arrivano a 46,42 mm, sotto il bordo esterno a 47,10 mm. Distanza minima dai giunti verticali del muro 8,04 mm. Restano 10 cm per lato dalle quinte a doghe. |
| Esportazione | Scarto sui vertici 0 mm. Rimangono i dieci materiali, il canale UV e tutti i 76.353 abbinamenti distinti fra vertice, materiale e coordinate UV. |
| Posa con gli FBX 03–05 | Altimetria del bordo inferiore 126 cm. Dal divano restano 38,68 cm in verticale, dal tavolo 102,23 cm lungo l’asse di separazione maggiore, dalla felce 40,78 cm lungo X. |

Il calcolo interseca i triangoli complanari per distinguere una superficie portante dal solo contatto di bordo. Tolleranza di prossimità 0,002 mm. Le misure riguardano il montaggio geometrico della scena. Le venature tinte e la risposta dello smalto sono finiture Cycles per i render. Le geometrie, le UV e i nomi degli slot passano nell’FBX. Materiali in motore e costo della mesh restano da valutare. Nessuna prova UE o in gioco.
