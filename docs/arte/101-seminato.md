# 101 · L’onda fra ingresso e bivio

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

[Inventario 19](inventario-ingresso.md) · [compito](../../compiti/101-seminato.md) · [quote e materiali](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L86) · [intarsio originale](../../compiti/036-corridoi.md#intarsio-e-sopraluce)

## Fotografie viste nel browser integrato

- [W Edinburgh, Dural](https://www.colouredmovementjoints.co.uk/blog/Entries/2024/5/edinburgh-luxury-hotels-circular-terrazzo-flooring.html). Nel salotto l’arco prosegue accanto ai piedi dei mobili. Nelle due macro i cerchi chiusi a spessore costante riflettono in modo diverso dalla pietra e l’onda scura ritaglia la graniglia chiara. Riprendere il filo continuo nei raccordi e le differenze di scala fra le fasce.
- [Scott Parsons, dall’atrio alla posa degli inserti](https://scottparsons.art/how-artistic-terrazzo-floor-is-made). Nella vista lunga del Wisconsin una traccia con cerchi in progressione si distingue anche oltre le colonne. Nelle foto ravvicinate si leggono il taglio della sagoma nell’inserto e gli inerti angolosi e diseguali immersi nella matrice. Applicare questa lettura su due scale al disegno dei medaglioni, alle tessere e al taglio di pietra verde del progetto.
- [Stairrods, divisori fra pavimenti](https://stairrods.co.uk/floor-tile-carpet-trim). Il profilo sottile si ferma sullo stipite, con il riflesso concentrato sul bordo. Far terminare le due fasce sul lato esatto della soglia esistente, con doppio filetto e una costa stretta.
- [Tim Gosling, Deco Border Pewter](https://uk.therugcompany.com/4494-deco-border-pewter.html), [macro laterale della lana](https://cdn11.bigcommerce.com/s-mp42dsmyk4/images/stencil/320w/products/4920/26150/4494-timgosling-decoborder-rug-1200x1800-sidepile__90595.1724079038.jpg?c=1). Le righe sottili e larghe cambiano tono con il pelo, la costa esterna chiude il bordo. Riprendere larghezze graduate, andamento della fibra e il piccolo dislivello sulle fasce del bivio.

## Disegno e posa

Il gesto lungo resta l’onda di VoxShow fra due rosoni. Nel rosso di Verona il ritmo si legge come sul rilievo del banco. I rosoni riprendono la stella a quattro punte del portale, con raggi a spicchi e sottili anelli. Raccordare gli estremi del nastro e rifinire la bordura con tessere in onice, giunti e ottone. Lasciare visibili ampie zone di serpentino. Dopo il portale il segno si divide in due curve di lana con i tre punti digradanti all’uscita di ogni ramo.

- Un’unica mesh all’origine X −784 cm del gioco, sette materiali esistenti, nessuna collisione aggiuntiva. Ingombro del campo 662,16 × 298,16 cm con raggi da 54,08 cm. Superficie della pietra a 0,9 mm sul piano esterno, colmo dell’ottone a 1,14 mm. Rispettare il controllo di [raccolta](../../Modelli/Ingresso/raccolta.py) sulla proiezione da 19,49125 m². Un solo taglio di verde di 672 × 312 cm, onice e rosso sviluppati lungo i nastri. Usare le tre mappe del progetto per pietra, metallo e graniglia.
- Soglia a X locale 364–368 cm, alta 2 mm. Rami della moquette da Y ±132 a ±437 cm verso gli imbocchi. Le superfici contigue devono condividere gli spigoli. Chiudere anche i fondi senza lasciare pieni nascosti sotto gli inserti. Preservare i tre piani della mappa e i passaggi.
- Verificare in Blender MCP sulla mesh e sull’FBX reimportato orientamento, continuità, aree, raggi, quote, giunti, UV e posa con i mobili e le soglie. Osservare dal punto d’arrivo, dall’alto, a luce radente e da sotto. In macro controllare le estremità delle lame e le giunzioni dove convergono più colori. Insieme alla voce 20 usare la posa della sala arredata.

## Lavorazione e riscontri

Il bordo segue il raggio originale con 24 segmenti per quadrante. Ho sostituito gli strati sovrapposti con una superficie suddivisa fra le pietre. Gli inserti nel verde occupano sedi ritagliate, con vertici in comune lungo i giunti. Il rilievo d’ottone sale in 0,6 mm di larghezza e scende sul getto contiguo. Le 160 tacche seguono l’onda. Le due fasce di lana hanno ciascuna due file di 192 tratti in diagonale, un risvolto a semicerchio e tre dischi con bordi smussati.

I primi controlli hanno trovato 896 triangoli ripiegati attorno alle losanghe e quattro sui fianchi dei ventagli. Ho cambiato le diagonali di tutte le losanghe e arretrato la convergenza di entrambi i ventagli. La nuova verifica copre anche il fondo non convesso dei due rami e i bordi verticali.

| Misura | Sorgente e FBX reimportato |
|---|---|
| Geometria | 46 219 vertici, 92 402 triangoli, una mesh e sette materiali |
| Orientamento | 87 258 facce superiori, 1 712 inferiori, 3 432 laterali. Nessun ripiegamento, bordo aperto o triangolo degenere |
| Piano di posa | 9 volumi chiusi con fondo a Z 0 e superfici di appoggio disgiunte |
| Proiezione | 19,49125 m² nel controllo di `raccolta.py`, 21,657809 m² includendo le due guide e i sei dischi |
| Raccordi | Due teste da 220 mm a filo della soglia. Rilievo massimo delle guide 1,8 mm contro 2 mm della soglia |
| Ingombri | 19 istanze precedenti nella sala arredata, compresi i due battenti. Riserva verticale minima di 5,36 mm sopra l’ottone del salone per tutta la loro rotazione |
| Andata e ritorno | Stessi sette slot e 91 197 combinazioni di vertice, materiale e UV. Scarto misurato di 0 mm |

Per le suole ho confrontato i triangoli che scendono entro 2,01 mm dal pavimento. Rimangono almeno 38,7 mm in pianta fra la base del tavolino alla quota dell’intarsio e l’intarsio. La misura riguarda la parte a terra, mentre la [verifica del tavolino](086-tavolo-lettura.md) include anche la parte del profilo che si allarga sopra il feltro. Ho separato le due spalle dell’imbotte prima di confrontarle con le curve di lana. Il bordo del banco rimane ad almeno 248 mm, la soglia del portone ad almeno 113,7 mm.

Le fotografie di Edimburgo hanno guidato la verifica dei filetti anche in luce radente. Ho abbassato l’esposizione sulla pietra per mantenere visibili le vene e i dettagli più chiari. Il materiale di studio usa le mappe del progetto per pietre e graniglia. La fibra di lana e la luce sono simulate in Cycles. Il confronto con la resa dei materiali dinamici del gioco rimane per la prova finale da autorizzare.

## File e riproduzione

- [Disegno e geometria](../../Modelli/Ingresso/SM_Seminato.py), [verifiche](../../Modelli/Ingresso/controllo_seminato.py), [studio Cycles](../../Modelli/Ingresso/seminato_blender.py). Da Blender MCP, `run(range(1,15))` dello studio ricostruisce le due scene, esporta e riprende la geometria di ritorno. Richiede le scene di posa del portale e delle quinte e i dati in `Saved/097` e `Saved/100`.
- Nella cartella locale `Saved/101` si trovano `Seminato.blend`, `SM_Seminato.fbx`, `set.json`, `parti.json`, `sorgente.json`, `ritorno.json`, `esportazione.json` e `ante.json`.
- Le viste 01–08 coprono il campo e gli inserti, 09–12 le curve nel bivio e la soglia, 13–14 il fianco e il rovescio. Le superfici e le luci di confronto restano nello studio. I tre piani della mappa, la soglia, i volumi e le collisioni sono invariati.

Completata la voce 19 in Blender. Segue la nuvola luminosa centrale. Integrazione e collaudo UE restano separati.
