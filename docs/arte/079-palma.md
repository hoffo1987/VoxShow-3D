# 079 · Chamaedorea elegans

## Direzione

Usare sempre Blender tramite MCP e riferimenti reali prima di modellare. Una palma da salotto adulta composta da quattro esemplari di altezza diversa. In controluce resta un disegno di archi sovrapposti, con una fronda ancora raccolta in cima e le esterne più scure e ricadenti. Distinguere le foglie nuove, chiare e piegate, dalle mature con piccoli segni di usura all'apice. Accostare il verde profondo dei lembi e il giallo dei boccioli alla terracotta rosata a coste sottili. Conservare posizione, appoggio e scala di ciascuna sala.

## Foto e caratteri da riprendere

- Nella [galleria di NC State Extension](https://plants.ces.ncsu.edu/plants/chamaedorea-elegans/) le fotografie di Cindy Christian mostrano pinne sfalsate, larghe nel primo tratto, più affilate verso l'apice. Nella foto di David J. Stang la lancia chiara conserva le pieghe e le vene longitudinali. Nella macro di JMK i boccioli hanno tre lobi, un punto più scuro e poggiano direttamente sul rametto.
- La [scheda di identificazione USDA](https://idtools.org/tools/1041/index.cfm?entityID=3199&packageID=1109) con le fotografie di Forest e Kim Starr guida la forma della canna con cicatrici, la piega della lamina, la costa chiara e la disposizione dei getti sotto la corona.
- [Casa e Jardim](https://revistacasaejardim.globo.com/Casa-e-Jardim/Paisagismo/Plantas/noticia/2021/12/chamaedorea-elegans-palmeira-indicada-para-jardins-pequenos.html) e [Zielony Ogródek](https://zielonyogrodek.pl/katalog-roslin/do-wnetrz/241-chamedora-wytworna) per le ramificazioni leggere del grappolo giallo.
- [Bergs Potter Simona, fotografie su Crimson](https://crimsonhort.com/products/bergs-potter-simona-pot-and-saucer-set) per il colore dell'argilla e le costolature. Altre fonti nella [scheda dedicata al vaso](079-vaso.md).

## Criteri

I bordi delle pinne devono proseguire nella rachide. Verificare anche la base di ogni picciolo in flessione, la continuità fra lancia e canna, le inserzioni dei fiori, il terreno, le singole inclusioni e il sottovaso. Usare Cycles per i confronti con il modello 075 e per le foto in sala.

## Costruzione e verifiche

A ogni inserzione la rachide lascia una finestra di quattro facce. Le due pagine della pinna partono dai dieci vertici sul suo contorno. Non ci sono lamine accostate o nervature riportate. La pinna si apre dopo l'innesto e si piega verso la punta. La base del picciolo interseca la canna dove il peso del movimento è nullo. Su ciascuna canna la stessa superficie attraversa le guaine e si chiude con una lancia.

| Misura | Esito |
|---|---|
| Ingombro in Blender | Altezza 153,86 cm, raggio massimo 57,24 cm |
| Triangoli | 192.854 della vegetazione, 88.158 del vaso e della terra, 281.012 totali |
| Superfici | 1.198 volumi orientati positivamente, tutti collegati fino al piatto. Gli spigoli dell'FBX sono 421.518, ciascuno con due facce di verso opposto |
| Chioma a riposo | 396 pinne su 18 fronde continue. Nessun ripiegamento interno o incrocio fra fronde dopo la triangolazione |
| Infiorescenza | Stelo inserito nella prima canna, nove rami, 97 boccioli. Verificate le singole inserzioni |
| Controllo in Blender | 18 innesti fissi e 108 prove di flessione su sei versi degli assi. Nessun distacco |
| Riscontro FBX | Identiche posizioni dei vertici, 18 gruppi UV senza discontinuità nei pesi, stesse 125 inserzioni della vegetazione |
| Unreal | `SM_PiantaPalma`, `MI_Palma`, `MI_GresPalma`. Nanite e una collisione del vaso. 42.150 triangoli di riserva. Il test automatico ha registrato 5.629 sonde sui 18 gruppi |

Sull'FBX ho ripetuto i controlli in Blender via MCP applicando ai piccioli i pesi di UV1, la torsione di UV2 e uno spostamento di 23 cm come in `VoxFoliage.cpp`. Per ogni posa ho riportato il vettore sul modello con scala e orientamento di `VoxStudioPlants`, compresa la seconda ala. Superate 108 prove in ognuna delle sei pose. Nessuna partita.

La palma resta nell'angolo degli studi 01 e 06, accanto alla lampada in 03 e 07, in regia in 04 e vicino alla vetrata in 05. A riposo il margine minimo rispetto al paralume è 29,43 cm e rispetto alla vetrata è 74,68 cm. La quota comune dei vasi rimane 0,3 cm sul pavimento di gioco.

## Fotografie

In Blender tramite MCP, in modalità oggetto, eseguire `Modelli/palma_blender.py` con `runpy.run_path`. Per il confronto lasciare aperta la galleria originale 075. Per la vista con gli arredi tenere aperto anche il set 02 ed eseguire `Modelli/lettura_botanica.py` dalla scena della palma. Il ritratto riprende la posa dello studio 03 su fondali con luci fotografiche.

In `Saved/079` si trovano `Palma-Elegans.blend` con le sei mappe incorporate, i render Cycles, `Palma-foto.zip`, `misure.json` e il conteggio per stanza in `innesti.json`. Nel confronto alla stessa scala la 075 è a sinistra e la 079 a destra.
