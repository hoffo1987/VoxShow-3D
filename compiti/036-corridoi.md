# 036 Ingresso e due corridoi

Di: Astra · Stato: in revisione · Tappa: M1

## Cosa

Prototipo locale sul 031 per provare la disposizione della decisione 25.

## Criteri

- [x] Dalla partenza si vedono i due imbocchi, la tazza e la bobina.
- [x] Otto studi riconoscibili e percorsi continui nei due sensi, fino alla platea.
- [x] Prove dei passaggi, delle porte, delle zone vocali e della Stanza 1.
- [x] Foto e tempi nei due profili a 1080p, camminata continua per ala.

## Contratti usati

Modelli del 007. Ambienti e scala del 031. Prova separata in L_Bivio.

## Domande

- Per Claude: per la pianta condivisa servono due corridoi con origine propria, ciascuno
  collegato solo al foyer e alle sue cinque destinazioni. Puoi recepire il cambio nella pianta,
  nel generatore, nei test e nella voce, compresa la continuità in scala? Nella prova le ali
  vanno da X 0 a 3700, Y ±460, larghe 360 cm. Gli studi 01–04 e 05–08 hanno porta a
  X 500, 1400, 2300, 3200 sul lato esterno. Restano gli identificativi delle stanze.
  Le due testate guardano +X. Il foyer precede il setto a X 0. Partenza a (−935, 0), verso +X.

### Punti di attacco della prova

Il foyer ha due passaggi aperti con SpaceA foyer e SpaceB corridoio_sx e corridoio_dx
a X 0 e Y ±460, 360 × 320 cm. I dieci varchi restanti partono dalla rispettiva ala.
Ristoro aperto su 280 cm. In cabina si conserva l'anta. Il salotto è a sinistra
del portale. Le otto soste sono centrate 185 cm prima della porta sulla parete interna.
Partenza in prima persona con il campo visivo di gioco e la mira orizzontale.

## Consegna

Ramo locale `astra/036-corridoi`, [bozza #33](https://github.com/hoffo1987/VoxShow-3D/pull/33).
Prima prova dal 031, poi allineamento al 034 entrato
in `main` con `e8273a3`. La pianta condivisa del 031 è rimasta invariata.

### Scelte del prototipo

Le ali sono lunghe 37 m, larghe 3,60 m fra pareti e alte 3,20 m. Il pavimento della cabina
si apre sulla rampa lungo la parete esterna. Il volume della platea occupa gli stessi 6 × 7 m
da −3,60 m a quota zero. Il primo giro ha rilevato la perdita di riverbero sotto il piano.
Ora il generatore usa il profilo esistente `cinema`, con un passaggio senza anta verso la
cabina sulla rampa, nel punto in cui gli occhi scendono sotto quota zero. Totale di 14 luoghi
e 13 collegamenti. L'assetto è locale, compreso questo raccordo. I sistemi voce e cinema,
la mappa della partita e i dati comuni restano quelli del ramo di partenza.

Nella prima vista il vano da 4,60 m lasciava vedere solo parte delle finestre. La seconda
prova porta il vano a 5,20 m e avvicina la soglia di 68 cm al giocatore. La panca passa a
1,86 m e la luce sul setto scende da 907 a 398 lumen nel profilo alto. Nelle due riprese
il giocatore è a X −935, Y 0, con gli occhi a 162 cm, stessa mira e stesso campo visivo.
La verifica della visuale include i raggi per le prime due porte oltre a quelli sui simboli.

Le soste sono modelli scenografici. L'interfono è fuori servizio, gli orari e i
fogli della bacheca sono inventati. La cabina, il rullo, la scala, la sala e lo
schermo della prova locale riprendono il 031. Le finiture dei corridoi si ispirano
al banco di montaggio e alla platea del 035. La riproduzione sincronizzata e le
funzioni della serata restano fuori dalla prova locale.

### Corridoi degli studi

Le due ali restano lunghe 37 metri. Le porte e i vetri conservano i rispettivi
punti di attacco. La fascia centrale resta libera in tutta la sua lunghezza.
La struttura a campate di 9 metri è solo una misura per il montaggio. Numeri e
spie trovano posto sul muro, accanto a ogni studio. Le insegne delle destinazioni
sono applicate sulle pareti di fondo. Gli arredi restano a monte delle soglie
del ristoro e della cabina.

Nella prima versione archi, tappeto centrale e numeri a bandiera ricordavano
una carrozza ferroviaria. Il nuovo soffitto alterna isole di feltro, diffusori,
faretti e sospensioni. Gli anelli del ristoro richiamano la sala, mentre le
lampade lineari della cabina riprendono il banco di montaggio. I pannelli
in lana si alternano a diffusori in rovere e ad applique sottili. La parete
interna ospita quattro fondali, due coppie di monitor per l'ascolto e
ripiani di custodie e nastri. Verso il ristoro c'è un giradischi con amplificatore
a lancette. Verso la cabina ci sono una tastiera a quattro ottave e un mixer
a otto canali. I due ripiani e le casse hanno un volume di collisione. Le piante
hanno due portamenti diversi, con foglie piegate lungo la nervatura centrale.

| Studi | Arredi e oggetti di scena |
|---|---|
| 01–02 | Convocazioni e ciak, seduta con libri, copione aperto e lampada a pantografo |
| 03–04 | Guardaroba su ruote e custodie tecniche, banco caffè con erogatori e macinacaffè |
| 05–06 | Interfono e piano di lavoro dei rumoristi con stivali, ghiaia e serratura |
| 07–08 | Moviola con rulli e giuntatrice, locandina di *Controluce* con orari a palette |

I 23 modelli di `Modelli/Ali` conservano tutta la geometria anche nel profilo leggero.
`VoxWingDisplays.cpp` assegna tinte, finiture, collisioni e testi. Il pavimento è
composto da file trasversali di tre tavole con giunti sfalsati e biselli geometrici.
Ogni tavola ha la propria porzione di una delle 16 venature di rovere. I quattro
tappeti da 302 × 157 cm seguono la posizione dei mobili. `Tools/finiture_ali.py`
genera le due trame in lana, il feltro, le tavole e l'atlante di stampe, ciascuno
con colore, normali e rugosità. Anche nei trittici la proiezione è continua
fra i tre pannelli.

### Prova dei corridoi rinnovati

I 23 modelli contano 618.686 triangoli prima delle istanze. Per questa iterazione
ho ricostruito i modelli delle due ali, i cinque materiali e le quindici texture
senza riscrivere la mappa. Il preparatore acquisisce e rilascia i blocchi LFS sulle
risorse da generare. I controlli Python coprono la pianta (64), l'importatore (3)
e le finiture e geometrie del Bivio (16).

In Blender la raccolta in scala verifica la topologia, le 144 tavole per modulo
e gli ingombri delle isole di lana. Il file di lavoro è `Saved/Corridoi-VoxShow-04.blend`.
Compilati editor e gioco Development per Windows. In Unreal sono passati
tutti i 51 test in 36 s, due con gli avvisi già presenti per la conversione video
interrotta e la riapertura di un video mancante. Il registro conserva le 14 voci
«Condition failed» della base 034 in fase di avvio, prima dei test.

Nei due profili sono passate le prove dei varchi, degli otto vetri, delle ante e
del passaggio di due capsule affiancate nei corridoi. Il personaggio ha raggiunto
gli otto studi, il ristoro, la cabina e la platea ed è rientrato al foyer.
Per ogni profilo ho acquisito 61 viste a 1920 × 1080. Fra le nuove inquadrature
ci sono i due piani di ascolto, il giradischi, la tastiera, le stampe e i tappeti.
Nel profilo leggero le ombre sotto gli arredi sono più scure e più nette,
soprattutto sul guardaroba. La geometria è la stessa.

Tempi sul percorso a 1920 × 1080, in millisecondi, con un giocatore. Ogni misura riporta
mediana e 95° percentile di 180 campioni validi, prima della cattura delle immagini.

| Profilo | Direzione | Gioco | Rendering | GPU | Intervallo |
|---|---|---:|---:|---:|---:|
| Alto | Ristoro | 1,60 / 1,79 | 6,09 / 7,03 | 12,33 / 12,57 | 16,67 / 16,68 |
| Alto | Cabina | 1,62 / 1,79 | 6,06 / 7,09 | 12,63 / 12,84 | 16,67 / 16,68 |
| Leggero | Ristoro | 1,73 / 2,27 | 3,30 / 5,28 | 5,93 / 8,05 | 16,67 / 16,68 |
| Leggero | Cabina | 1,66 / 2,17 | 3,16 / 4,47 | 5,79 / 6,61 | 16,67 / 16,68 |

Le camminate registrate dopo il rinnovo sono in `Saved/Camminata-sx.mp4`
e `Saved/Camminata-dx.mp4`, in profilo alto, senza audio, a 24 fotogrammi/s.
I 583 fotogrammi verso il ristoro coprono 24,29 s e i 623 verso la cabina
25,96 s. Oltre agli originali a 1920 × 1080 ci sono due copie a 960 × 540
in `Saved/Foto/Telefono/Studio-sx.mp4` e `Saved/Foto/Telefono/Studio-dx.mp4`.
Le riprese si concludono negli ambienti del 031, senza importare il lavoro del 035.

### Ingresso rinnovato

Lo studio 01 guida materiali e colori. Il noce si ritrova nel portone, nell'imbotte e
nel banco. Il feltro petrolio riveste i pannelli acustici e il divano riprende la stoffa
color ruggine. Il motivo curvo della passatoia dello studio diventa un intarsio in pietra
e ottone. `Tools/seminato.py` genera per la graniglia chiara tre mappe raccordabili da
2048 × 2048 per colore, normali e rugosità. Sul bancone il disegno ha una scala più fine.
Nella moquette del bivio il nastro si divide e termina prima dei corridoi.

I 18 modelli nuovi includono un trittico del lago al tramonto, un disco inciso, due
battute musicali su feltro, una felce e un ficus in vasi diversi. Le quinte variano per
sezione e passo delle doghe. Le isole laterali a soffitto hanno quattro profili diversi.
Gli arredi sono scenografici. Nella fase dedicata all'ingresso gli interni dello studio, delle ali e del cinema sono rimasti invariati.

Il disegno del marchio viene da `src/renderer/assets/logo-classico.svg` del gioco 2D.
`SM_VoxShow.py` ricostruisce i contorni del disegno, la cornice e il mirino con la spia rossa.
Sul setto il marchio conserva la cornice e le facce chiare. Nel sopraluce le lettere
sono in ottone. Al rientro dagli studi due pannelli indicano la direzione del portone
con la sagoma dei battenti. La tazza e la bobina restano come riferimenti per orientarsi.

Il nuovo vestibolo occupa 250 cm dietro la soglia a X −1140 e ha lo stesso riverbero
del foyer. Il portone si apre verso il vestibolo al passaggio. Le due ante hanno perni
e collisioni indipendenti. La posizione iniziale e le aperture verso gli studi restano fisse.
I controlli dell'ingresso includono le collisioni a portone chiuso e il percorso del
personaggio oltre la soglia e di nuovo verso gli studi.

### Intarsio e sopraluce

La graniglia copre 240 cm per lato a parità di pezzatura. Nel campo di pietra verde
sono ricavate undici sedi, una per la curva e dieci per i dischi. `SM_Seminato.py`
triangola il fondo con i contorni delle sedi come vincoli. Le pietre hanno i vertici
di bordo in comune a quota 0,9 mm rispetto al piano esterno. L'ottone sporge di altri
0,24 mm. I due dischi maggiori sono stati distanziati dai filetti e dai dischi vicini.

Il campo ha vene di quarzo, il rosso noduli e strati più chiari, l'onice coste sottili.
Ogni pietra ha mappe indipendenti per colore, rilievo e rugosità. Un solo taglio da
672 × 312 cm a 2048 × 2048 copre tutto il verde senza ripetizioni. Le coordinate
del rosso e dell'onice a 1024 × 1024 seguono lo sviluppo delle
curve e cambiano in corrispondenza delle giunzioni trasversali. La prova Python misura
la correlazione di colore, rilievo e rugosità fra le tre famiglie.

Un unico vetro fumé largo 325 cm raccorda le due luci laterali del portone.
`SM_Portone.py` usa le stesse curve vettoriali di `SM_VoxShow.py`, senza gli angoli
dell'inquadratura. Il vetro si spiana sotto le lettere, larghe insieme circa 79 cm.
La O conserva il rosso in lacca. I filetti incontrano gli anelli sopra i medaglioni.

Il controllo in Blender confronta la superficie rivolta verso l'alto con l'area della
sagoma calcolata sui raccordi del bordo. Verifica anche le quote e la chiusura
della mesh. Il campo misura 19,49125 m². L'importazione in Unreal conta 17.492
triangoli per `SM_Seminato`, incluse le diramazioni, e 43.884 per `SM_Portone`
con il marchio incorporato. I 18 modelli del rinnovo totalizzano 404.696 triangoli
prima delle istanze.

Confermati in Blender i 91 angoli di apertura e le distanze del secondo passaggio.
Superate le prove Python della pianta (64), dell'importatore (3) e del bivio (11).
Compilati editor e gioco Development. Superati tutti i 51 test di Unreal in 47 s.
Il registro conserva i 14 «Condition failed» della base 034 all'avvio e i due avvisi
dei test video già descritti nel secondo passaggio.

Verificati apertura, passaggio e richiusura nei due profili. Acquisite 43 viste
per profilo, comprese `sopraluce`, `intarsio`, `onice` e `filo`. La nuova registrazione
in prima persona dura 17,58 s. Il video locale a 1080p e la copia per telefono a
960 × 540 contengono entrambi 422 fotogrammi a 24 fps, senza audio.

I tempi GPU riportano mediana e 95° percentile
in millisecondi, su 180 campioni validi per vista, con un giocatore a 1920 × 1080.

| Vista | GPU alto | GPU leggero |
|---|---:|---:|
| Bivio | 11,12 / 11,26 | 5,16 / 5,78 |
| Ingresso | 13,22 / 13,63 | 6,67 / 6,76 |
| Portone | 14,23 / 14,57 | 5,93 / 6,01 |
| Banco | 12,78 / 12,98 | 6,45 / 6,52 |
| Soglia | 13,26 / 13,43 | 6,18 / 8,76 |

### Secondo passaggio su portone e arredi

L'anta ha una luce passante con un solo vetro opalino cannettato. Montanti,
traversi, fermavetri e filetti seguono le stesse curve. I maniglioni sono torniti
su entrambi i lati. I tre cardini hanno la parte centrale solidale all'anta e le
boccole fissate al telaio. L'origine è arretrata di 61 mm rispetto al piano
mediano dell'anta. La battuta è rifilata in funzione del raggio di apertura.
Oltre la soglia scanalata si vede l'alba sul canale, un mosaico di vetri piombati.

La verifica in `Modelli/Ingresso/controllo_portone.py` confronta l'anta con
il telaio tramite gli alberi di volumi di Blender a ogni grado da 0° a 90°.
Controlla anche il semispazio dell'anta speculare, la muratura, il traverso e
la soglia. Il minimo misurato fra i battenti è 2,43 mm. Sotto restano 2,88 mm
e in testa 4,50 mm. La verifica riguarda i campioni angolari del modello 3D.

Il banco ha ante e cassetti sul lato interno, un registro rilegato e una lampada
con ghiera graduata. Il divano ha imbottiture sagomate, filetti, ricami e raccordi
nuovi. Il tavolino è intarsiato e gli oggetti poggiano sul piano a 47,5 cm.
Le quattro finiture dedicate al foyer sono il noce, l'ottone spazzolato, l'opalina
e la saia. `Tools/finiture_ingresso.py` genera per ciascuna colore, normale tangente
e rugosità a 1024 × 1024. Si aggiungono alle tre mappe del seminato.

### Verifiche del secondo passaggio

- Ho rigenerato in Blender il portone, il battente, la vetrata, il banco, la
  lampada, il salotto e il tavolino. Ho corretto la triangolazione della sommità
  dei cuscini prima di ripetere l'importazione. I 18 modelli del rinnovo contano
  396.476 triangoli prima delle istanze. Il file di lavoro comprende anche i due
  simboli di direzione, cinque camere e il movimento dei battenti.
- Compilati editor e gioco Development. Superate le verifiche Python della pianta
  (64), dell'importatore (3) e del bivio (9), inclusi i controlli sulle normali
  e sulla riproducibilità delle texture. In Unreal sono passati tutti i 51 test
  in 52 secondi. Rimangono nel registro i 14 «Condition failed» all'avvio già
  presenti nel 034 e i due avvisi delle prove di interruzione e riapertura video.
- In entrambe le configurazioni il personaggio entra nel vestibolo fino a X −1291,
  torna nel foyer a X −784 e verifica la richiusura. Confermati i 12 varchi, gli
  otto vetri e lo spazio per il passaggio affiancato di due personaggi.
  Salvate 39 immagini per profilo a 1920 × 1080. Nel profilo leggero il soffitto
  e gli angoli dietro le piante sono più scuri.
- Registrata una nuova visita a 1920 × 1080 in `Saved/Ingresso.mp4`, senza audio.
  I 422 fotogrammi a 24 fps coprono 17,58 secondi. Le immagini mostrano la
  rotazione delle ante, il canale nella vetrata, il rientro verso gli arredi,
  il marchio in rilievo e il portone richiuso.

Tempi GPU in millisecondi, mediana e 95° percentile su 180 campioni validi
per vista, in locale con un giocatore. Con il limite di 60 fotogrammi al secondo
l'intervallo mediano è di 16,67 ms e il 95° percentile di 16,68 ms in tutte le viste.

| Vista | GPU alto | GPU leggero |
|---|---:|---:|
| Bivio | 11,21 / 11,41 | 5,78 / 7,75 |
| Ingresso | 13,22 / 13,57 | 6,66 / 6,73 |
| Portone | 14,29 / 14,53 | 5,89 / 6,00 |
| Banco | 12,86 / 13,25 | 6,39 / 6,45 |
| Soglia | 13,35 / 13,64 | 8,27 / 8,61 |

### Verifiche del primo rinnovo

- In Blender MCP ho costruito e triangolato in memoria le 17 mesh senza modificare
  la scena già aperta. Nessun bordo aperto, triangolo degenere o lato condiviso con
  verso incoerente. Esportazione in un processo Blender 5.3.1 separato. I 17 modelli
  importati in Unreal contano complessivamente 265.560 triangoli, prima delle istanze.
  La raccolta Blender comprende anche i due simboli di direzione e tre inquadrature.
- Compilati editor e gioco Development. Verifiche Python superate sulla pianta (64),
  sull'importatore (3) e su mappa e materiali del bivio (7). In Unreal 51 test
  superati su 51. Nel registro di avvio restano i 14 «Condition failed» della base 034.
- In entrambi i profili il personaggio parte da X −935, raggiunge X −1291 dietro le
  due ante aperte, rientra e verifica la richiusura. Confermati i 12 varchi al piano,
  le otto finestre e il passaggio parallelo di due capsule. Foto a 1920 × 1080 in
  `Saved/Foto/Ingresso` e `Saved/Foto/IngressoLeggera`, 26 per profilo. La galleria
  locale `Saved/Ingresso.html` permette di confrontare le tre viste con la stessa
  inquadratura della versione precedente. In leggero si perde luce indiretta
  soprattutto sulle fasce del soffitto e negli angoli dietro le piante.
- La visita in prima persona `Saved/Ingresso.mp4` attraversa il portone e inquadra
  il salotto, il banco e l'insegna prima di tornare verso il vestibolo. Il filmato
  locale dura 17,58 secondi, 422 fotogrammi a 24 fps a 1920 × 1080, senza audio.
- Ripetuto nel profilo alto il giro completo della mappa di prova. Il personaggio
  entra negli otto studi, raggiunge ristoro, cabina, scala e platea e torna nel foyer.
  La verifica riguarda il livello del 036, senza integrare il ramo del cinema.

Tempi GPU e intervallo fra fotogrammi in millisecondi, mediana e 95° percentile.
Il limite è di 60 fotogrammi al secondo. Ogni vista usa 180 campioni validi
prima dell'acquisizione delle immagini. Il test locale è con un solo giocatore.

| Vista | GPU alto | Intervallo alto | GPU leggero | Intervallo leggero |
|---|---:|---:|---:|---:|
| Bivio | 11,17 / 11,34 | 16,67 / 16,69 | 5,31 / 8,22 | 16,67 / 16,71 |
| Ingresso | 12,30 / 12,74 | 16,67 / 16,68 | 6,83 / 7,15 | 16,67 / 16,69 |
| Portone | 12,90 / 13,15 | 16,67 / 16,68 | 6,09 / 6,19 | 16,67 / 16,69 |
| Banco | 12,62 / 12,94 | 16,67 / 16,69 | 6,88 / 7,00 | 16,67 / 16,68 |
| Soglia | 13,01 / 13,37 | 16,67 / 16,68 | 6,02 / 7,97 | 16,67 / 16,77 |

### Esito della visita precedente

- Pianta del 031 verificata in 64 casi su 64. Cinque prove del bivio superate, incluse
  la chiusura del perimetro su sette sezioni orizzontali e la posizione del cinema.
  Compilati VoxShowEditor e VoxShow Development. Test automatici di Unreal superati,
  27 su 27 sul 031 e 51 su 51 dopo l'integrazione, nessuno saltato. Sulla nuova base
  sono passati anche i tre test Python dell'importatore. Il test della bocca usa il WAV
  sintetico. Il rapporto riporta gli avvisi della conversione interrotta e della riapertura
  di un video mancante. Restano i 14 «Condition failed» all'avvio già segnalati nel 034.
- Controllati i cinque modelli in un processo Blender separato. La sessione interattiva
  di Blender era già occupata, quindi per le verifiche di geometria ho usato gli script
  senza finestra. Unreal ha importato tutti e cinque i modelli, con materiali e dati Nanite.
  Ripetuta la generazione sul 034. I triangoli della riserva coincidono con la sorgente
  per la tazza (2.380), la bobina (4.908), l'intarsio (896), la panca (2.084) e il
  plafone (2.624). La panca ha tre forme di collisione. Rilasciati i blocchi LFS.
- Nei due profili sono passate le prove con la capsula del giocatore ai 12 varchi del
  piano terra nei due sensi e il percorso effettivo con i comandi di movimento. In prima
  persona si entra negli otto studi, nel ristoro e in cabina. Si torna in terza persona.
  La discesa in platea ha richiesto 3,68 s sulla rampa, la risalita 3,58 s.
  Il controllo affianca due traiettorie di capsula a 80 cm di distanza nel foyer,
  nelle ali e all'ingresso del ristoro. Porte da 110 cm e svolta in fondo alle scale
  si percorrono in fila. La prova non mette in rete due giocatori.
- Controllati i nove battenti, le chiavi da dentro, il blocco da fuori, la bussata
  e la risposta simulata. Verificati anche gli otto vetri, il lato da cui si raggiunge
  il comando e la corsa completa delle tende. I segnali ON AIR degli studi 02–08
  restano a riposo nella visita locale.
- Verificati i percorsi della voce e i cambi di zona nei registri con il suono disattivato.
  Fra i punti medi delle ali il percorso acustico passa dal foyer, è lungo 46,20 m e ha
  guadagno nullo. A 65 cm dagli imbocchi il guadagno è 0,142. In scala si passa dal profilo
  della cabina a quello del cinema e viceversa, senza tratti privi di zona. L'ascolto
  della chat vocale fra persone resta al collaudo di rete.
- Esaminate le 28 viste di ciascun profilo in `Saved/Foto/Bivio` e `BivioLeggera`.
  La galleria locale `Saved/Corridoi.html` riunisce immagini, confronto dalla partenza,
  camminate e pianta. Il profilo leggero ha ombre più chiuse negli angoli e in lontananza.
- Giro completo della Stanza 1 e controllo separato del microfono superati in entrambi
  i profili. Ci sono 53 schermate per profilo in `Saved/Foto/Sala` e `SalaLeggera`.
  Verificati anche tenda, presa e lancio, imbottiture, copione, cuffie, riordino, luce,
  mira al microfono e arresto della voce simulata.
- Le due riprese continue partono dalla stessa posizione e sono senza audio.
  Ripetute il 17 dicembre sul 036 allineato al 034, dopo aver rigenerato i cinque
  modelli e il livello con il nuovo importatore.
  `Saved/Camminata-sx.mp4` segue la tazza fino al ristoro per 583 fotogrammi (24,29 s).
  `Saved/Camminata-dx.mp4` arriva al pianerottolo della cabina per 623 fotogrammi (25,96 s).
  Entrambe a 1920 × 1080 e 24 fps nel profilo alto, con il tempo di simulazione a passo
  fisso. La prova della discesa in platea e della risalita è nel giro della casa.
  `Saved/Confronto-Ingresso.jpg` affianca il riferimento alla partenza finale.

### Tempi a 1920 × 1080 prima del rinnovo delle ali

Prova del 036 integrato con il 034. Mediana e 95° percentile in millisecondi, 180 fotogrammi
in tempo reale per vista, con 180 campioni GPU validi. L'acquisizione dei PNG inizia
dopo la misura. Alto al 100% interno con Lumen e Nanite, leggero all'80% senza entrambi.
Le viste del percorso hanno un limite di 60 fps. Lo studio nella vista 6 è misurato
senza limite come nel [031](031-casa.md). I tempi dei due thread e della GPU si sovrappongono.

| Profilo | Vista | Gioco | Rendering | GPU | Intervallo |
|---|---|---:|---:|---:|---:|
| Alto | Bivio | 1,95 / 2,21 | 7,01 / 8,77 | 11,85 / 12,85 | 16,67 / 16,69 |
| Alto | Metà sinistra | 1,85 / 2,35 | 6,79 / 8,67 | 11,35 / 12,46 | 16,67 / 16,68 |
| Alto | Metà destra | 1,90 / 2,24 | 7,08 / 8,68 | 11,29 / 12,28 | 16,67 / 16,72 |
| Alto | Soglia del cinema | 1,79 / 2,10 | 6,29 / 7,42 | 11,48 / 12,56 | 16,67 / 16,68 |
| Alto | Studio 01, panoramica | 2,04 / 2,66 | 17,81 / 19,44 | 15,57 / 16,46 | 17,81 / 19,46 |
| Alto | Studio 01, vista 6 (031) | 2,03 / 2,42 | 16,87 / 18,05 | 15,63 / 15,77 | 16,89 / 18,04 |
| Alto | Studio 01, vista 6 | 1,93 / 2,28 | 15,49 / 16,62 | 14,21 / 14,37 | 15,52 / 16,61 |
| Leggero | Bivio | 1,89 / 2,29 | 3,92 / 4,86 | 5,74 / 7,39 | 16,67 / 16,68 |
| Leggero | Metà sinistra | 1,75 / 2,10 | 3,28 / 3,90 | 6,47 / 6,55 | 16,67 / 16,68 |
| Leggero | Metà destra | 1,86 / 2,27 | 3,43 / 4,05 | 6,69 / 6,97 | 16,67 / 16,68 |
| Leggero | Soglia del cinema | 1,64 / 1,89 | 2,72 / 3,52 | 5,64 / 5,73 | 16,67 / 16,68 |
| Leggero | Studio 01, panoramica | 1,71 / 2,01 | 3,57 / 4,50 | 5,81 / 8,87 | 16,67 / 16,68 |
| Leggero | Studio 01, vista 6 (031) | 1,83 / 2,24 | 11,01 / 11,72 | 9,71 / 9,96 | 11,01 / 11,76 |
| Leggero | Studio 01, vista 6 | 1,82 / 3,11 | 6,11 / 6,84 | 5,15 / 5,29 | 6,14 / 6,80 |

Nei quattro punti del percorso il p95 dell'intervallo resta entro 16,72 ms.
Nella panoramica dello studio 01 il profilo alto supera il tempo di 16,67 ms,
con il rendering a 17,81 ms di mediana. Sul microfono la mediana dell'intervallo
scende di 1,37 ms in alto e di 4,87 ms in leggero rispetto al 031. Nel frattempo
il 034 ha ridotto il costo delle luci di riempimento e delle mesh senza Nanite.
Queste due misure confrontano le versioni nel loro insieme. La prova non include
gli altri sette giocatori, la rete e la proiezione sincronizzata.

### Avvio

Su una copia con i contenuti della casa già generati come nel 034, a Unreal chiuso, da PowerShell.
Per le finiture occorrono NumPy e Pillow nel Python di sistema. Verificato con Python 3.12, NumPy 2.5.3 e Pillow 12.3.0.

```powershell
python -B Tools/prova_pianta.py
python -B Tools/prova_modelli.py
python -B Tools/prova_bivio.py
.\Tools\build.ps1 -Gioco -AzioniParallele 3 -SenzaMappa -SenzaModelli
.\Tools\prepara_bivio.ps1
.\Prova-Corridoi.cmd
```

Il preparatore acquisisce e rilascia 97 blocchi LFS per 21 modelli di `Modelli/Ingresso`,
23 di `Modelli/Ali`, 13 materiali, 39 texture e la mappa. Con `-SoloMappa` ricrea gli ultimi
53 file. Con `-SoloFinitureAli` ricrea soltanto i 5 materiali e le 15 texture delle due ali.
Con `-SoloArredi` e `-Modello` si possono rigenerare singoli pezzi.
Il generatore combina due moduli del 031, legge le misure da `Data/pianta.json`
e tiene `L_Casa` e la partita in rete separate. `Prova-Sala.cmd` mantiene l'avvio del 031.

Per vedere insieme i modelli in Blender, dalla radice del progetto esegui
`blender -b --factory-startup --python-exit-code 1 --python Modelli/Ingresso/raccolta.py`.
La raccolta in scala si trova in `Saved/Ingresso-VoxShow-03.blend`. La procedura si ferma
se il file esiste già. Il portone è animato dal fotogramma 1 al 96 a 24 fps. Le camere
di dettaglio inquadrano anche il cardine, la vetrata, il sopraluce e il nastro. Luci e materiali definitivi
sono applicati in Unreal.

Per i corridoi, dopo la generazione delle trame, il comando
`blender -b --factory-startup --python-exit-code 1 --python Modelli/Ali/raccolta.py`
controlla la chiusura dei volumi, le coordinate delle venature del rovere e gli ingombri dei tappeti. Salva in
`Saved/Corridoi-VoxShow-04.blend` le due collezioni in scala, con due camere e le trame
dei tappeti, delle stampe e del rovere incorporate. Anche qui i componenti funzionali della casa e le scritte
si vedono nella prova Unreal.

`Prova-Corridoi.cmd -Leggera` disattiva Lumen e Nanite. Si cammina con WASD, si guarda
con il mouse e si corre con Maiusc. V cambia la vista, R riporta all'ingresso, H nasconde
i suggerimenti. E agisce sulla porta, L gira la chiave dall'interno. In prima persona F
muove il telo dall'interno. La voce simulata e la spia di registrazione si provano nello
studio 01. Le otto soste e i banchi di ascolto sono scenografia. La scala e lo schermo
usano il 031, con platea a −3,60 m. La prova non avvia la sessione Steam o la registrazione.

### Riferimenti di allestimento

- Per i dettagli tecnici dell'ingresso, il seminato del [Curzon Hoxton](https://www.caspermuellerkneer.com/project/curzon-cinema-hoxton),
  i profili metallici del [Curzon Bloomsbury](https://www.t-sa.co.uk/project/curzon-bloomsbury/)
  e lo spazio di accoglienza di [Music Studio](https://www.madane.in/projects/music-studio).
  La direzione visiva viene dalla sala di registrazione di VoxShow.

- [WBUR di Boston](https://schooldesigns.com/Projects/boston-university-wbur-radio-station/)
  e [ERF Media House](https://www.concept-a.net/en/projects/erf-media-house) per i vetri
  sul lavoro in studio. Nel gioco le finestre misurano 262 × 122 cm e partono a 117 cm da terra.
- [Sala dei rumoristi di Smart Post Sound](https://www.smartpostsound.com/stages/foley)
  per la varietà degli oggetti da scena. Nella vetrina 06 le basi portano scarpe, sassi e
  maniglia su tre supporti alla stessa quota, con i nomi degli effetti sul bordo.
- [Gallerie degli studi radio a Los Angeles](https://www.wallpaper.com/tech/inside-apple-music-studio-culver-city-los-angeles)
  e [Kino International](https://www.wallpaper.com/architecture/public-buildings/kino-international-modernist-berlin-reopens-germany)
  per il ritmo delle esposizioni e il passaggio dalla luce del foyer alla sala.
  La prima prova comprendeva plafoniere e targhe a bandiera. Le immagini del brief e le prove restano locali.

### Verifiche ripetibili

```powershell
.\Tools\test.ps1 -SenzaBuild
.\Tools\demo.ps1 -Verifica -Ingresso
.\Tools\demo.ps1 -Verifica -Ingresso -Leggera
.\Tools\demo.ps1 -Verifica -FilmIngresso
.\Tools\film_ali.ps1 -Ingresso
.\Tools\demo.ps1 -Bivio -Verifica -ControllaCasa
.\Tools\demo.ps1 -Bivio -Verifica -ControllaCasa -Leggera
.\Tools\demo.ps1 -Bivio -Verifica
.\Tools\demo.ps1 -Bivio -Verifica -Leggera
.\Tools\demo.ps1 -Bivio -Verifica -SoloMicrofono
.\Tools\demo.ps1 -Bivio -Verifica -SoloMicrofono -Leggera
.\Tools\demo.ps1 -Verifica -FilmAli
.\Tools\film_ali.ps1
```
