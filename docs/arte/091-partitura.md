# 091 · Le due battute della sala

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

[Inventario 09](inventario-ingresso.md) · [Sorgente](../../Modelli/Ingresso/SM_Partitura.py) · [Posa](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L177)

## Fotografie viste nel browser integrato

- [Pentagramma alla parete, Black Country Metalworks](https://www.blackcountrymetalworks.co.uk/musical-notes-steel-wall-art.htm). Da lontano si leggono per primi la chiave e il gruppo delle note. Conservare generoso spazio fra i segni e il bordo.
- [Ferro e ottone, Portland Revibe](https://portlandrevibe.com/products/music-note-wall-hook-vintage-brass-and-cast-iron). [Vista inclinata](https://portlandrevibe.com/cdn/shop/files/27D51FEA-5D15-4AB9-8DF9-4B0208FD81F2_1100x.jpg?v=1705442588) e [profilo](https://portlandrevibe.com/cdn/shop/files/90301582-A9B4-4B64-9155-93D901802BE9_1100x.jpg?v=1705442588). Linee arretrate, aste a nastro e riflesso sulle coste che rende leggibile l’ottone in controluce.
- [Spilla musicale, Hers and His Treasures](https://www.hersandhistreasures.com/products/treble-clef-and-rhinestone-musical-notes-brooch-pin). Nella [macro](https://www.hersandhistreasures.com/cdn/shop/products/IMG_7045.jpg?v=1750266222&width=2400) la chiave alterna tratti sottili e larghi e si chiude con un castone. Riprenderlo in smalto verde, come i mozzi dell’onda.
- [Occhiello con rondella, Perfect Fit](https://perfectfit.com/products/brass-rolled-rim-grommet-with-spur-washer). Nel [dettaglio delle due metà](https://perfectfit.com/cdn/shop/files/0-S.jpg?v=1710951422&width=1946) il bordo si arrotola e ritorna nel foro. Applicarlo alle 26 bocche ricavate nei blocchetti in legno.
- [Incastro di sospensione Lion](https://lionpic-cdn.b-cdn.net/products/9293/Aluminium-French-Cleat-Insitu-7498-02.jpg?class=Large). Labbri sfalsati su due battute, testa di vite accessibile oltre il risvolto. Dosare lo sbalzo con tamponi sul bordo inferiore.

## Concept, misure e materiali

Dalla voce rappresentata nell’onda si passa alla musica scritta. La stessa cornice di noce con filetto d’ottone e il feltro petrolio incorniciano due file di tredici risuonatori. Al centro le note si staccano dal rigo come in un piccolo lavoro di oreficeria. Conservare la frase esistente in 3/4. Sol e la in crome, do di due quarti, poi si e re in crome e sol di due quarti. Le minime restano traforate, i gambi e i tratti di unione hanno spessore proprio. Barre iniziale, centrale e doppia chiusura.

In cm, 144 × 96, angoli di raggio 11,6. Origine a (−842, 308, 176), imbardata 180°, fronte locale −Y, muro a Y locale +2. Mantenere il fronte entro 10 cm dall’origine e il profilo dentro la sagoma assegnata. A sinistra 12 cm di vuoto prima dell’onda. Dalla parte del ficus il margine è stretto. Nessuna collisione o animazione aggiunta.

## Criteri di riuscita

- Chiave di sol centrata sulla seconda linea, cinque righe equidistanti con passo di 7 cm, aperture della chiave e delle minime leggibili, cifre sagomate, travi unite ai gambi. Giunzioni nascoste dietro i segni.
- Vena orientata su ciascun blocchetto, campi cuciti e bordi arrotondati. Luce fra metallo e legno dentro i fori e battuta del labbro sul davanti. Nessuna testa o filetto oltre la cornice.
- Quattro impronte sulla parete. Verifica delle battute, dei giunti verticali e delle sporgenze sul modello e sull’FBX reimportato. Posa di gruppo con il ficus, il banco, la lampada e l’onda. Controllo Cycles frontale, di lato, dal basso, sul dorso e in macro.

## Riscontro in Blender e sul ritorno FBX

Il primo 4 aveva triangoli piatti sul tratto orizzontale. La traversa ha ora il proprio profilo senza tratti degeneri. Ho aggiunto un perno nascosto sotto il terminale alto del 3 e orientato la fibra lungo entrambe le traverse. Il ricciolo e il cabochon riprendono il profilo della spilla. Come nella foto degli occhielli, c’è un risvolto continuo fra la battuta e il condotto.

- 570 volumi chiusi, 630 contatti previsti e trovati, 79.270 vertici e 156.660 triangoli. Nessun contatto in più, componente isolato, bordo aperto, triangolo degenere o normale rovesciata. I sette materiali e 134.175 combinazioni di vertice, materiale e UV coincidono dopo il ritorno. Scarto misurato di 0 mm.
- Ho intersecato le impronte triangolate sulle due facce anche dove la testa del perno è interamente nascosta. Minimi di 13,50 mm² per le barre, 17,63 mm² per i segni e 495,88 mm² per le boccole. Il punto più esterno della cucitura è 8,2 mm dentro il bordo del feltro.
- Il pannello misura 144 × 96 × 11,92 cm fino al muro. Le quattro battute dei binari misurano 7,20 cm² ciascuna. A muro arrivano due superfici da 87,12 cm² e due tamponi da 7,92 cm². Almeno 14,3 mm dalle fughe verticali.
- Sulla parete dell’accoglienza la nuova cornice lascia 12 cm dall’onda e 21 cm dal banco lungo X. La chioma del ficus rimane a 1,35 cm lungo X e 20,56 cm lungo Y. Sono distanze conservative fra ingombri assiali, misurate nella posa comune dei cinque modelli in Blender.

[Studio Cycles](../../Modelli/Ingresso/partitura_blender.py) · [Controlli](../../Modelli/Ingresso/controllo_partitura.py). Gli artefatti locali sono in `Saved/091`. I PNG numerati mostrano la mesh reimportata con materiali di studio, anche nelle due viste d’ambiente.
