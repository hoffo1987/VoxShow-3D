# 042 · La strelitzia dello studio

Primo modello del lavoro di rifinitura, nella [stanza di doppiaggio](direzione.md#stanza-di-doppiaggio).
La chioma, il vaso, il sottovaso e il terriccio si valutano come un oggetto unico.

## Idea

Una strelitzia adulta che qualcuno si prende il tempo di curare dopo le registrazioni.
Ha due fioriture in momenti diversi. Una si protende verso il centro della stanza,
l’altra si sta aprendo. La foglia giovane è ancora avvolta. Su alcune foglie vecchie,
il bordo si è seccato e si è aperto lungo una nervatura. La terra si è assestata dopo
l'annaffiatura. Il vaso porta il piccolo tramonto in rilievo dello studio.

Il primo colore che si deve leggere dalla porta è l’arancio caldo dei sepali. Sotto,
una massa verticale verde con intervalli di luce fra i piccioli. Il blu del nettario
ritorna nello smalto petrolio. La fascia avorio separa il terriccio scuro dall’onda
in basso. Valutare il contrasto nella luce serale della stanza, senza schiarire la scena.

## Riferimenti osservati

Le foto servono a scegliere profili, rapporti e materiali. Geometria e mappe sono
costruite qui. Il motivo del tramonto e la tavolozza sono scelte di VoxShow.

| Fotografia o scheda dal vero | Che cosa cercare nel modello |
|---|---|
| [Strelitzia reginae in casa, foto di un cliente di 123planten](https://www.123planten.nl/media/product_reviews/f/b/fb8e2352-f123-45b5-9a03-b4b327af8e8b.jpeg) | Le lame partono ad altezze diverse. Si deve vedere la stanza fra i piccioli, soprattutto in basso. |
| [Foglia, University of Wisconsin–Madison](https://hort.extension.wisc.edu/files/2015/12/Strelitzia-leaf.jpg) e [portamento, SANBI](https://pza.sanbi.org/strelitzia-reginae) | Ventagli sfalsati, lamina concava e coriacea, costa chiara continua, nervature oblique, dorso più glauco. |
| [Fiore di profilo, FloraFinder](https://florafinder.org/LargePhotos/D3/Strelitzia_reginae-2DB7804A33.jpg) e [anatomia del fiore, Wisconsin](https://hort.extension.wisc.edu/articles/bird-of-paradise-strelitzia-reginae/) | Spata a barchetta con orlo rosso, tre sepali arancio, due petali blu accostati intorno allo stilo e un terzo più corto. Il bocciolo successivo resta arretrato. |
| [Gres turchese, Pottery by Cam](https://www.potterybycam.com.au/product-page/planter-bright-turquoise) | Punti d'ossido, smalto più profondo nelle pieghe, piccole variazioni lungo il giro del tornio. |
| [Vaso e sottovaso, Ceramics by Court](https://ceramicsxcourt.com/products/planter-pots-with-built-in-saucers-05315) | Piede rientrante, argilla esposta, labbro arrotondato, luce fra piede e piatto. |
| [Substrato per strelitzia, Allgood Farm](https://allgoodfarm.co.uk/shop/soil-mixes/bird-of-paradise-soil/) | Fondo bruno fine e opaco, schegge angolose con fibre lunghe, perlite chiara irregolare e filamenti ricurvi. Separare le scale dei granuli. |

## Cosa deve reggere alla distanza di gioco

- **Dalla porta.** Leggere i due fiori, le differenze fra foglie centrali e basse
  e la sagoma del vaso. Le foglie più alte fanno da sfondo alla corolla.
- **A portata di mano.** Seguire con l’occhio la costa dal picciolo alla punta.
  Guardare anche il rovescio e lo spessore dei tagli. Sfiorare la pianta, poi
  lanciarle una rivista. Devono cedere solo i getti interessati e tornare a riposo.
- **A pochi centimetri.** Osservare entrambi i lati del fiore. Il blu esce dalla
  bocca della spata senza perforarne i fianchi o attraversare l’arancio. Le basi
  toccano lo stesso ricettacolo. Lo stilo emerge fra le due ali.
- **Dal basso e dall’alto.** Il bordo del piatto proietta un’ombra, il fregio
  ha uno spessore e la vetrina riflette più dell'argilla nuda. Fra i fusti si
  vedono guaine, grumi e fibre. La quota del terreno varia con la distanza dai
  colletti, scende lungo la parete e rimane sotto il bordo interno.

## Limiti tecnici del modello

Altezza 170 cm alla scala di origine. Vaso alto 36 cm, diametro massimo 39 cm.
Conservare il perno a pavimento, il volume rigido da 31 × 31 × 35 cm, le posizioni
e le scale di scena. La stessa mesh compare anche negli altri punti della casa
che usano `SM_Pianta`. Non occorre risalvare le mappe.

- 15 lamine, una lancia e due fiori. UV0 per la superficie, UV1 e UV2 per i 18
  getti interattivi. La base fino a 36 cm rimane ferma.
- Due materiali e due atlanti da 2048 × 2048 px. Ogni atlante ha una mappa
  colore, una delle normali e una di ruvidità. Solo la chioma calcola la flessione.
- Massimo 310.000 triangoli nella sorgente, riserva richiesta al 15% per
  il profilo leggero e le sonde dei contatti. Controllare il risultato esportato
  in entrambi i profili, compresi gli elementi sottili.

## Metodo per ogni modello successivo

1. Scegliere un solo oggetto. Salvare la vista di gioco iniziale e annotare
   misure, vincoli di interazione, montaggio e parti che si vedono da vicino.
2. Cercare sempre fotografie reali dell'insieme e dei dettagli, incluse le
   superfici secondarie. Registrare per ciascuna la fonte e una decisione visibile.
3. Definire prima della modellazione una sagoma riconoscibile, il materiale
   di ogni parte, un segno d’uso plausibile e il dettaglio che lo lega allo studio.
4. Controllare ogni pezzo dai lati raggiungibili. Risolvere gli incastri nella
   geometria, verificare scala e densità delle texture e guardare i riflessi in movimento.
5. Confrontare prima e dopo dalla stessa camera. Provare il gioco nei due profili
   e verificare collisioni, interazioni e costo. Trasformare i difetti ripetibili
   in controlli automatici. Documentare ciò che resta da provare.

[Consegna, misure e comandi di verifica](../../compiti/042-strelitzia.md)
