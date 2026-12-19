# 092 · Il disco inciso e il ritorno al portone

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

[Inventario 10](inventario-ingresso.md) · [Sorgente](../../Modelli/Ingresso/SM_Solchi.py) · [Posa](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L114) · [Supporti delle frecce](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L138) · [Quinte](../../Modelli/Ingresso/SM_Quinte.py)

## Fotografie viste nel browser integrato

- [LP in macro](https://commons.wikimedia.org/wiki/File%3A12in-LP-Vinyl-Record-Macro-Grooves.jpg). La luce corre in fasce, solchi concentrici molto fini, fasce speculari più scure e larghe tra i brani. Leggera polvere discontinua, nessuna bacchetta sospesa sul disco.
- [Disco incorniciato](https://store.axeheaven.com/products/gold-record-vertical-design-album-tribute-18-x-22-framed-artist-award-12-gold-record). Letto di tessuto nero, corona sottile e continua, etichetta centrale con bordo, riflesso radiale. Riprendere solo proporzioni e finiture senza marchi.
- [Freccia ABI](https://www.abiinteriors.com.au/product/arrow-60mm-brushed-brass/). Un solo tratto in rilievo di ottone con coste e spigoli bisellati, terminali squadrati, testa a 45°. Visibile la satinatura lineare della faccia.
- [Portone Art Déco Perks](https://perksreclaimed.com/products/reclaimed-art-deco-etched-glass-double-doors-with-brass-pulls). Ante accoppiate, filetti dorati che stringono le lastre di vetro e coppia di maniglioni al centro, losanghe a contrasto. Il riferimento per la sagoma resta il portone di VoxShow.
- [Profilo Lion](https://lionpic-cdn.b-cdn.net/products/9293/Aluminium-French-Cleat-Insitu-7498-02.jpg?class=Large). Labbri annidati, vite all’esterno della battuta con aria sotto al risvolto.

## Concept, misure e materiali

Una piccola edizione d’autore del disco da studio, ingrandita al diametro di una scultura da parete. Noce tornito, filo di ottone, fondo di tessuto antracite, superficie quasi nera incisa in fasce, etichetta rosso argilla con segni in ottone e mozzo avorio. Le fasce lisce devono spezzare il riflesso radente come nella macro dell’LP. Faretti e riflessi restano nel set fotografico. Rappresentare i solchi alla scala di un bassorilievo, con una sezione leggibile da vicino.

Sul retro delle spalle del portale il cerchio ritorna come cornice del portone. L’ottone contorna le ante con lastre opaline, maniglioni accoppiati, mostrine e traversi inferiori. Una sola freccia a rilievo per lato con la punta rivolta al varco. Quattro tacche verso Y positivo di Blender, sei sul lato opposto. Conservare le due sottolineature sopra e sotto e l’assenza di testo. Un fondello con attacchi propri sostiene anche tacche, freccia e filetti.

## Quote e vincoli di posa

- Un’unica mesh statica con origine nel centro del seminato a X −784 cm e assi originali. Quote seguenti locali in centimetri Blender. Nessuna nuova collisione o parte mobile.
- Il centro del disco è a (−153, 310, 174) sul muro. Direzione del rilievo −Y. Raggio esterno 51, disco circa 43 ed etichetta 14. Evitare i giunti verticali che arrivano fino a Y 309,57 e le quinte del portone. Verificare anche la distanza dal trittico.
- Le due superfici di appoggio misurano 247 × 153 cm. Centro a (379, ±455, 161), direzione +X, posizione di mappa X −405 cm. Tenere il fondo entro 234 × 142 cm. Centri dei medaglioni a 28 cm verso l’esterno, raggio 53, sommità delle due fasce vicino a quota relativa ±65. Le punte portano verso Y zero. Nessuna parte nel varco o oltre le quinte laterali.

## Criteri di riuscita

Leggere la direzione e la sagoma della porta da entrambe le ali. A distanza ravvicinata distinguere bordi delle tracce, incastri e teste viti, grana del legno, battute delle ghiere, spalle dei maniglioni e le coste dell’ottone. Verificare le tre sospensioni complete dal retro, dal basso e di taglio, le impronte sul muro, gli ingombri di ciascuna sagoma e tutti i contatti previsti. Ripetere sulla geometria FBX reimportata in Blender e confrontare in Cycles con le fotografie.

## Riscontro in Blender e sul ritorno FBX

Ho sostituito i riflessi a bacchetta con quattro campi incisi nella superficie del disco. La differenza fra i campi e gli intervalli lisci si vede in luce radente. Ho aggiunto l’orlo del foro centrale e tenuto fermo il perno nella sede. Sulle quattro ante ho ripreso il ventaglio di [SM_AntaIngresso](../../Modelli/Ingresso/SM_AntaIngresso.py) con dieci luci per arco. La finitura opalina verde lascia leggere le coste in controluce. I maniglioni sono ancorati su piastre in un’interruzione delle scanalature. Le impugnature hanno la fibra lunga. Ogni freccia occupa un unico profilo con spigoli bisellati e controsagoma scura.

| Controllo | Esito |
|---|---|
| Geometria | 483 volumi chiusi, 520 contatti, 142.628 vertici e 283.708 triangoli. Nessuna parte isolata, contatto inatteso, normale rovesciata, triangolo degenere o compenetrazione rilevata. |
| FBX | Un’origine, una mesh, otto materiali. Identiche le 189.623 combinazioni di vertice, materiale e UV. Scarto misurato di 0 mm. |
| Disco | Diametro totale di 102 cm. Quattro fasce di 20, 25, 18 e 17 solchi. Gioco radiale del perno di 1,14 mm. Restano 4,7 mm fra il disco e la ghiera. La sporgenza dalla parete scende a 10,04 cm. |
| Segnali | 234 × 142 cm ciascuno, entro la piastra con 5,5 cm di margine minimo. Dopo la correzione dello spessore sporgono 8,41 cm. Fra i bordi e le quinte rimangono 7 cm. L’apertura utile dista 89 cm. Le due punte sono a Y locale ±352,19 cm, all’altezza di 161 cm. |
| Sospensioni | Sei coppie di staffe con due battute ciascuna. A ogni battuta corrispondono 4,8 cm² sul disco e 9,6 cm² sulle insegne. Le sei impronte di feltro sono di circa 7,97 cm² ciascuna. Il giunto verticale più vicino alla ferramenta del disco dista almeno 14,5 mm. |
| Ingombri | Fra la sagoma del disco e la boiserie restano 40,5 cm. Almeno 51 cm dalla prima applique e 105 cm dal trittico. |

Il controllo incrocia le sezioni triangolate dei profili a Z con l’ingombro delle viti e verifica lo spazio per la corona dell’etichetta sulla spalla piana del vinile. Le scatole di ingombro di questi elementi si sovrappongono per costruzione. I contatti vengono ricontrollati sulla mesh FBX reimportata.

Nella prova di posa ho caricato l’imbotte e le quinte dai rispettivi script, senza modificarle. Ho riportato gli FBX del salotto all’origine comune del seminato. Il confronto dei triangoli di SM_Solchi contro le sei mesh non ha rilevato interferenze. Le viste 19 e 20 usano fondali di studio e le quote della pianta. La 19 è una sezione ortografica per confrontare le direzioni di rientro. La 20 mostra la parete del disco con il trittico.

[Studio Cycles](../../Modelli/Ingresso/solchi_blender.py) · [Controlli](../../Modelli/Ingresso/controllo_solchi.py) · [Compito e riproduzione](../../compiti/092-solchi.md).
