# Il parquet dello studio · 068

Il pavimento deve legare il noce dell'arredo al petrolio delle pareti. Un rovere bruno caldo, più chiaro
del battiscopa, alterna fasce tranquille a tavole dal disegno più aperto. Il riflesso della finestra si
allarga sulle fibre spazzolate. Al centro della sala il contrasto resta abbastanza basso da lasciare in
primo piano il leggio e il tappeto. Niente scritte, viti in vista o usura da esterno.

## Riferimenti e criterio di qualità
- Nella [fotografia Solid Floor di Mafi Volcano I](https://www.solidfloor.co.uk/product/mafi-volcano-i-oak)
  seguire il passaggio dal miele al tabacco, le sottili teste in ombra e i radi nodi risarciti di scuro.
- Nel [rovere affumicato di Parkett Agentur](https://www.parkett-agentur.com/parquet-manor-plank-wild-oak-deep-brushed-smoked-black-brown-oiled-567)
  guardare come i fasci cambiano direzione ai nodi e quanto variano fra il centro e i due bordi.
  Ridurre la profondità della spazzolatura per la luce calda della sala.
- Dalla [costruzione simmetrica mafi](https://mafi.com/en/Knowledge/The%20Difference/Symmetrical%20Plank%20Structure)
  derivano le due cartelle di rovere e l'anima di conifera a vena incrociata.
- Per la soglia adattare al legno la sezione del [Proflex OT di Progress Profiles](https://www.progressprofiles.com/it/ottone-naturale-e-inserto-in-r),
  due angolari di ottone con un inserto elastico. Dimensioni proprie per il raccordo con il 067.

Da in piedi devono leggersi corsi sfalsati senza scale regolari di giunti. A pochi centimetri devono
distinguersi il raccordo del bisello, i piccoli pori, i raggi chiari e il cambio di fibra in testa.
In sezione devono combaciare linguetta e canale. Provare il raccordo alla porta e allo zoccolo in Blender.
I materiali si generano da zero, senza campionare pixel dalle fotografie.

## Posa

Nel riferimento di `BuildStudio` si lascia l'origine dov'è. In Blender X va verso lo schermo e Y
verso la regia, con il centro della sala a (0, 60) cm. Le 39 file hanno lo stesso interasse di 23 cm
del modello provvisorio. La prima e l'ultima vengono rifilate fino a lasciare un centimetro libero
dietro lo zoccolo. Il campo corre da X −437 a 437 e da Y −387 a 507 cm. La sommità è a Z 0,285 cm,
la base a −1,315 cm. I giunti di testa distano almeno 41 cm fra corsi adiacenti e 14 cm fra corsi alterni.

La linguetta lunga 4,65 mm entra in un canale da 5,4 mm. Il bisello si raccorda in tre tratti.
Cartella, anima e controbilanciatura condividono un solo guscio per doga. L'atlante da 4096 × 4096
contiene sedici tagli su strisce da 240 pixel con margini di protezione e una fascia per le sezioni.
Le UV selezionano una porzione a scala costante. I dodici tagli precedenti vengono esclusi dal sorteggio.
In Cycles alla normale della mappa si somma una spazzolatura più fine del texel.

Il traverso passa da 106,65 cm di luce tra i montanti a 112,42 cm sotto il coprifilo.
Il profilo è centrato a Y −400 cm sotto l'anta 067 e raggiunge la stessa quota delle tavole.
La superficie in pietra oltre l'ottone e la luce dietro la tenda fanno parte del set.
Le lampade di scena servono a leggere gli appoggi. L'immagine in pianta mostra il perimetro completo.

## Quando si integrerà la sala

Importare `SM_ParquetStudio` una sola volta per stanza con i materiali `MI_RovereStudio`,
`MI_Tornito`, `MI_Gomma`. La posa sostituirà le scatole delle 39 file in `VoxDemoRoom.cpp`.
Conservare una sola collisione per il piano, quella esistente o l'equivalente UCX da 878 × 898 × 0,18 cm.
Conservare l'apertura della porta e gli appoggi esistenti a Z 0,30 cm. Il ramo non interviene sulla mappa.
