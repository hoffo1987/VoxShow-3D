# 102 · La nuvola luminosa della sala

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

[Inventario 20](inventario-ingresso.md) · [compito](../../compiti/102-nuvola.md) · [montaggio](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L106) · [isole vicine](100-quinte.md)

## Fotografie viste nel browser integrato

- [JOI Acoustics, sala Expedia](https://joiacoustics.com/joi-v17-20261003/site/img/joi-baffle-expedia-lounge-900.webp). Sulla scala le doghe in sequenza deviano insieme. Si vede un’onda anche quando la luce è obliqua. Mantengo il passo regolare delle 19 doghe del foyer e vario le lunghezze a gruppi, con la vena nel senso del taglio.
- [Jean Perzel, modello 2058 A](https://www.incollect.com/listings/furniture/lighting/jean-perzel-fine-french-art-deco-brass-and-glass-flush-mount-by-jean-perzel-204265). Nella [macro](https://cdn.incollect.com/sites/default/files/zoom/Jean-Perzel-Fine-French-Art-Deco-Brass-and-Glass-Flush-Mount-by-Jean-Perzel-204265-395525.jpg) i bordi convessi delle coste catturano lame di luce fra i due profili satinati. Nella [foto da acceso](https://cdn.incollect.com/sites/default/files/zoom/Jean-Perzel-Fine-French-Art-Deco-Brass-and-Glass-Flush-Mount-by-Jean-Perzel-204265-395526.jpg) la lastra inferiore è più uniforme del fianco. Adotto una cintura a coste, una piastra opalina più calma e una gola scura fra i due piani.
- [Olde Good Things, R291418](https://ogtstore.com/antique-semi-flush-mounts/vintage-art-deco-ribbed-glass-brass-semi-flush-mount-light/). Dalla foto d’insieme e dall’ingrandimento del rosone prendo la successione di piatto, gradino lucido, collo stretto e bordino di raccordo. Riporto il profilo nei supporti posteriori ribassati e nelle teste tornite sul lato della sala.

- [Wood Veneer Hub, noce su feltro](https://www.thewoodveneerhub.ca/cdn/shop/files/WVH-Website-Canada_Walnut-11.jpg?v=1742215431&width=352). La vena cambia andamento fra due coste vicine. Sfalsare la mappa sulle singole doghe e lasciare in vista il fondo scuro fra due inserti della cornice.

## Concept e vincoli

La grande isola al centro riprende il ritmo delle quattro laterali. Il nastro di noce segue quattro curve continue, con due fili d’ottone attorno al feltro petrolio. Ai quattro angoli una stella riprende la chiave dell’imbotte. Sotto il diffusore un’onda di rovere si legge lungo il percorso dal portone al bivio. Due traverse indipendenti prendono le doghe passando attraverso asole nella lastra.

- Mantenere l’origine a X −746 cm, 38 cm oltre il centro della sala, Z 315 cm. Lasciare la pianta di 340 × 245 cm, raccordi da 67 cm, profondità a vista massima 18,5 cm. La piastra iniziale restava 11 mm sotto il cielo. Riempire la distanza con otto rosoni di fissaggio e una presa di alimentazione centrale. Gli appoggi finiscono a Z 316,1 cm. Le isole laterali iniziano a 143 cm dall’asse, quindi il margine in pianta è di almeno 20,5 cm.
- Un solo modello statico. Conservare i sei materiali del montaggio e il perno, senza aggiungere collisione. Il legno deve seguire le superfici curve, la luce non deve cancellare le coste laterali e i fissaggi devono restare leggibili in controluce.
- Esaminare in Blender MCP l’insieme, la fascia, i giunti, i bottoni, le 38 sedi, le asole nel vetro, il retro e ogni supporto. Confrontare con pareti, cornici, isole e soffitto nelle coordinate della sala. Ripetere i controlli su FBX reimportato e conservare render Cycles e scene di lavoro.

## Riscontro in Blender e sul ritorno FBX

Il primo controllo delle facce ha trovato quattro triangoli piatti, due su ciascuno sportello. Ho accorciato progressivamente le feritoie verso le estremità. Ora ogni griglia ha tredici luci passanti e l’intero modello supera di nuovo i controlli in entrambe le versioni.

| Misura | Originale e FBX reimportato |
| --- | --- |
| Mesh statica, scala unitaria | 90 688 vertici e 179 248 triangoli |
| Ingombro in pianta | 340 × 245 cm |
| Altezza da terra | da 296,5289 a 316,1 cm |
| Attacchi al cielo | 8 battute da 103,44 cm² e una presa da 182,60 cm² |
| Appoggi | 564 volumi chiusi, 583 contatti tutti verificati, zero sporgenze o contatti inattesi |
| Supporti della griglia | 38 boccole coassiali con le viti, 5,9 mm fra vetro e legno |
| Asole nella lastra | margine minimo calcolato di 2,91 mm sulle due traverse |
| Distanze in sala | 88 ingombri della mappa, 1 549 parti delle quinte, almeno 20,5 cm fino a ogni isola |

Una macro della testa arrotondata ha rivelato uno stacco della venatura dove cambiava l’asse di proiezione. Ho riproiettato il legno sullo stesso piano obliquo per ogni faccia, bisello e punta. Il controllo finale sulle 19 doghe prova che ciascuno dei loro 4 560 vertici riceve una sola coppia UV. La geometria resta invariata.

Il nuovo confronto di 138 679 combinazioni distinte di vertice, materiale e UV non rileva scostamenti. Restano distinti i sei slot per metallo, ottone, noce, vetro opale, feltro petrolio e rovere. I rapporti delle impronte e quelli degli ingombri hanno ciascuno lo stesso contenuto prima e dopo l’esportazione. La nuvola entra nella posa con traslazione locale (38, 0, 315) cm rispetto al centro del pavimento, senza rotazione.

## Confronto fotografico e riproduzione

Come nella sala di JOI, l’onda si legge per lunghezze e intervalli anche in diagonale. Nella vista frontale alterno quattordici doghe di rovere e cinque di noce con filetto, con il legno orientato lungo ciascuna doga. L’ottone corre su due guide sottili intorno alle quattro stelle. La griglia lascia in vista i due binari fra una doga e l’altra.

Rispetto al Perzel acceso, il centro è quieto e la fascia di vetro raccoglie i riflessi su 244 coste modellate. Nelle prime prove il riflesso posteriore nascondeva le feritoie. Ho spostato le luci del set per distinguere il carter dai coperchi, cercato il profilo dei rosoni come nella foto Olde Good Things e portato una camera nei 5,9 mm fra vetro e legno. Per le immagini Cycles il materiale del metallo distingue la satinatura delle placche dalla vernice del fondo e l’opale cambia emissione fra faccia e costa. Queste finiture di studio restano nel file Blender. L’FBX mantiene gli slot del foyer.

- [Modello](../../Modelli/Ingresso/SM_NuvolaIngresso.py), [controlli](../../Modelli/Ingresso/controllo_nuvola.py) e [studio Cycles](../../Modelli/Ingresso/nuvola_blender.py). Per ripetere l’intero ciclo nella sessione Blender MCP in modalità oggetto, eseguire `run(range(1,16))` dello studio. Servono le due scene nominate in `Saved/100/set.json` e la tabella `Saved/100/parti.json` della boiserie. Sono le scene di `Saved/100/Quinte.blend`.
- Tutti i risultati locali sono in `Saved/102/`. Il file `Nuvola.blend` contiene le due scene indicate in `set.json`. Le immagini da `01-nuvola.png` a `15-profilo.png` provengono dal rientro di `SM_NuvolaIngresso.fbx`. Le didascalie sono in `didascalie.json`.
- `esportazione.json` riassume gli esiti. `sorgente.json` e `ritorno.json` conservano le parti e i relativi contatti. I file corrispondenti con suffisso `-impronte` e `-sala` dettagliano gli appoggi e la posa. Nessuna prova UE o in gioco.

## L’onda nella sala arredata

Il [controllo della coppia](../../Modelli/Ingresso/onda_foyer.py) riprende la posa delle quinte in una scena separata, con il [pavimento intarsiato](101-seminato.md) e la nuvola rientrati dagli FBX. Alle 19 istanze della sala si aggiungono i due modelli. Per ciascuno verifico gli ingombri rispetto alle 19 istanze e infine fra loro. Quando gli ingombri si sovrappongono controllo l’intersezione delle superfici triangolate. Tutti e 39 gli abbinamenti sono liberi e i risultati del sorgente e dell’esportazione coincidono anche dopo la correzione delle vene del legno.

Da Blender MCP si può ripetere la posa con `run(range(16,22))` di `onda_foyer.py` nelle scene designate da `Saved/100/bivio.json`, `Saved/101/set.json` e `Saved/102/set.json`. La posa è in `Saved/102/Onda.blend`, il confronto in `Saved/102/onda.json`. Le fotografie usano la graniglia e la moquette di studio e due luci fotografiche aggiuntive per la curva verso il ristoro. La nuova luce non cambia gli attacchi, la geometria di mappa o le collisioni. Manca la voce 21, una plafoniera quadrata ripetuta due volte al bivio.
