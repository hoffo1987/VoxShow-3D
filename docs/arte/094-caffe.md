# 094 · La tazzina del ristoro

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

[Inventario 12](inventario-ingresso.md) · [Modello](../../Modelli/Ingresso/SM_Caffe.py) · [Posa](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L148)

## Fotografie viste nel browser integrato

- [Asprey, Polka Gold](https://www.asprey.com/en-intl/products/polka-gold-porcelain-espresso-cup-saucer). Nella [vista d’insieme](https://www.asprey.com/cdn/shop/files/Polka_Gold_Espresso_Cup_13cl_1073959_2_bb06e075-b607-4a70-b87e-aa023a7cf110.jpg?v=1795523831&width=713) il piattino ha la tesa bassa, un largo bordo chiaro e due profili sottili. La base della tazzina si restringe prima del piede.
- [Tazza isolata, dettaglio dell’ansa](https://www.asprey.com/cdn/shop/files/Polka_Gold_Espresso_Cup_13cl_1073959_5e17d8d0-33d1-4dcb-947b-02dce42fb473.jpg?v=1795523831&width=713). La linea dorata prosegue dal labbro all’attacco superiore e rientra più gradualmente in basso. Conservare il vuoto del manico sul feltro scuro e la doppia bordatura sotto il labbro.
- [ABI Interiors, freccia in ottone](https://www.abiinteriors.com.au/product/arrow-60mm-brushed-brass/). Il [dettaglio obliquo](https://media.abiinteriors.com/8266KQUL/at/3sfzwf65f6w67csx6n6n4gfq/Arrow_60mm_Angled_BB.png?format=webp&trim=0,0.03,0,0.02&width=1080) fa vedere il ritorno lungo su tutta l’asta e la satinatura lineare sulla punta. Nel foyer il verso è a sinistra.
- [Metal Letters, posa sul retro](https://www.metalletters.co.uk/fixings/). Nel fotogramma del montaggio il perno esce dal dorso della lettera con una spalla di diametro maggiore. Riprendere il piede svasato e una seconda sede più stretta. [Sign Trade Supplies](https://signtradesupplies.co.uk/products/brass-sign-locators) dà un riferimento dimensionale per la minuteria.

## Concept, proporzioni e finiture

Un’insegna in ottone con un rilievo di porcellana color avorio. Da lontano si leggono le stesse tre sagome del ristoro, cioè freccia, tazzina con ansa e piattino. Da vicino si distinguono l’orlo dorato, il caffè scuro, la crema e un piccolo ventaglio che riprende la decorazione del portone. Il piattino rimane separato graficamente dalla tazzina. Ciascuna delle tre sagome ha i propri fissaggi al muro.

Scala 0,571 e rotazione 90°. Perno relativo a (−2,19, −169, 166) cm. Il fondale termina a 223 cm dal centro, ogni profilo resta fra −92 e 92 cm locali, per circa 105 cm di larghezza a parete. I distanziali recuperano 0,19/0,571 cm dietro il perno. Il bordo utile dal lato della punta è di soli 14,68 mm alla scala del gioco. Contenere la profondità complessiva entro 3,5 cm. La tazza è un segnale fisso, privo di collisione.

## Criteri di riuscita

- Verificare anche sul retro la continuità del manico con la sagoma della tazza. Le parti riportate devono rientrare nella faccia che le sostiene. Il profilo del piattino, i bordi dell’orlo, il disegno e la freccia devono resistere alla luce radente.
- Controllare sulle mesh di partenza e di ritorno dall’FBX tutte le impronte sul muro e sul dorso. Verificare anche il verso del segnale e le separazioni dal marchio e dai montanti alle quote di mappa.
- Render Cycles interi, dal basso, retro, macro e posa di insieme. Verifica in Blender tramite MCP. Conservare le scene aperte.

## Risultato e misure

Ho mantenuto il vuoto dell’ansa e il piattino staccato, come nella sagoma di partenza. La fascia dorata segue il profilo del manico, che è un pezzo solo con la tazzina. Sul bordo superiore si vedono l’orlo, il caffè, la crema e undici bollicine. Sotto il doppio filetto si aprono tredici raggi di smalto con un sole color ambra. Ho ridotto la larghezza dello smusso della porcellana dove la curva si ripiegava e ricontrollato tutti i bordi.

- **Ingombri in posa** di 105,06 × 52,53 cm, con sporgenza massima di 3,36 cm dal feltro.
- **15 distanziali** di cui sette per la tazzina, quattro per il piattino e quattro per la freccia. L’impronta più piccola sul muro misura 160,76 mm². La testa più vicina al bordo del dorso conserva un margine di 8,83 mm.
- Ho proiettato i vertici e le mezzerie degli spigoli di **52 dettagli applicati** sulla faccia sottostante e misurato la distanza dai contorni esterni e dai fori. Il minimo è di 0,71 mm fra crema e caffè. L’orlo dorato conserva 2,40 mm di margine e la fascia dell’ansa 9,56 mm.
- **109 volumi e 106 contatti** sia alla costruzione sia al rientro dell’FBX. Nessuna parte isolata, faccia ripiegata, normale invertita, intersezione o giunzione imprevista rilevata. 29.974 vertici, 59.644 triangoli e cinque materiali. Scarto geometrico misurato di 0 mm e 45.448 combinazioni di vertice, materiale e UV conservate.

## Posa con il marchio

Ho affiancato le due mesh rientrate dall’FBX su un setto di riferimento alle quote di `VoxFoyer.cpp`. La punta rivolta a sinistra rimane 14,68 mm dentro il feltro, a 38,38 mm dal listello ocra. Fra l’ansa e il divisorio in ottone rimangono 79,68 mm, fra il divisorio e il marchio 167,67 mm. La distanza orizzontale fra i due ingombri è di 257,35 mm. Nessuna intersezione fra le due insegne o con i listelli.

Sulle due mesh in posa ho verificato ogni distanziale contro il piano effettivo del feltro. Arrivano a contatto tutti e 73, con almeno 64 vertici ciascuno, entro la tolleranza di 0,001 mm. Nessun altro pezzo raggiunge o attraversa il piano. I risultati per ciascuna sede sono in `Saved/094/appoggi-setto.json`.

[Studio fotografico](../../Modelli/Ingresso/caffe_blender.py) · [Controllo](../../Modelli/Ingresso/controllo_caffe.py) · [Consegna](../../compiti/094-caffe.md). Le viste Cycles sono riprese dagli FBX reimportati con materiali e luci di studio in Blender.
