# 083 · Il banco d’accoglienza

**Prima l’inventario numerato con i totali. Poi un modello alla volta, foto reali e brief prima di modellare, Blender sempre tramite MCP e qualità da primo piano per ogni parte. Unreal e partita soltanto alla fine del foyer su richiesta esplicita, anche dopo l’integrazione.**

## Direzione prima della costruzione

[Voce 01](inventario-ingresso.md), primo incontro con la casa. Un banco di studio con lo stesso ritmo di doghe del foyer, una lastra chiara di graniglia e una piccola insegna smaltata come un indicatore di livello. La cassetta di prova, il registro dei turni e i biglietti raccontano la stessa serata. Petrolio, rosso mattone, avorio, noce oliato e ottone con i bordi più lucidi. Sul retro, archivio in noce con specchiature e cartellini leggibili. Testi italiani scenografici, senza nuovi comandi. Nel 2D i bigliettini sono avvisi di interfaccia e il campanello è un suono. Qui vale la posa statica di [VoxFoyer.cpp](../../Source/VoxShow/Private/Character/VoxFoyer.cpp).

## Fotografie osservate

| Foto | Dettaglio da portare nel modello |
|---|---|
| [Akelarre, Mecanismo](https://www.gooood.cn/restaurante-akelarre-by-mecanismo.htm) · [vista intera](https://oss.gooood.cn/uploads/2020/11/025-Restaurante-Akelarre-by-mecanismo.jpg) | Il piano segue il raggio del mobile. Le fughe proseguono sulla curva. Mantenere lo zoccolo arretrato in ombra. |
| [Parkman Woodworks](https://www.parkmanwoodworks.com/cdn/shop/files/PW12916Large_1080x.jpg?v=1764547462) e [angolo Halo](https://www.modernfurniture.com.au/cdn/shop/files/OakHalocloseup-1000_2024x2024.jpg?v=1712239370) | Vena longitudinale distinta per doga, costa dolce e stretta ombra fra listelli. Risvolto di pietra sporgente, filetto metallico più interno. |
| [Hardwood Artisans](https://hardwoodartisans.com/cdn/shop/products/d4181c080c9031b5cf408a40709f5e1d_2048x.jpg?v=1572531879) e [schedario](https://unsplash.com/photos/close-up-photography-of-brown-wooden-card-catalog-Y3KEBQlB1Zk) | Montanti verticali, traversi e cassetti a vena orizzontale, specchio incassato. Cerniere nei giunti esterni e portaetichette con viti e battuta per la carta. |
| [Registro aperto](https://i.etsystatic.com/9829387/r/il/1c4671/7834703566/il_fullxfull.7834703566_b95k.jpg) e [cucitura e colonne](https://i.etsystatic.com/22543344/r/il/c31376/7289170873/il_fullxfull.7289170873_p5it.jpg) | Centro infossato, fascicoli disuguali, rigatura sottile a due colori. Lasciare qualche riga vuota e variare il gesto delle firme. |
| [Pelikan, particolare del cappuccio](https://www.truphaeinc.com/cdn/shop/files/Pelikan-Classic-M200-Fountain-Pen-Green-Marble-Cap-Top_1080x.jpg?v=1742575757) | La clip nasce sotto la testa lucida e si ripiega. Penna chiusa appoggiata sulle due ghiere, piccolo fregio originale. |
| [Campanello da banco](https://i.ebayimg.com/images/g/hkgAAOSwiiZeY0O1/s-l1200.jpg) | Orlo pieno sopra il vuoto, boccola a gradini e pulsante lavorato. Sotto la cupola lasciare leggibili asta e martelletto. |
| [RTM, apertura frontale](https://www.americanrecorder.com/cdn/shop/files/RTM_Shell_934x700.jpg?v=1744827141), [PS Audio, nastro](https://cdn.shopify.com/s/files/1/0672/2283/1394/files/cassette-closeup-scaled.jpg) e [macro dei mozzi](https://unsplash.com/photos/a-close-up-of-an-old-fashioned-cassette-QXaclUm_dgs) | Labbri del guscio, pattino di feltro, fori, nastro fra guide, mozzi chiari dentati e riferimenti di avanzamento. |
| [Portacarte](https://i.ebayimg.com/images/g/qD0AAeSwAkppaRjx/s-l960.jpg) e [biglietti Magic Lantern](https://i.etsystatic.com/18002127/r/il/d12cb9/3268510741/il_fullxfull.3268510741_iz52.jpg) | Base in noce, arresti in tondino di ottone. Cartoncino crema con numero progressivo, filetto, strappo e tacche passanti sul bordo. |

## Quote e criteri di riuscita

- Conservare l’origine a pavimento, fronte −Y, piano 194 × 73 cm con raggio esterno 23 cm e quota 104 cm. Posizione nella casa (−652, 197, 0) cm, rotazione 180°. Mantenere i due convessi, l’arretramento al piede e il passaggio posteriore.
- Lasciare libera la sede della lampada a (−61, 0, 104) cm locali, compreso il percorso della guaina verso (−52, 26,25) in pianta. Lampada esclusa dall’FBX. Verificare contro la sua geometria.
- Registro aperto di circa 47 × 32 cm, penna di 15 cm, cassetta di circa 10 × 6,4 cm. Tre gruppi di biglietti con taglio stratificato e stampa distinta. La carta si curva al dorso. Stampa, segnalibro e linguette devono seguirla.
- Verificare le due ante e i tre cassetti chiusi, gli attacchi delle cinque prese, i raccordi sotto il piano e l’appoggio a terra. Controllare i contatti e le intersezioni anche sull’FBX triangolato e reimportato.
- Confrontare in Cycles tre quarti a distanza di gioco, lato di servizio, sottosquadro e macro dei singoli accessori con le fotografie. Ripetere i controlli sull’intera famiglia a ogni difetto.


## Risultato in Blender

- 76 doghe curvate con vena longitudinale e due fasce continue. Targa in ottone e smalto. Sei pattini, fondo con botola e targhetta. Dietro, due ante con quattro cerniere, tre cassetti, cinque prese in legno e ottone. Il mobile rimane statico come da montaggio.
- Registro a fascicoli con indice, rigatura, firme e segnalibro. La coperta e l’estremità del nastro toccano la lastra. La penna si regge sulle due ghiere. Campanello con cupola cava, pulsante, molla, fulcro e battente. Portabiglietti a tre schienali, sei archetti e 50 cartoncini in gruppi di 17, 14 e 19. Il primo di ciascun gruppo ha tredici perforazioni.
- L’audiocassetta ha due rasamenti da 0,305 mm fra fondo e mozzi. Dopo il primo riscontro ho arretrato le due spalle dal percorso del nastro e portato a battuta tutti e quattro i divisori del guscio. Il controllo finale trova esattamente cinque contatti per il nastro, due avvolgimenti, due rulli e il feltrino. Si vedono nelle viste tecniche 13 e 15 le parti coperte dai gusci del campanello e della cassetta. Si nascondono solo in una copia per la fotografia.
- Verificati in Blender tramite MCP sorgente ed FBX riletto. 252.806 triangoli, dieci slot materiali, un canale UV e 1.098 volumi chiusi connessi fino ai pattini. Nessun volume invertito o isolato, nessun bordo aperto, triangolo degenere o contatto fra accessori distinti. Verifica delle superfici con tolleranza 0,002 mm. I contatti previsti, gli innesti e le sedi della ferramenta restano nel modello. Scarto massimo sui vertici del banco e dei due convessi di collisione pari a 0 mm.
- Ingombro 194 × 73 × 119,66 cm con i biglietti. Confrontando i convessi con le quote della pianta si ricavano 76,5 cm dietro la cassa al battiscopa e 76,7 cm dietro il bordo alla parete. Fra l’ingombro del piano e il disegno a terra rimangono 11,42 cm in pianta. Controllo geometrico, senza prova del personaggio.
- Sul piano a 104 cm, i due FBX montati insieme hanno 650 vertici della lampada a contatto e zero incroci con gli accessori. Dal piede alla cassetta il campionamento dà circa 12,44 cm. Il passacavo rientra di 7,87 cm dal bordo piano. Test in Unreal e in partita rinviati.

## Riproduzione

In modalità Oggetto della sessione Blender MCP eseguire il [set](../../Modelli/Ingresso/banco_blender.py) con `runpy.run_path`, poi chiamare `run()` dal dizionario restituito. Il set prepara una nuova scena, ricrea le mappe mancanti, esegue il [controllo](../../Modelli/Ingresso/controllo_banco.py), scrive in `Saved/083` e ripristina la scena di partenza. Per le immagini passare a `run` i nomi delle viste di `VIEWS`. Le ultime due richiedono anche `lamp_scene` con il nome del set del 084. Il file `Banco.blend` è autonomo. La composizione dei due oggetti è in `Accoglienza.blend`. Le tinte, i rilievi e le luci dei render sono quelli di studio. Il costo in gioco e la resa in Unreal restano da verificare alla fine del foyer.


## Viste disponibili in Saved/083

| File PNG | Controllo |
|---|---|
| `01-banco`, `02-retro`, `07-maniglia`, `09-doghe`, `10-fondo` | Lato pubblico, servizio, ferramenta, raccordi e sei appoggi |
| `03-registro`, `08-penna` | Curva dei fogli, linguette, clip e ghiere |
| `04-campanello`, `13-battente` | Orlo, finitura, molla e martelletto |
| `05-cassetta`, `15-feltrino` | Guscio, avvolgimenti e percorso del nastro |
| `06-biglietti`, `14-taglio` | Schienali, aste, spessore della carta e perforazioni |
| `16-accoglienza`, `17-appoggio` | Composizione con la lampada e curva del cavo |

La funzione `inspect_export` del set permette di riprendere la mesh di ritorno con gli stessi materiali di studio. Verificate anche le sei viste con prefisso `fbx-` del fronte, del retro, del fondo, del piano dall’alto, della cassetta e della maniglia.
