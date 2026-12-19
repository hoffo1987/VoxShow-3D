# 093 · Il marchio sul setto

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

[Inventario 11](inventario-ingresso.md) · [Modello](../../Modelli/Ingresso/SM_VoxShow.py) · [Posa e materiali](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L70)

## Fotografie viste nel browser integrato

- [Lettere in rilievo, dsigns](https://www.dsigns.com/built-up-letters/). Nella [vista del Brandon Hotel](https://www.dsigns.com/wp-content/uploads/2017/05/dsigns-built-up-lettering-gold-brandon-hotel.jpg) i risvolti proseguono dentro le aperture. L’ombra stacca il segno dalla parete. Mantenere leggibili le due O e il vuoto fra i bracci della X.
- [Dettaglio Manor West](https://www.dsigns.com/wp-content/uploads/2017/05/dsigns-channel-lettering-illuminated-led-manorwest.jpg). La faccia si separa dalla costa con un sottile bordo continuo, ben visibile anche sui raccordi concavi. Per VoxShow una costa in ottone spazzolato, un piede brunito e un cappello in resina.
- [Spie per amplificatori, Amplified Parts](https://www.amplifiedparts.com/products/jewel-smooth-style-lamps-bulbs). La lente rubino sporge da un orlo tornito e la ghiera ha rigatura verticale e una sottile separazione scura. Trasferire la lavorazione al punto REC, con zigrinatura geometrica e smalto rosso.
- [Metal Letters, posa sul retro](https://www.metalletters.co.uk/fixings/). Nel fotogramma del montaggio il perno esce dal dorso della lettera con una spalla di diametro maggiore. Riprendere il piede svasato e una seconda sede più stretta. [Sign Trade Supplies](https://signtradesupplies.co.uk/products/brass-sign-locators) dà un riferimento dimensionale per la minuteria.

## Concept e vincoli

Dal corridoio si riconosce il logo classico di VoxShow 2D. Da vicino si scoprono le diverse profondità dell’insegna da studio. Il riferimento è `src/renderer/assets/logo-classico.svg` del progetto 2D, consultato in sola lettura. Disegno centrato su (500,347), passo di 0,23 cm per unità. V e X avorio, O rossa con quattro scassi, punto e quattro tacche, SHOW ambra con S a curva continua, quattro squadrette chiare. Conservare il vuoto attorno ai segni sul tessuto petrolio del setto.

Collocazione relativa (−2,2, 0, 165) cm, rotazione 90°, scala 1,03. Fondale largo 446 e alto 282, con faccia a X −2. I piedini devono recuperare 0,2/1,03 cm verso il muro. Larghezza in posa circa 181,5 cm. La parte più sporgente deve restare entro i 5,25 cm dal feltro. Il sopraluce del portone chiama la stessa funzione di disegno con proporzioni diverse. Tenere separata la finitura del setto e conservare l’uscita della funzione del sopraluce.

## Criteri di riuscita

- Tratti continui e smussi regolari in curva, negli angoli della W e nei quattro intagli della spia. Nessun filo sopra le aperture o oltre il disegno. Lente centrata con riflesso puntuale.
- Distanziatori nascosti dietro il pieno dei tratti, con battute piane alle due estremità. Ogni singola tacca deve raggiungere il setto. Verificare anche sul ritorno FBX i contatti, le normali, i materiali e gli ingombri alle quote del foyer.
- Viste Cycles in asse, di tre quarti, di taglio, dal basso, retro, macro della minuteria e del mirino. Conservare perno, funzione statica e assenza di collisione.

## Risultato e misure

Sono rimasti il disegno delle sette lettere e le tinte della scritta classica. Ho corretto i quattro segmenti esterni della spia riprendendo la forma sottile con terminali tondi del file vettoriale. Al posto di un gruppo di astine che terminava prima del fondale ogni segno ha i suoi piedini. Alla base del punto centrale si vedono la battuta, l’anello con 112 righe in rilievo, la guarnizione e la ghiera della lente.

- **Ingombri in posa** di 181,47 × 100,56 cm. La sporgenza massima di 5,247 cm comprende i 2 mm tra il perno dell’oggetto e il piano del setto.
- **58 appoggi** su 16 segni indipendenti. La più piccola impronta anulare sul muro misura 10,76 mm². Per ogni testa ho ricavato il contorno della faccia posteriore dai triangoli. Misurata la distanza dal bordo più vicino, ho sottratto il raggio della testa. Il margine minimo è 1,16 mm e si trova sulle squadrette.
- **240 volumi e 224 contatti** sia alla costruzione sia al rientro dell’FBX. Nessuna parte isolata, faccia ripiegata, contatto inatteso, normale rovesciata o intersezione rilevata. 59.158 vertici, 117.624 triangoli e sei materiali. Identiche le 94.490 combinazioni di vertice, materiale e UV e scarto geometrico misurato di 0 mm.
- Ho verificato in Blender l’uscita di `lettering(m,corners=False)` contro il sorgente del commit `5461ffb`. Il sopraluce restituisce le stesse coordinate per i 5.330 vertici, le stesse facce e le stesse assegnazioni di superficie.

[Studio fotografico](../../Modelli/Ingresso/marchio_blender.py) · [Controllo](../../Modelli/Ingresso/controllo_marchio.py) · [Consegna](../../compiti/093-marchio.md). Le fotografie Cycles usano l’FBX reimportato e materiali di studio.
