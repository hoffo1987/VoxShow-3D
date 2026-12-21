# 098 · Alba sui tetti, vetrata piombata del vestibolo

**Prima l’inventario numerato con i totali. Una voce alla volta, foto e brief prima di modellare. Blender sempre tramite MCP, anche per varianti e verifiche. Qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

[Inventario 16 su 21](inventario-ingresso.md) · [Disegno](../../Modelli/Ingresso/SM_Bussola.py) · [Vestibolo](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L226) · [Muri](../../Tools/genera_mappa.py#L469) · [Quote](../../Data/pianta.json#L43)

## Fotografie viste nel browser integrato

- [The Romance of Venice, Bright & Beautiful Stained Glass Studio](https://www.delphiglass.com/gallery/store_viewItem?gid=5941). Nella porzione veneziana della foto si leggono le sagome scure dei tetti e della torre contro il cielo ambrato anche in miniatura. Uso quel contrasto nella vista dal portone. Il disegno resta quello di VoxShow, con il mattino, i rondoni e il battello.
- [Ruth Mitchell, Leaded Came Work](https://www.stainedglasswindowartist.com/leadedcamework/). Confronto fra l’oblò sul banco e montato. Il piombo largo chiude il perimetro, i nastri fini uniscono le vele al mare seguendo il profilo dei vetri. Le striature nel cielo cambiano direzione al taglio. Dopo la patina i nodi perdono il riflesso bianco e si leggono soprattutto in luce radente.
- [Milly Frances, saldatura di una vetrata](https://everythingstainedglass.com/stained-glass-solder). Nelle macro del cactus la goccia schiacciata al bivio raccorda i tre tratti. Riprendo la continuità del filo e il leggero aumento di rilievo agli incroci, da entrambi i lati.
- [Bergersen Arkitekter, ingresso di Trondheim](https://skogen2.fra1.cdn.digitaloceanspaces.com/bergersen/tilbakefort-dor-utgangsdor-eldre-originalt-utseende-handtak-beslag-dormiljo-handelsstandens-hus-naeringsforeningen-i-trondheimsregionen-trondheim.jpg). I montanti hanno vena lunga verticale, i traversi orizzontale. Il filo di luce del fermavetro e le file di viti riprendono il portone del foyer.
- [Itfitz, dettaglio in ottone satinato](https://www.itfitz.co.uk/cdn/shop/files/hin1433_11sb.jpg?v=1775046428&width=1080). Adatto i riflessi sui bordi torniti e le sedi delle viti alle borchie della cornice.

## Concept e vincoli

La vista attraverso le due ante deve chiudersi sul sole opalino. La luce dell’alba si spezza nel canale, fra il ponte a conci e la barca. Ai lati, un campanile con bifora e una cupola a spicchi sopra le case di riva, i comignoli, le logge e i pali d’ormeggio. Al centro una pausa di vetro chiaro contro la densità della città. Toni più freddi verso l’esterno, una bordura sottile e quattro angoli di ottone. Il telaio riprende il noce del portone.

Conservo origine a terra, larghezza 400 cm e altezza 302 cm, rotazione −90° e sporgenza entro i 15,1 cm precedenti. Il fondo del vestibolo si trova a X −1390 cm. L’origine è già 1 mm avanti. Prevedo la battuta posteriore fino a quel piano. Le pareti sono a ±211 cm, la faccia interna degli zoccoli a ±202,5 cm e l’inizio della pedana a 47,5 cm dal fondo. Conservare i dodici materiali del disegno, inclusi i nove vetri colorati impostati in gioco, e la funzione di parete fissa senza collisioni aggiuntive.

## Criteri di riuscita

I vetri condividono una rete di giunti su un unico piano, con profilo raccordato sulle due facce. Ogni tessera deve avere una chiusura continua lungo tutto il bordo anche fra archi, finestrelle e punte. Nessun tratto a sbalzo. Controllare superficie coperta, normali, saldature, auto-intersezioni, appoggio di ogni vite e di ogni risvolto, pavimento, muro e margini del vestibolo. Ripetere le verifiche con l’FBX reimportato. Ispezionare in Cycles l’intero fronte, il dorso, le coste, il bordo inferiore e i dettagli, con tagli leggibili sul telefono.

## Costruzione e verifiche in Blender

Ho ridisegnato l’alba su un cartone unico. Ogni lato del disegno ha due vicini o raggiunge la cornice. La vetrata e il telaio formano un solo corpo chiuso. Dal centro della legatura il piombo si raccorda in quattro passaggi al labbro che trattiene la lastra. I nodi sono rialzati di 0,78 mm. Le facce di vetro seguono le stesse sagome sul dorso. La fascia perimetrale ha 58 losanghe. I quattro angolari riprendono la stella del portone, con una ghiera tornita, un campo petrolio e quattro viti ciascuno. Altre 40 viti fermano il profilo di noce.

Nei primi piani i comignoli apparivano sospesi sopra le falde e i pali terminavano nel mezzo della banchina. Ho riportato la base di ogni camino sulla pendenza del suo tetto, esteso i sei ormeggi fino al bordo dell’acqua e suddiviso le fasce. Ho affinato le curve delle logge e corretto il raccordo del piombo presso una cuspide sul dorso. Il controllo della proiezione sui due lati si ripete per tutti i triangoli.

| Riscontro | Sorgente e FBX reimportato |
|---|---|
| Superficie interna per faccia | 370 × 272 cm. 650 campiture di vetro su 8,719 m², piombo su 1,345 m². Tessera minima 5,372 cm². |
| Collegamenti | 189 volumi con 188 appoggi previsti. Scarto massimo sulle impronte 0,000305 mm. Nessun bordo aperto, volume invertito, ripiegamento, triangolo degenere o contatto inatteso rilevato. |
| Appoggio | 4.416 cm² sul pavimento. Battuta continua sul muro di circa 9.626 cm². |
| Ingombro | 400 × 302 cm, profondità 14,64 cm. Restano almeno 11 cm per lato alle pareti, 2,5 cm agli zoccoli, 32,86 cm alla pedana, 38,11 cm alle righe e 8 cm alla copertura del vestibolo. |
| Esportazione | 82.730 vertici e 164.720 triangoli. Dodici materiali e 129.216 combinazioni di vertice, materiale e UV verificate. Scarto massimo dei vertici 0 mm. |

[Generatore](../../Modelli/Ingresso/SM_Bussola.py) · [Controllo](../../Modelli/Ingresso/controllo_bussola.py) · [Studio Cycles](../../Modelli/Ingresso/bussola_blender.py). In Blender tramite MCP, la funzione `run(range(1,15))` dello studio costruisce una nuova coppia di scene, salva le verifiche e rende le viste dell’FBX reimportato. Tutti i risultati locali sono in `Saved/098`, compresi `Bussola.blend`, `SM_Bussola.fbx`, `sorgente.json`, `ritorno.json`, `esportazione.json`, `parti.json`, `set.json` e `didascalie.json`. Le striature e i riflessi del vetro sono una finitura dello studio Cycles. Le tinte di partenza e le potenze del vetro seguono quelle del foyer. Nessuna integrazione né prova in Unreal.

## Verifica delle immagini

Riesaminate le quattordici viste Cycles dell’FBX reimportato. Sul fronte e di sbieco il sole resta leggibile fra le due masse di case, come il contrasto fra la torre e il cielo nella foto veneziana. Le strie cambiano direzione ai tagli, come nell’oblò di Ruth Mitchell. Nella prima macro il filo di piombo era in ombra. Ho aggiunto due luci radenti per la sola vista `10-piombo.png` per separare il raccordo metallico dal bordo del vetro. Nel dettaglio delle borchie si distinguono i quattro tagli reali delle teste e la ghiera brunita. Le viste `02-dorso.png`, `13-ferro.png` e `14-base.png` mostrano la battuta e il bordo di appoggio prima della posa. Segue il portale `SM_Imbotte`, voce 17.

## Prova con le due ante sul portone

[Studio del vestibolo](../../Modelli/Ingresso/vestibolo_blender.py). La funzione `make()` usa in Blender MCP le tre scene di ritorno FBX indicate da `Saved/096/set.json`, `Saved/097/set.json` e `Saved/098/set.json`. Vanno preparate in quest’ordine dai rispettivi studi. Nella nuova scena la vetrata è a Y 254,45 cm rispetto all’origine del portone, il fondo arriva al muro a 254,55 cm e il punto più avanzato è a 239,91 cm. La pedana termina a 207,05 cm. Le due ante raggiungono al massimo Y 108,10 cm in tutta la corsa. Fra i due ingombri rimangono almeno 131,81 cm.

La scena `Saved/098/Vestibolo.blend` contiene le copie dei tre FBX, i riferimenti di posa e le luci. Il cursore va da 1 a 91. Le viste 19, 20 e 21 corrispondono ad aperture di 82°, 63° e 90°. Per rigenerarle chiamare `render(scena, [19,20,21])`. I pannelli fotografici posteriori sono esclusi dai riflessi speculari così da conservare il disegno del noce. I volumi di riscontro del vestibolo e la pedana restano nel set di prova. Nessuna modifica alla mappa.

## Riscontro finale della coppia

Nella scena d’insieme le quattro istanze usano direttamente le mesh dei rientri FBX. Sulla vetrata lo scarto fra vertici omologhi è 0 mm. La distanza misurata fra il piede di ciascuna applicazione e il triangolo più vicino della sede arriva a 0,000153 mm nella scena sorgente e 0,000305 mm dopo l’esportazione. Il confronto dei 188 appoggi conferma identità del supporto e numero dei vertici per ciascuna impronta. Entrambi i massimi sono sotto 0,001 mm. I rapporti originali rimangono in `Saved/098`. Il confronto dei due modelli, delle scene e della galleria è in `Saved/097/verifica-coppia.json`.
