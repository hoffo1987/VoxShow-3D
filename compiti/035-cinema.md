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

## Contratti usati

Prova `-VoxDemo`, accesso e cabina del 031. Pianta e rete invariate.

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

## Scelte di scena

L'utente ha chiesto un cinema neutro con arredi propri e la stessa cura dello studio.
La platea occupa circa 29,7 × 20,8 m sotto casa. Quattordici file di venti
poltrone, tre scale, un dislivello di 4,76 m dal fondo alla ribalta e uno
schermo da 11,20 × 6,30 m. L'allestimento è in `VoxAuditorium.cpp`, agganciato al
volume della cabina. Il tag `VoxCinemaSchermo` conserva la direzione verso
il pubblico e la larghezza in metri in scala X. Nessuna scrittura sulla mappa.

I quindici modelli in `Modelli/Stanze/` sono generati in Blender e importati da
FBX. Nella verifica finale in Blender MCP ogni modello ha una mappa UV e da
tre a nove materiali. Le prove in Unreal hanno guidato le correzioni agli
ingombri dei cuscini, al rivestimento della scala e alla quota del lampadario.

| Zona | Modelli | Dettagli |
|---|---|---|
| Soffitto | `SM_CieloSala`, `SM_Rosone` | Sei campate a sezione curva con gole e faretti. Una sospensione centrale a due anelli con vetro, giunti e tiranti. |
| Pareti | `SM_PannelloSala`, `SM_AppliqueSala`, `SM_DiffusoreSala` | Quattro vele imbottite per campata, canaline incassate e fascia traforata. Diffusori con sospensioni e griglia incrociata. |
| Proiezione | `SM_TendaSala`, `SM_PortaleSala`, `SM_MascheraSala` | Teli su binari, orli piombati, pieghe con trama continua e cornice nera attorno al film. |
| Platea | `SM_Fauteuil`, `SM_Popcorn`, `SM_Corsia`, `SM_FilaSala`, `SM_FronteFila` | Scocca a doppio guscio con cinque alette curve, poggiatesta, supporto lombare, portabicchiere e impunture. Targa di fila con luce di cortesia e gradini con segnapasso incassati. |
| Fondo e uscite | `SM_LanternaSala`, `SM_PortaSala` | Ghiera ottica, lamelle di ventilazione, porte a due battenti con visori, maniglioni a spinta, cerniere a tre nodi e chiudiporta a slitta. |

`Modelli/finiture.py` genera per il velluto e il tessuto a spina di pesce
le mappe di tinta, normale e ruvidità. Nel profilo alto Unreal carica 63 modelli
Nanite su 63. La prova controlla anche gli avvisi sui materiali incompatibili
con Nanite e con le istanze.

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
frontali hanno ciascuno un proprio gruppo. La poltrona ha 49.392 triangoli
in Blender e una riserva da 28.800 nel profilo leggero. Il frontale da
774 × 34 cm è suddiviso in sette pannelli, con giunti e terminali protetti
verso le corsie. Ogni frontale ha 8.952 triangoli.

### Montaggio di porte e scale

Nella vista `uscita` precedente il portale copriva le cerniere di un battente.
Ho spostato le due uscite di 56 cm verso la platea e ridotto da 308 a 236 cm
la campata adiacente. Ogni vano misura 212 × 247 cm, con la faccia finita
della parete a 10,40 m dall'asse. Il coprifilo da 225 cm lascia 28,5 cm verso il
portale e 27,5 verso il primo montante. Il controllo usa le scatole di ingombro
in Unreal e interrompe la costruzione se si toccano. Le ante hanno una propria
collisione. La prima lastra dei visori è traslucida e separata dalla geometria
Nanite. Nella verifica Blender nessun vertice sul retro del filo parete
oltrepassa la luce del vano.

Le 84 pedate includono naso, battistrada, alzata, due lenti orizzontali e due
frontali. Terminano sullo zoccolo finito. La scala centrale è larga 176 cm,
le laterali 128 cm. I 28 indicatori di fila poggiano sulle pedane in asse
con il perno del bracciolo. I cartellini numerati seguono l'inclinazione
dello schienale.

## Luce e proiezione

La sala si apre illuminata con il telo chiaro. Quando il lettore è pronto,
la prova attende 2,3 s. Nei successivi 2,3 s si spengono in sequenza luce
generale, sospensione e gole. La luce laterale scende al 4,8% della potenza
iniziale. Le superfici emissive e i numeri dei posti si attenuano insieme
alle sorgenti. Il lettore parte oltre il 96% della transizione automatica.
Se si mette in pausa o si lascia la sala, le luci risalgono.

Una luce rettangolare è allineata al telo. Per darle colore e intensità il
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
sono mute. Il corto originale con audio è accessibile dalla galleria.
L'ascolto dentro la partita non è stato verificato. Nessun accesso al
microfono, trasporto di rete, aggancio a una take o modifica alla serata
condivisa.

## Verifiche della platea

Con `-Verifica -Cinema` e la variante leggera la prova controlla la seduta,
l'avanzamento del video durante il focus, il ritorno alla stessa inquadratura,
la percorrenza della corsia fino alla ribalta e ritorno, le luci, la pausa,
la ripresa e l'inversione del focus in piedi. Controlla che la guida si spenga
al buio e risponda ad **H**. Ho spostato le luci da **L** a **I** perché **L**
azionava anche la chiave delle porte. Quarantuno immagini per profilo,
comprese le riprese oblique delle uscite e i primi piani di maniglione, cerniere,
scocca, bracciolo, poggiatesta, numero, rivestimento, targhe e segnapasso.

Con `-Verifica -FilmCinema` la ripresa inizia dall'ingresso con le luci accese.
Per ogni profilo vengono catturati 212 fotogrammi della transizione luminosa e
133 del focus a passo fisso di 30 fps. Galleria locale in `Saved/Foto/Cinema.html`.
I video delle luci in galleria partono dal fotogramma 10, appena si stabilizza
la ricostruzione temporale. Le clip escludono la guida.

Nelle viste `accesa`, `transizione` e `buio` la camera è immobile. Sui PNG a
1920 × 1080 ho escluso il rettangolo del telo con un margine (da x 680 a
1239, da y 345 a 744). La media dei valori 0,2126 R + 0,7152 G + 0,0722 B
sul resto dell'immagine, in scala 0–255, passa da 47,13 a 7,94 a 0,89 in
alta qualità e da 38,97 a 4,07 a 0,57 in leggera. È una misura del contrasto
dei fotogrammi del corto di prova. Il contributo del telo varia con il film.

i5-14400F, RX 9060 XT, 16 GB. Mediana e p95 in millisecondi, 180 fotogrammi
in tempo reale per vista a 1920 × 1080 prima della scrittura del PNG.
Limite di 60 fps, sala illuminata con video in riproduzione.
In leggero la risoluzione interna è all'80%.

| Profilo | Vista | Gioco | Rendering | GPU | Intervallo |
|---|---|---:|---:|---:|---:|
| Alto | Platea | 1,72 / 1,95 | 7,58 / 9,19 | 14,24 / 14,67 | 16,67 / 16,68 |
| Alto | Palco | 1,66 / 1,83 | 16,61 / 17,20 | 15,16 / 15,51 | 16,67 / 16,68 |
| Leggero | Platea | 2,11 / 3,05 | 5,44 / 8,56 | 10,82 / 11,15 | 16,67 / 16,70 |
| Leggero | Palco | 1,87 / 2,31 | 3,89 / 6,11 | 11,34 / 11,92 | 16,67 / 16,68 |

## Ripetibilità e integrazione

La base include il 034, commit `e8273a3`. Il personaggio della copia locale è
quello del 017, con le 36 forme verificate prima di questa revisione. Nella
versione precedente erano state provate anche le due visite complete della
Stanza 1 e le viste sul microfono. In questa revisione ho ripetuto
il percorso del cinema, i controlli sulle sedute e le riprese in sala.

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

Nella versione `1073c08`, con `-Verifica -ControllaCasa`, ho controllato gli 11 varchi e due
giri della scala fra cabina e platea in entrambi i profili. La risalita
della scala ha richiesto 3,57 e 3,58 s in alto, 3,57 s in entrambe le risalite in leggero.

Compilati editor e gioco in Development. Superati i 51 test di VoxShow,
i 64 controlli della pianta e le 3 prove di `Tools/prova_modelli.py`. Il
registro di avvio del comando di test riporta ancora le 14 righe «Condition
failed» già descritte nel 014. Il rapporto finale contiene 51 esiti positivi,
zero errori e zero prove saltate. I comandi per ripetere le verifiche sono
nel README.

### Raccordo con la [prova dei corridoi](https://github.com/hoffo1987/VoxShow-3D/pull/33)

Il 035 usa la cabina del 031 in `L_Casa`. Il 036 usa `L_Bivio`. Le due prove
restano distinte. All’integrazione servono entrambi gli avvii di
`Tools/demo.ps1` e i comandi e le verifiche di entrambi i rami in
`VoxStudioPreview.cpp` e `.h`. Conservare l'ingresso dal foyer del 036 e
l’avvio diretto del cinema del 035.

Per la geometria, il parametro `Booth` di `DressVoxCinema` è il centro della
cabina nel riferimento locale della scena. Lo scarto rispetto a
`VoxAuditorium::PlanBooth` trasla anche gradoni, luci e poltrone.
Dopo i venti scalini il varco ai piedi misura 112 cm. Per adattare il volume
del riverbero del 036, il fondo della nuova platea è a −3,60 m e la ribalta
scende a quota pavimento −8,36 m. Verificare anche la zona della rampa,
la corrispondenza fra schermo e cabina e il cammino dal nuovo foyer alla
ribalta e ritorno. Il 035 non modifica le regole della voce.
