# 090 · Accordo, la voce incorniciata

**Inventario numerato e totali prima di modellare. Una voce per sessione, fotografie vere e brief prima della costruzione. Solo Blender tramite MCP, anche per varianti, appoggi e controlli. Dettagli da primo piano ovunque. Unreal e partita soltanto a foyer finito su richiesta esplicita.**

[Voce 08](inventario-ingresso.md) · [Montaggio](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L176) · [Sorgente](../../Modelli/Ingresso/SM_Accordo.py)

## Riferimenti e dettagli da riprendere

- [Onda in legno di MandEWoodworking](https://www.etsy.com/listing/561612298/custom-soundwave-wall-art-soundwave-wall) e [pannello a listelli di The Green Head](https://www.thegreenhead.com/2019/05/custom-song-sound-wave-wall-art-sculpture.php). Leggere la modulazione dalla lunghezza delle singole doghe. Luce fra gli elementi per mostrare il fondo. Fibra parallela all’asse lungo e piccole differenze di tono da una costa all’altra.
- [Pannello di noce su feltro](https://woodupp.com/products/akupanel-acoustic-panel-natural-wood-walnut-black-felt-240-x-60-cm). Alle estremità delle stecche deve apparire il contrasto fra i bordi chiari, la costa e il tessuto scuro. Curare in particolare la vista radente dal banco.
- [Rocchetto RTM e coppia di adattatori](https://store.recordingthemasters.com/cdn/shop/files/R39661_R39600.png?v=1728989253), [misura della flangia a tre razze](https://i.ebayimg.com/images/g/ip4AAOSwW0VgedYA/s-l1200.jpg) e [adattatori tipo Revox](https://reeltoreeltech.com/product/revox-clone-nab-hubs/). Finestre vere nella flangia, anelli di nastro sul fondo, testa tornita a gradini. Ridimensionare la bobina da 10½ pollici entro lo spazio fra onda e cornice. Riprendere le finiture calde degli ottoni del foyer e il contrasto fra metallo satinato e smalto.
- [Attacco a Z visto di taglio](https://lionpic-cdn.b-cdn.net/products/9293/Z-Bar-Picture-Hangers-01-min.jpg?class=Large), [coppia assemblata](https://lionpic-cdn.b-cdn.net/products/9293/Aluminium-French-Cleat-Insitu-7498-02.jpg?class=Large) e [disposizione delle viti](https://www.monarchmetal.com/blog/selecting-screws-to-use-with-monarch-z-clips-panel-clips/). Le due metà del supporto si impegnano in verticale. Tenere le teste a distanza dalla sede del labbro. Sotto, un secondo appoggio smorza le vibrazioni e tiene in piombo il bordo.

La sessione principale ha verificato nel browser integrato entrambe le onde, le due fotografie RTM e i due particolari Lion. Nei pannelli la linea scura continua e i terminali sfalsati tengono insieme il segnale. Le coste hanno altezze diverse. Nella flangia si distinguono tre finestre a settore raccordate, viti ogni 120° alternate alle tre tacche della chiave, boccola svasata e anello scuro retrostante. Sono particolari da modellare, visibili anche in luce radente.

## Concept e misure

Un frammento di registrazione diventa una scultura da parete. Tra due rocchetti a diverso riempimento, il silenzio fra le barre lascia intravedere il feltro petrolio. Il ritmo di 39 colonne del progetto iniziale si legge da entrambi i lati del foyer. A distanza ravvicinata compaiono le filettature decorative, gli inviti delle viti e i riflessi fra i giri di nastro. Noce esterno, rovere e accenti ocra per la voce, ottone brunito e smalto sulle bobine. La coppia è un unico bassorilievo fisso.

- Ingombro 220 × 110 cm, angoli di raggio 13 cm. Perno di montaggio a (−648, +309, 191) cm, rotazione 180°. Centro a 4 cm da quello del banco. Bordo basso a quota 136, bordo alto a 246. Verso locale del fronte −Y.
- Assi dei rocchetti a ±90 cm. Dieci borchie ceramiche intorno a ciascuno, passo angolare 36°. Onda con 78 mezze barre su passo 3,86 cm e fuga mediana di 2,5 cm. Conservare il profilo d’ampiezza del sorgente.
- Retro in appoggio sulla faccia del muro a Y locale +1 cm. Due coppie di profili superiori, due tamponi inferiori e spazio per i giunti verticali che sporgono dalla parete di 4,3 mm. Mantenere il fronte entro 8,5 cm dall’origine. Nessun movimento o volume di collisione aggiunto.

## Criteri di riuscita

1. Dal varco distinguere l’onda e i due rocchetti. Con il banco in posizione la lampada deve restare libera e il pannello deve lasciare spazio alle quinte e al quadro contiguo.
2. Nella macro distinguere la flangia dal nastro, lo smusso dal corpo, l’inserto dalla sua ghiera. Sui fianchi e sotto verificare i bordi della cassa, il legno di testa, la battuta interna e le terminazioni del fondo.
3. Verificare nella scena Blender ogni collegamento previsto e rilevare gli eventuali contatti inattesi. Tracciare i percorsi fino alle quattro superfici di appoggio a muro e controllare i margini delle sporgenze.
4. Ripetere le misure e i controlli in Blender sull’FBX reimportato. Confrontare anche le viste Cycles, compresi dorso, taglio inferiore e primi piani. Conservare sorgente e scene di verifica.

## Confronti e correzioni

Il primo controllo non riusciva a verificare il contatto fra 18 dei 380 punti e il grande triangolo del feltro. Ho sostituito tutte le cuciture piatte con tratti curvi che entrano nel panno da entrambe le estremità. La macro della flangia mostrava una grana larga come quella del rovere e la bobina destra perdeva i dettagli nel riflesso. Ho ridotto il passo della satinatura dell’ottone in UV su tutto il modello e distribuito il riflesso su entrambe le flange.

Nella [verifica in Blender](../../Modelli/Ingresso/controllo_accordo.py), ogni volume ha un nome e una lista di contatti ammessi. Il confronto usa gerarchie di volumi sui triangoli con tolleranza 0,002 mm, più una ricerca del punto più vicino per i casi tangenti. Il percorso parte dalle quattro superfici a parete. Sorgente e FBX reimportato hanno dato gli stessi risultati.

| Misura | Esito |
|---|---|
| Ingombro X × Y × Z | 220 × 9,449 × 110 cm. Il fronte arriva a 8,449 cm dall’origine |
| Geometria | 68.392 vertici, 134.100 triangoli. 715 solidi orientati e collegati, 714 contatti attesi. Nessun contatto imprevisto, bordo aperto, piega o triangolo degenere rilevato |
| Appoggio a muro | Due profili da 130,68 cm² e due tamponi da 8,53 cm². Ogni coppia di profili ha due battute orizzontali da 7,56 cm² ciascuna |
| Margini minimi rispetto al perimetro del feltro | 7,48 mm per il filo, 12,1 mm per le borchie, 55,1 mm per le bobine, 121,5 mm per le coste |
| Listelli | Misurati i 76 intervalli orizzontali delle due file. Luce di 13,40 mm su sorgente e FBX. |
| Luci di posa | Almeno 5,69 mm dai giunti verticali. 12 cm da Partitura, 14 cm dalle doghe e 51 cm dalla modanatura superiore |
| Composizione con le mesh del gruppo 088 | Distanza minima lungo Y di 67,051 cm dal banco, 75,451 cm dalla lampada e 23,0266 cm dal ficus. Il paralume può coprire un tratto di cornice in prospettiva |
| Ritorno FBX | 0 mm di scarto massimo fra vertici, dieci slot nello stesso ordine e 112.920 abbinamenti univoci vertice–materiale–UV coincidenti |

Le distanze dall’arredo sono limiti inferiori fra piani di ingombro, misurati sul pannello reimportato. Per la parete, le doghe e il quadro adiacente valgono le quote dei sorgenti del foyer. La vista d’insieme usa una parete neutra di studio. Il render dell’FBX usa i materiali Cycles della sorgente dopo la verifica degli slot. Nessuna integrazione in Unreal né prova in gioco.
