# 084 · Lampada d’accoglienza · Voce 02

**Prima l’[inventario numerato con i totali](inventario-ingresso.md). Un modello alla volta,
foto reali e brief prima di modellare, Blender sempre tramite MCP, qualità da primo piano per
ogni parte. Prove in Unreal e in gioco solo a foyer completato e su richiesta esplicita.**

## Brief prima della costruzione

Il banco si riconosce anzitutto dalla grande calotta color miele. Di fronte, far scendere
le scanalature d’ottone dello stelo fino al piede smaltato petrolio, sopra l’anello scuro di
appoggio. Riprendere il ritmo delle doghe del mobile nella luce che corre lungo le coste
dell’opalina. Sul lato del pubblico, una manopola da banco audio con indice, spia e scala.
Dal lato del personale si leggono il serracavo e la guaina nera con un filo oro. Il pezzo
rimane scenografico, con la sorgente calda e la posa definite in gioco.

### Fotografie osservate da Astra

| Fonte | Carattere da riportare |
|---|---|
| [Lampada austriaca accesa, 1stDibs](https://www.1stdibs.com/furniture/lighting/table-lamps/art-deco-brass-table-lampe-austria-1970s/id-f_25749792/) | Cupola a fungo, orlo che rientra sotto la massima larghezza, sottocoppa metallica, stelo rigato con piede a gradini. |
| [Macro della lanterna di opalina, 1stDibs](https://www.1stdibs.com/furniture/lighting/lanterns/19th-century-opaline-glass-ribbed-light/id-f_32355152/) | Masse convesse che raccolgono la luce in strisce verticali. Stringere le coste alla sommità. Vite radiale nel collarino. |
| [Pomolo in giada](https://www.etsy.com/listing/4296678580/jade-green-globe-lamp-finial-polished) | Sfera lucida verde scuro nella coppa di ottone. Riprendere la forma in una calotta bassa per conservare i 48 cm del modello. |
| [Guaina nera e oro LND](https://www.leroymerlin.fr/produits/fil-electrique-tissu-noir-et-or-2x0-75mm2-cable-electrique-textile-de-qualite-lnd-91064431.html) | Trama a V, una linea oro sottile nella spirale. La guaina cambia curvatura nel tratto appoggiato e all’imbocco. |
| [Variatore Buster + Punch](https://www.deurklinkenshop.be/fr/variateur-1g-laiton.html) | Diamanti in rilievo sul fianco, taglio lucido superiore e viti piatte a taglio. |
| [Serracavo Lamplord](https://www.lamplord.nl/en/strain-relief-brass.html) | Bocca smussata, godronatura su metà corpo e guarnizione scura fra due parti di ottone. |
| [Passacavo Taskmaster](https://www.bunnings.com.au/taskmaster-60mm-brushed-brass-cable-duct-1-pack_p0728458) | Flangia svasata, disco satinato interno, linguette di gomma scure attorno alla guaina. Adattare l’apertura al centro del raccordo esistente. |

### Criteri

Mantenere diametro del vetro di 39 cm, altezza di 48 cm e piede di 20,9 cm. Dare uno
spessore vero all’opalina e un orlo continuo al metallo. Distinguere le fasce satinate dalle
coste lucidate, lo smalto dalla gomma opaca. Verificare in Cycles da davanti, sul retro e
da sotto, con primi piani di manopola e uscita del filo. Il piede, la flangia e la curva del
cavo devono toccare la pietra a quota 104. Ripetere i controlli su tutti gli innesti e
sulla geometria riletta dall’FBX.

## Dove cade il piede

[DressVoxFoyer](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L171) colloca il banco a
(−652, 197, 0) e la lampada a (−591, 197, 104) cm rispetto al setto. Entrambi hanno imbardata
180°. La [raccolta](../../Modelli/Ingresso/raccolta.py#L57) inverte Y e l’imbardata in Blender.
Per passare dalla lampada al banco nei **due sistemi locali di Blender** basta quindi sommare
**(−61, 0, 104) cm**, senza rotazione relativa. Il davanti è −Y, il lato delle ante è +Y.
Per passare dal banco locale in cm alla pianta del gioco usare (−652 − x, 197 + y, z).

| Parte della [lampada originale](../../Modelli/Ingresso/SM_LampadaIngresso.py) | Quote sul banco in cm, assi Blender |
|---|---|
| Disco di appoggio | Centro (−61, 0), raggio 9,64 a Z 104 |
| Bordo d’ottone del piede | Raggio massimo 10,45 tra Z 104,51 e 104,94 |
| Regolatore | Asse iniziale (−61 / −6,84), corretto a (−61 / −6,165), rivolto verso il pubblico |
| Diffusore | Inizia a Z 134,82. Raggio massimo 19,5 a Z 138. Sommità del pomolo a Z 152 |
| Luce posata dal gioco | (−61, 0, 141), all’interno del diffusore |
| Passacavo | Asse (−52 / 26,25), raggio esterno 1,85. Ghiera e disco poggiano a Z 104, gommino fino a Z 104,60 |

## Appunto preliminare · Percorso e margini originali

- Il [serracavo](../../Modelli/Ingresso/SM_LampadaIngresso.py#L37) parte a (−61 / 9,70 / 105,58)
  verso il retro. La guaina di diametro 0,66 scende sul tratto fra (−58,07 / 18,16 / 104,33) e
  (−55,50 / 19,50 / 104,33), risale fino a Z 105,58 e rientra a (−52 / 26,23 / 104,54).
  La ghiera cade in pianta a (−600 / 223,25 / 104). Cavo, gommino e ghiera appartengono alla 02.
- Sul [piano originale](../../Modelli/Ingresso/SM_BancoIngresso.py) il tratto piatto termina a
  Y ±35,89 per |X| ≤ 74. Restano 25,44 cm dal bordo del piede e 7,79 cm dalla ghiera alla
  fine del piano utile sul retro. Alla quota di contatto evitare gole, dislivelli e inserti
  sporgenti. La cassetta originale centrata in (−36,5 / −14,5), ruotata di 14°, lascia almeno
  10,39 cm dal profilo massimo del piede, stimati sul rettangolo d’ingombro.
- Il foro non attraversa la pietra originale. La lampada porta già un disco scuro sotto la
  guarnizione. Evitare di aggiungere un altro anello sovrapposto. Per un eventuale foro reale
  coordinare le due mesh sullo stesso asse, conservando l’appoggio della flangia.
- Il raggio nominale della guaina uguaglia la quota del suo asse sul tratto basso. Con le
  dodici facce e l’orientamento progressivo di [Model.tube](../../Modelli/comune.py#L223)
  il calcolo sulle tre sezioni più basse indica però un distacco teorico di circa **0,087 mm**.
  Verificarlo in Blender e sul ritorno FBX. L’eventuale correzione riguarda la guaina della
  02. Il piede e la ghiera devono continuare a poggiare a Z 104.

## Revisione del variatore · Criteri prima della correzione

Nella macro segnalata dall’utente la ghiera interrompe il filetto esterno. Il profilo
misurato in Blender scende da 30,8 a 26,8 mm sotto il bordo anteriore del quadrante.
Il variatore arriva a 93,6 mm dall’asse, mentre il tratto piano finisce a 85,1 mm.
La sola verifica del contatto non esclude un appoggio parziale. Riprendere il rapporto
fra scala e manopola della foto del variatore già studiata. Centrare il gruppo fra i
due filetti del piede e lasciare almeno 2,5 mm di smalto libero da entrambi i lati.
Conservare il profilo della base, la quota del piede e il cavo. Controllare anche indice,
spia, tacche e teste delle viti nelle rispettive sedi. Verificare in pianta, radente e
in prospettiva sulla sorgente e sull’esportazione.

## Costruzione e primo confronto

Il [modello](../../Modelli/Ingresso/SM_LampadaIngresso.py) conserva la quota e le due sedi
originali. Il profilo dell’opalina si richiude sul bordo interno con 36 coste morbide e un
collo passante per il pomolo. La coppa, larga 27,16 cm, lascia un’ombra stretta sotto il
vetro come nella foto austriaca. Lo stelo ha 24 scanalature. Nel render di prova l’indice
si perdeva nel riflesso dell’ottone. Il piano della manopola è ora in smalto come la base.
La godronatura del variatore e quella del serracavo sono scolpite sulle rispettive superfici.
I tagli delle undici viti hanno fianchi e fondo. Sotto il piede il segnale della targa del
banco torna in undici tratti d’ottone fra due cerchi concentrici.

La guaina segue quattro curve raccordate e si comprime sul piano. Il filo oro forma una
spirale continua nella stessa superficie del tessuto. Sul retro la flangia mantiene il
diametro esterno di 3,7 cm, con dodici linguette disposte attorno all’uscita. Il raccordo
si ferma al piano esterno come nella posa originale. Non si apre il banco.

## Misure da Blender tramite MCP

| Controllo | Sorgente | FBX reimportato |
|---|---:|---:|
| Vertici | 86.044 | 86.044 |
| Triangoli | 171.620 | 171.620 |
| Volumi chiusi con orientamento positivo | 121 | 121 |
| Contatti previsti e trovati | 133 | 133 |
| Ripiegamenti e incroci imprevisti | 0 | 0 |
| Vertici sulla quota del piano | 650 | 650 |
| Scarto massimo sulle posizioni | — | 0 mm |

I 650 vertici a quota zero locale si dividono fra feltro (224), guaina (202), flangia
(160) e inserto interno (64). Nessuna delle 121 parti rimane isolata. I sei materiali
esportati sono `MI_Metallo`, `MI_Ottone`, `MI_Opale`, `MI_Smalto`, `MI_Schermo` e `MI_Tela`.
Quest’ultimo porta la trama del sottopiede e del cavo. Nella prima macro il gommino
ereditava la trama del tessuto. Tutti i raccordi in gomma usano ora il nero opaco
`MI_Schermo`, con metallicità zero e ruvidità 0,46. Il rilievo e la luce delle fotografie usano
materiali privati di Cycles. Il costo di questa geometria in gioco resta da misurare.

Il controllo sul banco usa `Saved/083/SM_BancoIngresso.fbx` e
`Saved/084/SM_LampadaIngresso.fbx`, importati in una scena separata. Dopo il montaggio a
(−61, 0, 104) cm, tutti e 650 i punti di appoggio distano meno di un micron dai triangoli
del piano. Nessun triangolo della lampada interseca gli accessori del banco. La distanza
minima campionata dal settore anteriore destro del piede agli accessori è 12,44 cm.
Restano 7,79 cm fra ingombro massimo della flangia e limite piano sul retro.

## Riscontro dopo la correzione della ghiera

L’intero variatore ora misura 37,8 mm di diametro e ha l’asse a 61,65 mm da quello
della lampada. La sede penetra per 0,30 mm nella parte piana. La spia è centrata sulla
corona graduata. L’indice si ferma prima della bombatura. Le tre viti del collo sono
centrate nella fascia cilindrica, a distanza dalle due gole.

| Controllo sulla geometria | Sorgente | FBX reimportato |
|---|---:|---:|
| Smalto libero verso lo stelo | 2,95 mm | 2,95 mm |
| Smalto libero verso il bordo, minimo garantito fra le corde | 2,925 mm | 2,925 mm |
| Vertici sul diametro massimo proiettati sul piano | 192 su 192 | 192 su 192 |
| Margine dell’indice sul cappuccio | 0,374 mm | 0,374 mm |

Il controllo in `check_seats` ricava i limiti dai triangoli del piede e richiede
almeno 2,5 mm di smalto libero per lato. Proietta anche il centro e i due giri del
bordo esterno sulla fascia piana a quota 30,8 mm. Verifica le 21 tacche, la spia, le
quattro rondelle e le viti radiali. Ripetute le misure dei 121 volumi, dei 133 contatti
e dei 650 vertici di appoggio sul banco. I conteggi nella tabella precedente restano
invariati. Le scene precedenti sono conservate.

## Riproduzione e percorsi

In Blender tramite MCP, in modalità oggetto, leggere
[lampada_ingresso_blender.py](../../Modelli/lampada_ingresso_blender.py) con `runpy.run_path`.
Con il nome `SM_LampadaIngresso` libero, chiamare `prepare(final=True)` per costruire la
lampada e verificare l’esportazione. Il primo valore restituito è il nome della nuova scena.
Usarlo in `shoot(nome, [1,2,3], save=True)` quindi in `shoot(nome, [4,5,6])` e
`shoot(nome, [7,8,9])` e `shoot(nome, [10,11], save=True)`. Per controllare le due esportazioni insieme, chiamare `on_counter()`.
Passare il valore `scene` del risultato a `inspect_export` per ripetere le sette viste
di riscontro sull’FBX importato. I PNG di controllo hanno il prefisso `fbx-`.
Ogni operazione ripristina la scena precedente. Nessuna modifica alle preferenze di calcolo.

In `Saved/084/` il file `Lampada.blend` contiene la sola scena `084 · Lampada` con undici
camere. La mesh esportata è `SM_LampadaIngresso.fbx`. Le verifiche sono in `misure.json`
e `appoggi.json`. Le fotografie usano un campione di piano alla quota del banco, isolato
dagli altri oggetti per leggere i dettagli.

| Render Cycles in `Saved/084/` | Particolari controllati |
|---|---|
| `01-lampada.png` | Silhouette, proporzione del vetro rispetto al piede e posa frontale |
| `02-retro.png` | Passaggio del cavo dietro lo stelo e distanza dal bordo |
| `03-variatore.png` | Indice sullo smalto, diamanti della manopola e scala |
| `04-cavo.png` | Tratto a terra, filo oro continuo e risalita verso il passacavo |
| `05-opalina.png` | Chiusura del vetro sulla coppa e raccordo dello stelo |
| `06-fondo.png` | Appoggio in feltro, viti a taglio e intarsio |
| `07-pomolo.png` | Sede della calotta e concentricità delle ghiere |
| `08-uscita.png` | Stacco della gomma liscia sulla godronatura del serracavo |
| `09-passacavo.png` | Linguette di gomma opaca attorno alla guaina in tessuto |
| `10-profilo.png` | Battuta della ghiera e profilo anteriore del piede |
| `11-sede.png` | Continuità dei filetti e smalto libero ai due lati del quadrante |

Dopo la correzione delle guarnizioni ho ripetuto i controlli sulla mesh a sei materiali
e sul ritorno FBX. Nelle nuove macro la trama resta confinata al tessuto. Il modello
non è stato integrato in Unreal. Nessun test in Unreal o in partita.
