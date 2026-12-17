# 035 Il cinema nella prova locale

Di: Astra · Stato: in revisione · Tappa: M1

## Cosa

Ricostruire sotto la cabina una grande sala cinematografica percorribile e provare il passaggio dalla proiezione in sala al film a schermo intero.

## Criteri

- [x] Platea in pendenza, file e corsie percorribili, palco, soffitto e arredi esclusivi del cinema.
- [x] Passaggio reversibile al film, con sfocatura progressiva della sala e continuità del video.
- [x] Verificare il percorso, la proiezione, i particolari e i tempi nei due profili.
- [x] Progettare soffitto, pareti e arredi autonomi rispetto allo studio.
- [x] Oscurare la sala prima del film e rialzare le luci in pausa.
- [x] Ricostruire il percorso dal fondo della sala al proiettore e gli arredi della cabina.

## Contratti usati

Prova `-VoxDemo`, accesso e ingombro della cabina del 031. Pianta e rete invariate.

## Domande

Nessuna.

## Consegna

Ramo locale `astra/035-cinema`, [bozza #34](https://github.com/hoffo1987/VoxShow-3D/pull/34).

Rifacimento su richiesta dell’utente. Prototipo locale.

## Come provarlo

Da `Prova-Cinema.cmd` o `Prova-Cinema-Leggera.cmd` si parte al centro della platea.
Per vedere un proprio MP4 locale basta trascinarlo sul lanciatore. Con **F** vicino
a una poltrona libera si prende posto. **G** alterna la sala e il film anche in piedi.
**P** mette in pausa e riprende la proiezione dalla sala. **I** alza e abbassa le
luci senza interrompere il film. La guida si spegne con le luci e **H** la richiama. Con `Prova-Sala.cmd`
si raggiunge la platea a piedi attraverso la cabina.

Con `Prova-Cabina.cmd` si parte accanto al proiettore. **P** in cabina
avvia e arresta una prova muta del corto sul monitor di controllo.
Si può trascinare un proprio MP4 sul lanciatore. La prova in cabina si
interrompe all'uscita e lascia libera la proiezione della platea.

## Scelte di scena

L'utente ha chiesto un cinema neutro con arredi propri e la stessa cura dello studio.
La platea occupa circa 29,7 × 20,8 m sotto casa. Quattordici file di venti
poltrone, tre scale, un dislivello di 4,76 m dal fondo alla ribalta e uno
schermo da 11,20 × 6,30 m. L'allestimento è in `VoxAuditorium.cpp`, agganciato al
volume della cabina. Il tag `VoxCinemaSchermo` conserva la direzione verso
il pubblico e la larghezza in metri in scala X. Nessuna scrittura sulla mappa.

I 17 modelli della sala e gli 11 della scala e della cabina in
`Modelli/Stanze/` sono generati in Blender e importati da FBX.
Contando una sola volta ogni modello, i sorgenti hanno 1.478.802 triangoli,
le riserve del profilo leggero 989.632. L'importazione riconosce 93 volumi
di collisione UCX. La scena decide quali attivare.
Le prove in Unreal hanno guidato le correzioni agli
ingombri dei cuscini, al rivestimento della scala e alla quota del lampadario.

| Zona | Modelli | Dettagli |
|---|---|---|
| Soffitto | `SM_CieloSala`, `SM_Rosone` | Sei campate a sezione curva con gole e faretti. Una sospensione centrale a due anelli con vetro, giunti e tiranti. |
| Pareti | `SM_PannelloSala`, `SM_AppliqueSala`, `SM_DiffusoreSala` | Quattro vele imbottite per campata, canaline incassate e fascia traforata. Diffusori con sospensioni e griglia incrociata. |
| Proiezione | `SM_TendaSala`, `SM_PortaleSala`, `SM_MascheraSala`, `SM_Ribalta` | Teli su binari, orli piombati, pieghe con trama continua e cornice nera. Tre profili ellittici con nastri antiscivolo, noce e luci schermate. |
| Platea | `SM_Fauteuil`, `SM_Popcorn`, `SM_Corsia`, `SM_FilaSala`, `SM_FronteFila` | Scocca a doppio guscio con cinque alette curve, poggiatesta, supporto lombare, portabicchiere e impunture. Targa di fila con luce di cortesia e gradini con segnapasso incassati. |
| Fondo e uscite | `SM_LanternaSala`, `SM_PortaSala` | Ghiera ottica, lamelle di ventilazione, porte a due battenti con visori, maniglioni a spinta, cerniere a tre nodi e chiudiporta a slitta. |
| Passaggi trasversali | `SM_PassatoiaSala` | Bordi curvi intorno alla ribalta, giunti fra teli, griglie a filo pavimento e raccordi alle tre rampe. |

`Modelli/finiture.py` genera per il velluto e il tessuto a spina di pesce
le mappe di tinta, normale e ruvidità a 2048 × 2048 pixel. Il verso dei ciuffi
varia la risposta alla luce del velluto. Nella saia le coste si invertono
fra gli orditi. La prova controlla anche gli avvisi sui materiali incompatibili
con Nanite e con le istanze.

### Rivestimenti e dettagli della revisione del 17 dicembre

Alla saia e al velluto si aggiungono quattro materiali generati per il cinema.
Ogni campione ha tre mappe da 2048 × 2048. La moquette ha asole a passo
sfalsato, un verso del pelo e piccole variazioni di tinta. Le corsie e le
pedane conservano la scala del campione da 72 cm. Nella fibra pressata
il fondo dei fori è più scuro del bordo e la luce rivela le file sfalsate.
Il noce ha pori che seguono la curvatura della vena. Lo smalto del corpo
macchina ha una grana più fine del metallo spazzolato delle ghiere.

Sulle 18 mappe dei sei rivestimenti ho confrontato la differenza assoluta
media fra i due bordi con quella fra righe o colonne successive. Per entrambi
gli assi il valore della giunzione rimane sotto il massimo interno. Sulle
sei mappe di rilievo la lunghezza delle normali decodificate è compresa
fra 0,993 e 1,007, arrotondata al millesimo.

Le sei campate hanno costole curve, gole arretrate, giunzioni fra pannelli
e una sorgente di taglio sulla volta. Un secondo risvolto in tessuto
interrompe il profilo dei pannelli laterali. Sugli schermi dei diffusori
si vedono il cestello, il bordo del cono e la griglia. Il perimetro del
telo mantiene libera la superficie video. Il corrimano e la ferramenta
delle uscite conservano le quote dei volumi di collisione.

### Finiture delle file

La struttura rimane grigia. Un tono petrolio appena accennato lega il feltro
ai tessuti dello studio. Il velluto terracotta riprende il divano, il metallo
caldo si limita alle cornici dei numeri, alle targhe, a un filo lungo il
basamento delle pareti e ai profili della sospensione.

Il cuscino contiene due rilievi laterali, con un incavo al centro e cuciture
che seguono il risvolto. Lo schienale si restringe fra i braccioli. Le piccole
pieghe si concentrano alle cuciture del poggiatesta e del sostegno lombare.
Il portabicchiere è ricavato nel bracciolo. La ghiera sporge 1,7 mm. La
cornice del numero segue il guscio e si appiattisce sotto alla scritta.

Le poltrone usano quattro gruppi di istanze con venature sfalsate sullo
schienale e lievi differenze nella trama del velluto. Targhe, gradini e
frontali hanno ciascuno un proprio gruppo. La poltrona ha 52.864 triangoli
in Blender e una riserva da 35.600 nel profilo leggero. Il frontale da
774 × 34 cm è suddiviso in sette pannelli, con giunti e terminali protetti
verso le corsie. Ogni frontale ha 12.288 triangoli, ridotti a 11.000 nel profilo leggero.

### Montaggio di porte e scale

Nella vista `uscita` precedente il portale copriva le cerniere di un battente.
Ho spostato le due uscite di 56 cm verso la platea e ridotto da 308 a 236 cm
la campata adiacente. Ogni vano misura 212 × 247 cm, con la faccia finita
della parete a 10,40 m dall'asse. Il coprifilo da 225 cm lascia 28,5 cm verso il
portale e 27,5 verso il primo montante nel modello originale. Il controllo
usa le scatole di ingombro in Unreal e interrompe la costruzione se si toccano.
Con i margini di rendering rimangono 16,6 cm dal portale su entrambi i lati
e rispettivamente 27,2 e 27,1 cm dal primo montante. Le ante hanno una propria
collisione. La prima lastra dei visori è traslucida e separata dalla geometria
Nanite. Nella verifica Blender nessun vertice sul retro del filo parete
oltrepassa la luce del vano.

Le 84 pedate includono naso, battistrada, alzata, due lenti orizzontali e due
frontali. Terminano sullo zoccolo finito. La scala centrale è larga 176 cm,
le laterali 128 cm. I 28 indicatori di fila poggiano sulle pedane in asse
con il perno del bracciolo. I cartellini numerati seguono l'inclinazione
dello schienale.

### Dal fondo della sala alla cabina

`VoxBooth.cpp` allestisce il locale da 6 × 7 m a partire dal volume
`proiettore`. Le venti alzate da 18 cm di `SM_ScalaCabina` coprono il
dislivello di 3,60 m. In `SM_VanoScala` ci sono la soglia, i rivestimenti,
le quattro lampade verticali, il parapetto e il rinvio ottico. Fra i
corrimani rimangono circa 118 cm. Il pavimento sotto l'ultima pedata
è arretrato di 2 cm. Gli appoggi del personaggio restano separati dai
volumi che intercettano la camera e gli oggetti.

Sui gradini il tappeto risvolta sull'alzata ed è trattenuto da barre con
rosette. I cinque profili dello zoccolo hanno un giunto da 1,2 mm ogni due
pedate. Le due pareti hanno rivestimenti differenti. Dal lato delle
lampade ci sono pannelli microforati e visiere laterali. Dall'altro lato
le doghe di legno seguono la pendenza fino al parapetto.

Il parquet `SM_ParquetCabina` comprende la posa a spina, tagli delle doghe
lungo i bordi, le soglie e la piastra sotto il proiettore. Le UV di ogni
listello sono allineate alla fibra. `SM_BoiserieCabina` riveste l'ingresso
e le testate e comprende prese, interruttori e un orologio scenografico.
`SM_FoderaCabina` è agganciata all'anta esistente della cabina e ruota
con essa. La collisione e la serratura restano quelle di `AVoxDoor`.

La macchina `SM_Proiettore` ha 137.774 triangoli e 12 volumi di collisione.
In coordinate locali della cabina, in centimetri, è a (−6, 10, 0) con
rotazione −90° attorno a Z. I centri delle bobine da 46 cm sono a
(−8, −33, 188) e (−2, −33, 64). L'origine di `SM_Rullo` sta sul bordo
inferiore e il centro del foro passante è (0, 0, 23). Per evitare lo
scarto angolare emerso durante la prova, l'asse X locale di ogni perno
è allineato al mozzo. Flange e rotolo sono solidali al perno. Il centro
resta fermo mentre la pellicola simulata avanza di 45,6 cm al secondo a regime,
con raggi fissi di 18 e 13 cm e inerzia in partenza e in arresto.
La croce di Malta, il pressore, il percorso della pellicola perforata
e il rinvio fra obiettivo e lanterna sono elementi scenografici.

`SM_BancoCabina` comprende il riavvolgitore, una giuntatrice, uno sgabello,
una lampada snodata e il piano luminoso. `SM_ArchivioCabina` conserva le
copie in scatole e raccoglitori. `SM_ConsolleCabina` ospita il monitor,
con un piano 16:9 che adatta le proporzioni al video. Le sospensioni
e le prese d'aria sono in `SM_SoffittoCabina`. La prova resta locale.
L'aggancio del rullo in rete sarà parte dei compiti 024 e 028.

## Luce e proiezione

La sala si apre illuminata con il telo chiaro. Quando il lettore è pronto,
la prova attende 2,3 s. Nei successivi 2,3 s si spengono in sequenza luce
di ribalta, sospensione e gole. La luce laterale scende al 4,7% della potenza
iniziale. Le superfici emissive e i numeri dei posti si attenuano insieme
alle sorgenti. Il lettore parte oltre il 96% della transizione automatica.
Se si mette in pausa o si lascia la sala, le luci risalgono.

Una luce rettangolare è allineata al telo. Due sorgenti laterali prendono
il colore dalle undici colonne di sinistra e di destra della stessa
miniatura del film. Per calcolare colore e intensità il
motore campiona il materiale video su una superficie di 32 × 18 pixel fino a
otto volte al secondo. La lettura dalla GPU è asincrona. Il campione viene
smussato nel tempo per evitare scatti fra un fotogramma e l'altro.

`VoxCinemaPreview.cpp` apre in locale un solo lettore Electra. Il piano 3D e
il fotogramma sovrapposto in Slate leggono la stessa texture. Il focus
centra lo sguardo, sfoca la sala, ingrandisce il quadro rispettandone le
proporzioni e ripristina la visuale. La poltrona usa il metodo della demo,
con la capsula ferma nel punto di accesso. Quattro posti con popcorn sono
riservati alla scenografia. Le porte laterali e la finestra del proiettore
sono scenografiche. La scala di accesso è percorribile.

Il corto originale *Stella sette* si rigenera con `Tools/film_cinema.ps1`
e `Tools/film_cinema.py`. Contiene 480 fotogrammi H.264, traccia AAC stereo
di 20 secondi e quattro battute sintetiche italiane. Le prove senza finestra
riconoscono la traccia e disattivano l'uscita audio. Le riprese delle prove
sono mute. Il corto originale conserva la traccia audio.
L'ascolto dentro la partita non è stato verificato. Nessun accesso al
microfono, trasporto di rete, aggancio a una take o modifica alla serata
condivisa.

## Verifiche della platea

Con `-Verifica -Cinema` e la variante leggera la prova controlla la seduta,
l'avanzamento del video durante il focus, il ritorno alla stessa inquadratura,
la percorrenza della corsia fino alla ribalta e ritorno, le luci, la pausa,
la ripresa e l'inversione del focus in piedi. Controlla che la guida si spenga
al buio e risponda ad **H**. Ho spostato le luci da **L** a **I** perché **L**
azionava anche la chiave delle porte. Quarantotto immagini per profilo,
comprese le riprese oblique delle uscite e i primi piani di maniglione, cerniere,
scocca, bracciolo, poggiatesta, numero, rivestimento, targhe e segnapasso.

`-Verifica -Cabina` controlla avvio, proporzioni del video e arresto con **P**.
Confronta il centro di ogni bobina con la posizione iniziale del perno
(tolleranza di 0,1 mm), verifica l'angolo in base alla lunghezza di
pellicola trascinata a ogni fotogramma della ripresa, controlla il
montaggio del rivestimento sull'anta e salva 25 viste.
`-Verifica -FilmCabina` riprende la salita e il movimento della macchina
per 375 fotogrammi a 30 fps. Il collaudo del cammino usa separatamente
`-ControllaCasa` e la capsula del personaggio.

Con `-Verifica -FilmCinema` la ripresa inizia dall'ingresso con le luci accese.
Per ogni profilo vengono catturati 212 fotogrammi della transizione luminosa e
133 del focus a passo fisso di 30 fps. Sulla copia Astra le due riprese per
telefono sono in `Saved/Foto/Cinema-035-Rifiniture/`, nei file `Luci-e-focus.mp4` e
`Salita-mobile.mp4`. La prima parte dal fotogramma 10, appena si
stabilizza la ricostruzione temporale. Entrambe escludono la guida.
La versione meno compressa della salita è `Salita-e-proiettore.mp4`.

Nelle viste `accesa`, `transizione` e `buio` la camera è immobile. Sui PNG a
1920 × 1080 ho escluso il rettangolo del telo con un margine (da x 680 a
1239, da y 345 a 744). La media dei valori 0,2126 R + 0,7152 G + 0,0722 B
sul resto dell'immagine, in scala 0–255, passa da 43,02 a 9,97 a 0,90 in
alta qualità e da 34,86 a 6,40 a 0,45 in leggera. È una misura del contrasto
dei fotogrammi del corto di prova. Il contributo del telo varia con il film.

i5-14400F, RX 9060 XT, 16 GB. Mediana e p95 in millisecondi, 180 fotogrammi
in tempo reale per vista a 1920 × 1080 prima della scrittura del PNG.
Limite di 60 fps, sala illuminata con video in riproduzione.
In leggero la risoluzione interna è all'80%.

| Profilo | Vista | Gioco | Rendering | GPU | Intervallo |
|---|---|---:|---:|---:|---:|
| Alto | Platea | 1,89 / 2,19 | 7,74 / 9,40 | 15,11 / 15,81 | 16,67 / 16,69 |
| Alto | Palco | 2,41 / 3,10 | 16,84 / 17,98 | 15,71 / 16,46 | 16,69 / 17,71 |
| Leggero | Platea | 1,96 / 2,63 | 4,88 / 7,05 | 12,55 / 13,33 | 16,67 / 16,70 |
| Leggero | Palco | 2,01 / 2,49 | 16,92 / 17,99 | 15,93 / 16,70 | 16,75 / 17,91 |

## Ripetibilità e integrazione

La base include il 034, commit `e8273a3`. Il personaggio della copia locale è
quello del 017, con le 36 forme verificate prima di questa revisione. Nella
versione precedente erano state provate anche le due visite complete della
Stanza 1 e le viste sul microfono. In questa revisione ho ripetuto
il percorso del cinema, i controlli sulle sedute e le riprese in sala.
Ho aggiunto il collaudo delle bobine, del monitor e dei comandi della cabina.

Il piano di collisione per i passi del personaggio nel vano scala rimane
continuo. Per camera e oggetti restano i venti gradini da 24 cm di pedata.
La separazione ha risolto l'arresto riscontrato in risalita con la capsula di
34 cm di raggio. Anche nella corsia centrale ho riscontrato un arresto intermittente
alla risalita nel profilo leggero. Le tre corsie hanno ora, solo per il
personaggio, un piano che passa per i centri delle 28 pedate. Il bordo di
ciascun gradino può differire dalla superficie di appoggio di 8,5 cm. La prova
percorre la corsia centrale nelle due direzioni per due giri consecutivi,
senza riposizionare il personaggio. In entrambi i profili la prima risalita
ha richiesto 14,93 s camminando e la seconda 6,75 s correndo.

Con `-Verifica -ControllaCasa` ho verificato gli 11 varchi e due giri
della nuova scala fra cabina e platea in entrambi i profili. Le quattro
risalite hanno richiesto fra 3,57 e 3,58 s. La ripresa a passo fisso della
scala è stata eseguita nel profilo alto, con un percorso di camera separato.
Nella vista del corridoio di `L_Casa`, esterna al cinema, il profilo leggero
mostra un intervallo mediano di 20,84 ms contro 16,67 ms in alto. Per la sola
vista della proiezione della stessa prova si misurano 16,67 ms in entrambi.

Compilati editor e gioco in Development. Superati i 51 test di VoxShow,
i 64 controlli della pianta e le 4 prove di `Tools/prova_modelli.py`. Il
registro di avvio del comando di test riporta ancora le 14 righe «Condition
failed» già descritte nel 014. Il rapporto finale contiene 51 esiti positivi,
zero errori e zero prove saltate. I comandi per ripetere le verifiche sono
nel README.

### Verifica delle superfici dopo il salvataggio

Al primo caricamento delle riserve 27 modelli avevano tutte le tangenti e
binormali nulle. In UE 5.9 il generatore della riserva ridotta inizializza
gli assi X e Y a zero e richiama `CalcTangents` solo se le tangenti sono
implicite. Per queste sole mesh del cinema `Tools/modelli.py` usa il calcolo
implicito di Nanite e il ricalcolo MikkTSpace sulla riserva. La fodera
dell'anta conserva la geometria integrale e le tangenti esplicite.

Per eliminare gli 89 valori residui ho regolato separatamente il numero di
triangoli di otto riserve, suddiviso le fasce dello zoccolo e separato
le normali dei bordi delle perforazioni della pellicola sul banco.
Durante l'importazione Unreal può ancora segnalare normali e binormali
quasi nulle mentre ricostruisce le mesh. La prova in un secondo processo
legge i dati salvati con Geometry Script. Su 1.436.030 normali dei sorgenti
e 1.139.154 elementi per ciascuno dei tre assi delle riserve il conteggio
dei vettori non finiti o quasi nulli è zero alla tolleranza 0,0001.
La prova controlla anche le opzioni Nanite e istanze dei materiali, lo
spazio colore e la compressione delle texture.

### Raccordo con la [prova dei corridoi](https://github.com/hoffo1987/VoxShow-3D/pull/33)

Il 035 sostituisce scala e cabina del 031 in `L_Casa` e ne conserva
l'ingombro. Il 036 usa `L_Bivio`. Le due prove
restano distinte. All’integrazione servono entrambi gli avvii di
`Tools/demo.ps1` e i comandi e le verifiche di entrambi i rami in
`VoxStudioPreview.cpp` e `.h`. Conservare l'ingresso dal foyer del 036 e
gli avvii diretti della platea e della cabina del 035.

Per la geometria, il parametro `Booth` di `DressVoxCinema` è il centro della
cabina nel riferimento locale della scena. Lo scarto rispetto a
`VoxAuditorium::PlanBooth` trasla anche gradoni, luci e poltrone.
Dopo i venti scalini il varco ai piedi misura 112 cm. Per adattare il volume
del riverbero del 036, il fondo della nuova platea è a −3,60 m e la ribalta
scende a quota pavimento −8,36 m. Verificare anche la zona della rampa,
la corrispondenza fra schermo e cabina e il cammino dal nuovo foyer alla
ribalta e ritorno. Il 035 non modifica le regole della voce.
