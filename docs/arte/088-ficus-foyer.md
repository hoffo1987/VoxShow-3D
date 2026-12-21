# 088 · Ficus elastica del foyer

**Prima l’inventario numerato con i totali. Una voce per sessione, fotografie vere e brief prima di costruire, Blender sempre tramite MCP, anche per le varianti e i controlli. Qualità da primo piano per tutte le parti. Unreal e partita soltanto a foyer finito su richiesta esplicita.**

Voce 06 dell’[inventario](inventario-ingresso.md). [Compito](../../compiti/088-ficus-foyer.md).
[Pianta e giara](../../Modelli/Ingresso/SM_Ficus.py) · [Blender e controlli](../../Modelli/ficus_foyer_blender.py).

## Fotografie e lettura

Le dieci fotografie sono state esaminate da Astra nel browser integrato.
Riscontri annotati prima della costruzione in `Saved/088/riscontro.md`.

- [Insieme Promise Supply](https://promisesupply.ca/products/burgundy-rubber-plant-bush-ficus-elastica-12-inch-pot-4-5-foot-tall). Palchi sfalsati, centro compatto, getti obliqui, si vedono rovesci ramati e grigio-oliva fra le lamine verdi più lucide.

- [Doppio getto](https://img.ricardostatic.ch/images/2f1f0012-f49f-4db1-b5b2-d6edee1c7530/t_1000x750/gummibaum-ficus-elastica-ca-75cm-hoch). Solco chiaro sulla costa che prosegue nel picciolo a gomito. Ciuffo di foglie di diverse inclinazioni e guaina rossa appuntita, più verde alla base.

- [Stipola QP Seedlings](https://www.qpseedlings.com.au/cdn/shop/products/iStock-1339441855.jpg?v=1743064090). Due labbri rossi lungo una fessura longitudinale che sfuma al verde. Nervature laterali fini quasi parallele, centrale rosea.

- [Fusto](https://2.bp.blogspot.com/_eaKbvlcIK10/TUHM6dRpvRI/AAAAAAAAKWo/4ugJ8GDtltw/s1600/ficus%2Belastica%2Bburgundy%2Bbranch%2B%2528own%2529.jpg). Internodi bruno-verdi, lenticelle allungate, cicatrici a disco chiaro e gemma basale lucida scura.

- [Radici Hometalk](https://cdn-fastly.hometalk.com/media/2018/02/15/4677072/the-easy-care-indoor-tree-ficus-elastica-rubber-plant-rubber-tree.jpg?nocrop=1&size=720x845) e [macro del colletto](https://baseec-img-mng.akamaized.net/images/item/origin/a2b20a30afba8bcf1446088f1a8e25e1.jpg?im=Resize%2Cwidth%3D1280%2Ctype%3Dnormal&imformat=generic&q=90). Radici sottili rossastre che partono a raggiera sopra il substrato e si perdono fra chips e lapilli. Reticolo chiaro sul tronco alla base.

- [Mital](https://www.terrecottemital.it/shop/201-large_default/cachepot-bugnato-terracotta-impruneta.jpg) e [Just Pots](https://justpots.com/cdn/shop/files/D85EBC71-B890-4DD7-902B-A0F98F23961E.jpg?v=1743914162&width=1100). Terra arancio con chiazze rosate, losanghe a lati e punte ammorbiditi che si riducono verso un piede basso piano. Granuli e ombre visibili negli intervalli.

- [Miscela Soil Ninja](https://verd.ie/cdn/shop/files/Anthurium-IMG_6204.jpg?v=1682435138). Scaglie rossastre piatte, granuli bianchi irregolari, terriccio molto scuro. [Legno a terra](https://i.etsystatic.com/32820340/r/il/365e88/5886134819/il_fullxfull.5886134819_aerq.jpg). Toro e gola sul profilo del disco, direzione di fibra distinta sulla base.

## Concept prima della modellazione

Una pianta adulta girata verso la luce del portone, con una freccia alta, tre palchi laterali
e spazio per vedere il tronco fra le foglie. Il rosso delle guaine riprende la terra cotta
della giara. Le foglie adulte sono verdi e lucide, con una costa rosa pallido in rilievo,
il rovescio più opaco e una punta breve. Quelle appena aperte mantengono il rame nelle
pieghe. La frequenza dei filetti d’ottone e delle piastrelle richiama il ritmo del pannello
musicale sulla parete vicina.

Riprendere l’anatomia del [Ficus degli studi](076-ficus.md) con una postura, una distribuzione
dei getti e una tavolozza proprie. Ogni picciolo forma un solo guscio con le due pagine.
Tronco a nodi obliqui con lenticelle e cicatrici, gemme sotto le ascelle e quattro stipole
apicali a labbro ripiegato. Le radici a raggiera scendono nella terra e si biforcano fra
corteccia, torba e perlite. Il substrato si abbassa lungo la parete interna.

Conservare la giara del foyer con 24 coppie di triangoli che lasciano leggere losanghe
d’argilla fra le punte. Otto triangoli superiori in verde petrolio, i rimanenti avorio.
Arrotondare tutti i lati, seguire la circonferenza e lasciare ombra nelle fughe. Costruire
il labbro tornito, l’interno della bocca, il piede di noce con toro, gola, fascia di ottone
spazzolato, fibra continua e feltro incassato. Terracotta leggermente irregolare a chiazze
rosa, smalto più lucido sulle tessere, sottili solchi circolari sulle spalle.

## Misure e criteri

- [Posa nel foyer](../../Source/VoxShow/Private/Character/VoxFoyer.cpp) a (−962, 244, 0) cm,
  imbardata 148°. In Blender Y e angolo cambiano segno. Il bordo del seminato a 149,08 cm
  dall’asse non raggiunge il piede. Conservare il perno a pavimento, il convesso a 18 lati
  alto 49 cm e la pianta statica unica. Nessuna posa mobile per il Ficus del foyer.
- Quote di progetto dal modello esistente, in cm. Piede di raggio circa 19,7, ventre
  25, bocca interna 17,2, orlo a 49, terra intorno a 47, sommità intorno a 180.
  Lamine mature circa 24–30 × 12–16, più raccolte e inclinate in alto.
- Verificare su sorgente e FBX tutti i punti di contatto, i margini delle cerchiature e di
  ogni piastrella, il collegamento al suolo di ogni grano, le forcelle, le radici, i nodi,
  le guaine e la cucitura fra ogni picciolo e le sue due pagine. Nessuna parte sospesa,
  nessuna lamina trafitta. Verificare spessore, triangoli, verso e chiusura dei gusci.
- Misurare il contorno nelle coordinate del foyer rispetto a muro, quinte, pannello musicale
  e portone anche aperto. Controllare in Cycles intero, retro e sotto, terriccio e innesti,
  costa, guaina, smalti e piede, con viste verticali e primi piani leggibili al telefono.

## Costruzione e correzioni

L’ossatura è propria di questa posa. Una copia locale delle funzioni anatomiche di
[076](../../Modelli/ficus.py) costruisce tessuti, nervature e giunzioni con i nuovi assi
e i nuovi parametri. Il materiale usa un atlante 2048 × 2048 per le due pagine, i nodi
e i tessuti dei getti. Le mappe di tinta, normali e rugosità sono autonome e incluse
nella scena. La giara è un corpo unico fino al fondo interno. Le 48 tessere in rilievo,
le quattro fasce tornite e la corona di feltro sono solidi separati nella stessa mesh.

Le prime prove Cycles hanno suggerito tre interventi.

1. Alcune lamine dei palchi laterali tagliavano il getto centrale. Corrette undici pose
   singole, prima sul ramo e poi in relazione all’intera chioma.
2. Una spalla di radice mostrava una sezione piatta. Ridotte le sezioni d’ingresso
   di tutti i contrafforti, delle branche e delle stipole. Aperto il ventaglio delle radici,
   spostata la prima cicatrice libera tra due spalle. Verificate le estremità opposte.
3. Il terreno era troppo uniforme. Più granuli fini e irregolari, rilievo locale fra le
   zolle, grani di perlite e scaglie di legno. Cinque particelle senza presa avevano
   seguito una diagonale diversa da quella del terreno finale. La triangolazione ora
   precede il calcolo di ogni appoggio. Ripetuto il controllo su tutte le particelle.

## Riscontro sulle superfici

| Controllo | Misura |
|---|---|
| Geometria statica | 163.608 vertici, 320.912 triangoli, 17 slot |
| Gusci con volume positivo, cuciture chiuse e verso concorde | 1.581, connessi al pavimento attraverso 1.641 contatti |
| Foglie sui quattro palchi | 15 + 14 + 11 + 8, nessuna compenetrazione delle lamine |
| Continuità del collo | 42 vertici in comune per ciascuna foglia, 2.016 in totale |
| Presa di tutta la sezione d’attacco dei piccioli | almeno 1,00 mm, spessore campionato delle lamine da 0,356 mm |
| Gemme, cicatrici, stipole, labbri aperti | 40, 12, 4 e 3 |
| Estremità negli innesti, oltre ai piccioli | 73 gusci, almeno 0,62 mm di copertura |
| Radici e biforcazioni | 6 + 4, incroci tra le spalle coperti per almeno 2,55 mm |
| Terriccio | 1.404 frammenti, presa minima 0,40 mm ed emersione da 0,67 mm |
| Frammenti rispetto alla bocca del vaso | almeno 3,01 mm per lato |
| Cerchiature | 0,70 mm di presa e 1,64 mm di rilievo |
| Tessere | presa minima 1,05 mm, margine laterale 4,32 mm e verticale 3,12 mm |
| Battute del feltro sul noce | 9,07 mm dentro e 7,36 mm fuori, 320 vertici a pavimento |
| Battuta della giara sul disco | 8,46 mm fino al limite dell’appoggio |

I margini delle tessere sono misurati rispetto ai confini del loro settore,
al piano fra i due triangoli e al bordo delle fasce di ottone. Il controllo dei contatti
usa gli alberi di triangoli della mesh, con prova separata dei ripiegamenti e verifica
del percorso fino al suolo. I giunti di radici e rami sono innesti con sovrapposizione
interna misurata. La sezione foglia-picciolo ha topologia condivisa.

### Posa e passaggi

In coordinate Blender del foyer, in cm, il modello occupa X da −1.001,288 a −915,354,
Y da −277,524 a −208,246 e Z da 0 a 181,299. Il raggio massimo dalla verticale del piede
è 49,215 cm. I seguenti limiti inferiori sono proiezioni di separazione, misurate sulla
sagoma completa rispetto ai limiti degli oggetti circostanti definiti nei sorgenti.

| Sede | Spazio garantito |
|---|---:|
| Battiscopa e parete | 27,95 cm |
| Quinte laterali | 25,71 cm |
| Pannello musicale | 1,35 cm sul solo asse X |
| Rotazione delle ante, disco cautelativo di raggio 110 cm attorno al cardine | 30,26 cm |
| Asse del passaggio | 208,24 cm |
| Feltro rispetto all’estremità del seminato | 77,42 cm |

### Accostamento verificato sugli FBX

La scena comune di Astra `088 · Ficus e accoglienza` riunisce i ritorni del banco,
della lampada e del Ficus alle rispettive quote. In `Saved/088/insieme.json` i margini
lungo X sono 166,35 cm verso il banco, 304,85 cm verso la lampada e 188,64 cm fra i
convessi delle due basi.

## Esportazione e riproducibilità

Nel primo FBX gli stessi vertici e le stesse UV producevano variazioni fino a 0,0161 mm
su gemme e innesti. Il triangolatore aveva scelto altre diagonali su superfici non piane.
Ora lo script esporta le triangolazioni effettive di Blender sulle facce curve e ripristina
la mesh originale al termine. Sul ritorno definitivo ogni misura sopra coincide.
Lo scarto massimo sui vertici è 0 mm, incluso l’unico convesso `UCX_SM_Ficus_00`.
Controllati anche i 108 vertici del convesso rispetto al profilo originale, l’orientamento
delle superfici e le associazioni fra coordinate UV e vertici.

- Scena `088 · Ficus del foyer`, copia autonoma in `Saved/088/Ficus.blend`.
- Esportazione triangolata `Saved/088/SM_Ficus.fbx`, reimportata in `088 · Rilettura FBX.001`.
- `Saved/088/sorgente.json`, `Saved/088/ritorno.json` e confronto in `Saved/088/misure.json`.
- In `Saved/088/mappe` sono presenti `T_Ficus_Tinta.png`, `T_Ficus_Rilievo.png` e
  `T_Ficus_Ruvido.png`. La scena Cycles usa queste mappe sulla pianta e materiali
  procedurali per la ceramica, il noce, il terreno e i granuli. L’FBX contiene i 17 slot
  di gioco e le UV. I materiali del set fotografico si riassegnano in Blender dopo il ritorno.
  Integrazione e collaudo UE rimangono separati.

Per ricostruire da Blender tramite MCP usare `runpy.run_path` sullo script di controllo, in
modalità Oggetto. Con il nome di gioco libero, chiamare nell’ordine `maps()`,
`scene = build_scene(True)`, `verify_scene(scene, export=False)` e `verify_scene(scene)`.
Quest’ultima chiamata restituisce anche il nome della nuova scena FBX. Per una variante
in sessione usare `build_scene(False)` e `verify_scene` sul nome restituito. Fotografare con
`shoot(scene, [1, 2])` e gruppi successivi, aggiungendo `save=True` per salvare il set.
La procedura preserva le scene aperte e ripristina in ogni chiamata quella attiva.

## Fotografie Cycles

Tutte nella cartella `Saved/088`.

| Vista | File |
|---|---|
| Intero e retro | `01-ficus.png`, `02-retro.png` |
| Giara, rilievi e sostegno | `03-giara.png`, `07-losanghe.png`, `11-piede.png` |
| Pagina superiore, guaina e rovescio | `04-stipola.png`, `05-costa.png`, `15-rovescio.png` |
| Radici, terra e imbocco | `06-radici.png`, `09-terriccio.png`, `12-colletto.png` |
| Nodi, ramificazione e chioma | `08-innesto.png`, `13-palchi.png`, `14-gemma.png` |
| Appoggio da sotto | `10-sotto.png` |
| Posizione con il banco e la lampada | `17-accoglienza.png`, `18-pianta.png` |

Per il confronto sul ritorno ho usato le stesse inquadrature. Le immagini con prefisso
`fbx-` sono 01, 02, 04, 06, 07, 08, 10 e 15. Il riflesso sulle nervature segue
la piega della lamina, il margine è leggibile sul rovescio come nelle foto e i due
labbri rossi della stipola si separano sopra il picciolo. In basso si leggono le
radici fra zolle e scaglie e il risvolto della giara, senza tagli in vista. Le tessere
si staccano dalla terra opaca e le fasce lasciano libere tutte le fughe. Il controllo
del file Blender salvato conferma una sola scena 088, 15 camere, 3 mappe e 1 convesso.

La [verifica comune degli FBX](../../Modelli/verde_foyer_blender.py) ha una copia della
scena in `Insieme.blend`. Le immagini di prova con prefisso `prova-` precedono le
correzioni. Per mostrare il modello usare le immagini numerate senza prefisso.


## Posa con il banco

In Blender tramite MCP, con la scena fotografica `083 + 084 · Foyer` e il ritorno del 088 aperti, usare `assemble(88)` e `shoot(88, False)` da [verde_foyer_blender.py](../../Modelli/verde_foyer_blender.py). Rispetto al centro del banco, il ficus è a (+310, +47, 0) cm, ruotato di +32°. In `Saved/088/insieme.json` risultano 166,35 cm di separazione lungo X fra chioma e banco e 188,64 cm fra i loro convessi. Il banco e il vaso poggiano a quota 0 e la lampada a quota 104 cm.

In `Saved/087/Verde.html` sono raccolte le 33 viste Cycles delle due piante e degli accostamenti. Il file è autonomo. Le misure di entrambe le voci sono riferite alle pose previste dai sorgenti del foyer. Ricontrollare i margini verso la partitura e le doghe durante il remaster di queste voci.
