# Sala d’ingresso · Inventario del remaster

**Prima l’inventario numerato con i totali. Poi un modello alla volta, foto reali e brief prima di modellare, Blender sempre tramite MCP e qualità da primo piano per ogni parte. Unreal e gioco soltanto a foyer finito e su richiesta esplicita, anche dopo l’integrazione.**

**21 modelli unici · 23 istanze · 21 completati · 0 da completare.** Nessun altro modello del foyer in coda.
[Integrazione 104](../../compiti/104-integrazione-ingresso.md) completata nella copia locale di UE 5.9 per le 23 istanze della partita e della visita.
[Correzione 106](../../compiti/106-tangenti-ingresso.md) completata dopo il [collaudo 105](../../compiti/105-collaudo-ingresso.md). Corrette 13 mesh su 13. Alla riapertura in Unreal, nessuna tangente o binormale non valida nei dati di sorgente dei 13 modelli e nelle 21 riserve.
[Revisione del portale 107](../../compiti/107-corona-portale.md) integrata in gioco. Raccordi, fasce e capitelli appartengono al modello 17. I 21 modelli sono stati ricontrollati dopo la modifica. La correzione delle basi si applica ora anche al nuovo portale.
[Revisione del portone 108](../../compiti/108-corona-portone.md) integrata in gioco. La cornice della sala e il fregio del vestibolo fanno parte della voce 14. Controllati i 21 modelli dopo il salvataggio in Unreal.

[Pianta](../../Data/pianta.json), [decisione 25](../../DECISIONI.md), [solidi della mappa](../../Tools/genera_mappa.py),
[montaggio](../../Source/VoxShow/Private/Character/VoxFoyer.cpp) e [raccordo alle ali](../../Source/VoxShow/Private/Character/VoxWings.cpp).
Dal vetro a X −1390 al setto a X 0 cm, compresi vestibolo, sala, portale a −418 e bivio.
Ogni nome corrisponde a uno script in [Modelli/Ingresso](../../Modelli/Ingresso).
Il montaggio diretto ha 20 nomi e 21 pose. Il chiamante aggiunge due plafoni al bivio.

## Oggetti e arredi · 13 modelli, 13 istanze

| N. | Modello | Soggetto | Stato |
|---:|---|---|---|
| 01 | `SM_BancoIngresso` | Banco d’accoglienza | [Completato · 083](083-banco-ingresso.md) |
| 02 | `SM_LampadaIngresso` | Lampada del banco | [Completata · 084](084-lampada-ingresso.md) |
| 03 | `SM_Salotto` | Divano a tre posti | [Completato · 085](085-salotto.md) |
| 04 | `SM_TavoloLettura` | Tavolino a calice | [Completato · 086](086-tavolo-lettura.md) |
| 05 | `SM_Felce` | Felce a spada | [Completata · 087](087-felce.md) |
| 06 | `SM_Ficus` | Ficus del foyer | [Completato · 088](088-ficus-foyer.md) |
| 07 | `SM_Tramonto` | Trittico del lago | [Completato · 089](089-tramonto.md) |
| 08 | `SM_Accordo` | Onda fra rocchetti sopra il banco | [Completata · 090](090-accordo.md) |
| 09 | `SM_Partitura` | Pannello con due battute musicali | [Completato · 091](091-partitura.md) |
| 10 | `SM_Solchi` | Disco inciso e indicazioni di rientro | [Completato · 092](092-solchi.md) |
| 11 | `SM_VoxShow` | Marchio sul setto | [Completato · 093](093-marchio.md) |
| 12 | `SM_Caffe` | Tazza e freccia verso il ristoro | [Completata · 094](094-caffe.md) |
| 13 | `SM_Pellicola` | Bobina e freccia verso il cinema | [Completata · 095](095-pellicola.md) |

## Strutture e illuminazione della mappa · 8 modelli, 10 istanze · per ultime

| N. | Modello | Soggetto | Stato |
|---:|---|---|---|
| 14 | `SM_Portone` | Telaio fisso e sopraluce | [096](096-portone.md) · [Raccordo completato · 108](108-corona-portone.md) |
| 15 | `SM_AntaIngresso` | Battente mobile | [Completato · 097](097-anta.md) |
| 16 | `SM_Bussola` | Vetrata piombata del vestibolo | [Completata · 098](098-bussola.md) |
| 17 | `SM_Imbotte` | Portale fra sala e bivio | [099](099-imbotte.md) · [Raccordo completato · 107](107-corona-portale.md) |
| 18 | `SM_Quinte` | Boiserie, pareti e isole laterali | [Completate · 100](100-quinte.md) |
| 19 | `SM_Seminato` | Pavimento intarsiato | [Completato · 101](101-seminato.md) |
| 20 | `SM_NuvolaIngresso` | Nuvola luminosa centrale | [Completata · 102](102-nuvola.md) |
| 21 | `SM_Plafone` | Plafoniera quadrata del bivio | [Completata · 103](103-plafone.md) |

## Copie e accessori già compresi

- 15 ha due pose con perni distinti, una specchiata. 21 ha due pose in `DressVoxWings` a (−120, ±460, 320) cm. Le altre voci hanno una posa ciascuna.
- 01 comprende lato di servizio, due ante, tre cassetti, ferramenta, registro, penna, campanello, audiocassetta, portabiglietti e 50 biglietti in tre mazzetti.
- 02 comprende paralume, coppa, pomolo, stelo, variatore, piede, cavo e passacavo. Corretta la ghiera del variatore e verificati i margini fra i filetti. Controllati anche i due FBX insieme sul piano a 104 cm.
- 03 comprende tre sedute e tre schienali, due guanciali ricamati, braccioli imbottiti, griglia, fondi, sei piedi, ferramenta e finiture.
- 04 comprende programma *Il traghetto*, tagliando, matita, espresso, piattino, cucchiaino, tovagliolo e biscotto.
  Controllati anche i due FBX 03–04 nella posa del foyer. Fra gli arredi restano 26,47 cm in pianta. Tutti gli accessori del tavolino sono entro il filetto, con almeno 17,07 mm di margine.
- 05 comprende 39 fronde, due germogli, zolla, coppa, 96 losanghe, piedistallo di noce, fondo avvitato e feltro. Con gli FBX di 03 e 04 restano almeno 21,38 cm lungo X fra chioma e divano. Con le quinte definitive di 18 la separazione verificata è di almeno 2,30 cm.
- 06 comprende 48 foglie, stipole, rami con gemme, radici, zolla, giara con 48 smalti, piede di noce e feltro. Il ficus degli studi è distinto. Verificata la posa con 01, 02, 08 e 09. Fra chioma e partitura rimangono almeno 1,35 cm lungo X e 20,56 cm in profondità.
- 07 comprende tre tavole, rilievi, cornici, sei coppie di profili, sei distanziali con feltro, viti e targhette. Verificata anche la posa con 03–05. Fra il bordo inferiore e il divano restano 38,68 cm in verticale.
- 08 comprende due rocchetti con mozzi e nastro, venti borchie, 39 coppie di listelli con perni, asse, feltro con 380 punti, cornice, due coppie di staffe e due tamponi. Controllato con 01, 02 e 06. Il margine in profondità dalla lampada è 75,45 cm. Restano 12 cm verso 09.
- 09 comprende chiave di sol, cifre del tempo, note, cinque righe, quattro barre, perni, 26 canne con boccole, 296 punti, cornice e sospensioni. Confermati i margini da 06 e 08 nella posa con il banco.
- 10 comprende il disco con 80 solchi, etichetta e mozzo, due indicazioni di rientro con portoni, frecce e serie di quattro e sei tacche, cornici, sei coppie di profili a incastro e sei tamponi. Una sola mesh, una sola istanza.
- 11 comprende le sette lettere, la spia REC con ghiera, quattro tacche, quattro squadrette e 58 distanziali. Il marchio del sopraluce è integrato in 14 ed è rimasto invariato.
- 12 comprende tazzina con ansa, caffè e crema, ventaglio di tredici raggi, piattino, freccia e 15 distanziali. In posa con 11 la punta rimane a 14,68 mm dal bordo del feltro.
- 13 comprende due flange, mozzo e boccola, cinque colonnine, cinque raggi smaltati, cento tacche, viti, nastro con 106 perforazioni e sette fotogrammi, freccia e 11 distanziali. Insieme a 11 e 12 sono 84 appoggi sul feltro. Le punte delle due frecce distano 14,68 mm dai bordi.
- 14 comprende fianchi fissi, vetri cannettati, ventagli, stelle e medaglioni, marchio sul sopraluce, cornice luminosa, sei cardini fissi e soglia a nove coste. Il 108 aggiunge la traversa in noce, i due risvolti, il profilo in opale, tre stelle in sala e il pannello posteriore con ventaglio di 21 raggi e due stelle. Verificata la corsa con le due istanze attuali di 15. Il varco utile a 90° è di 162,70 cm.
- 15 comprende un’anta in due copie speculari sul portone 14. Ogni anta ha una lastra opalina a 23 coste, due ventagli traforati e due medaglioni, due maniglioni, tre boccole mobili, canne di noce, fermavetri e protezioni su entrambe le facce. Luce fra le prese a 90° di 162,70 cm.
- 16 comprende la lastra piombata a 650 tessere, il telaio con battuta a muro, i fermavetri, le quattro borchie stellate e la ferramenta. I due battenti della voce 15 e il portone della 14 sono riutilizzati nella prova del vestibolo.
- 17 comprende l’anima del portale, i risvolti e i due coprifili, le chiavi a stella, i pennacchi, quattro scarpe, due piastre interne e due diffusori con 28 ponticelli. Il 107 aggiunge le due traverse con quattro capitelli, due fasce verde petrolio, i due soli a 17 raggi e le luci superiori. La soglia rimane in mappa.
- 18 comprende sedici gruppi verticali, due applique, quattro isole con i relativi supporti, i montanti del setto e la luce rotonda del marchio, distinta dalla plafoniera quadrata 21.
- 19 comprende il campo in serpentino con fregio, due stelle, otto dischi, l’onda a due ventagli, filetti e giunti, i due rami nella moquette e sei punti terminali. Soglia e tre pavimenti di base restano in mappa.
- 20 comprende il telaio con quattro stelle, il diffusore opalino, due traverse, 19 doghe, 38 boccole, nove appoggi al soffitto e un carter con due sportelli traforati. Lascia 20,5 cm fino a ciascuna isola della voce 18.
- 21 è un solo modello in due copie, una al ristoro e una al cinema. Ciascuna comprende quattro battute asolate, presa centrale, piastra, 44 alette, dodici oblò con 204 coste in totale, telaio e diffusore, quattro ghiere angolari, medaglione e ferramenta. Verificati tutti e dieci gli appoggi al soffitto a 320 cm.

## Lavori di mappa compresi nella seconda fase

Ricontrollare anche le parti generate da codice, senza aggiungere modelli al conteggio.
Con 14–17 rivedere spalle, architravi, fasce, passaggi e pedana a 25 listelli del vestibolo.
Con 18 rivedere muri, setto, fondali, battiscopa, giunti e profili fino agli imbocchi.
Con 19 raccordare i tre pavimenti, la graniglia del salone e la moquette. Con 20–21 rivedere i tre soffitti,
gole, pannelli opalini, tagli di luce, luci locali e di ambiente. Conservare collisioni, volumi vocali e partenza a (−935, 0).
`SM_Intarsio` e `SM_Nastro` non sono montati. Le gallerie oltre X 0 appartengono alle ali.
