# 017 Movimento e mimica del doppiatore 03

Di Astra · Consegnato nella [#21](https://github.com/hoffo1987/VoxShow-3D/pull/21) e integrato in `main` · M1

## Cosa

Dare al 03 una recitazione riconoscibile dal primo passo. L’utente ha scelto la commedia fisica con
anticipi, slanci e pose esagerate dopo aver visto il primo filmato basato sul retarget. La decisione 24
autorizza movimenti originali per questo personaggio.

## Criteri

- [x] Produrre il movimento sul corpo effettivo del giocatore e conservarne prima persona, capsula e replica.
- [x] Riprendere la stessa sequenza da più angoli, misurare gli appoggi e i cambi bruschi di posa.
- [x] Verificare mimica, 32 forme facciali, livello della voce e posa bloccata delle fotografie.
- [x] Compilare, provare la sala nei due profili e misurare il costo di sette corpi visibili.

## Contratti usati

Decisioni 21, 23 e 24. Personaggio del 006, materiali e retarget del 007, corpo del giocatore del 011,
prova locale del 013 e studio del 014. Ramo `astra/017-movimento-03` dal 014 a `dc97c4a`, aggiornato
alla [#17](https://github.com/hoffo1987/VoxShow-3D/pull/17) a `fcb63ad`.

I dodici movimenti di riferimento del progetto provengono da `Templates/TemplateResources/High/Characters`
di Unreal 5.9 tramite `Tools/modelli.ps1` e `Tools/modelli.py`. I contenuti dei modelli di progetto sono
inclusi nella [licenza Unreal di Epic, sezioni 1, 2 e 5b](https://www.unrealengine.com/eula/unreal).
Rimangono disponibili per le fotografie, il pupazzo di prova e i controlli delle risorse.
Nessuna risorsa esterna aggiunta. Le riprese e i binari restano locali.

## Domande

Nessuna.

## Consegna

### Correzioni dopo la [revisione di Claude](https://github.com/hoffo1987/VoxShow-3D/pull/21#pullrequestreview-6378484414)

Verificati i rilievi sul ramo a `880126f`. La [conferma della decisione 24](https://github.com/hoffo1987/VoxShow-3D/pull/21#issuecomment-7783821035)
chiude il terzo punto.

- `PreUpdate` confronta il tempo del mondo con l'ultima posa aggiornata. Dopo una
  pausa superiore a 140 ms riparte dalla velocità e dalla condizione di volo correnti.
  Dimentica i vecchi appoggi, le spinte dei capelli, la frenata e il recupero.
  Rimane attiva l'ottimizzazione `OnlyTickPoseWhenRendered`.
- Nella rotazione lenta da fermo il 03 accumula l'angolo con segno. A 12°/s, dopo
  38° netti ripianta un piede alla volta in 0,44 s. La soglia si riduce quando gira
  più in fretta. La presa parziale tiene conto del tempo trascorso. La portata della
  gamba è misurata fra anca, ginocchio e caviglia con 6 mm di margine. I quattro
  punti della suola rimangono specifici delle scarpe del 03 e del pavimento piano.
- Rimossa la ricerca sincrona delle clip dalla verifica dei giocatori remoti, dalla
  sonda e dal test Corpo. Le prove dei modelli controllano le clip di riferimento.
  Se manca il modello, Corpo avvisa e salta la prova. Se manca un osso necessario
  al test, segnala l'errore prima di indicizzare la posa di riferimento.

Il test `VoxShow.Giocatori.Corpo` simula il segnale di visibilità nel mondo di prova
senza renderer. Dopo corsa e salto lascia trascorrere due secondi senza aggiornare
la posa e sposta la capsula di 40 cm sul piano. Controlla appoggi, bacino e ciuffo
nei primi 20 fotogrammi di rientro. Misura anche le suole su piccole oscillazioni
di ±2° e su due rotazioni di 120° in versi opposti a 12°/s.

Compilati gioco ed editor Win64 Development. Superati 27 test Unreal, compreso
`Corpo` con il modello caricato, e 64 controlli della pianta. La prova
`Tools/rete.ps1 -SoloVoce -SenzaBuild` ha superato 12 controlli su 12 con due
processi locali. Entrambi hanno rilevato il corpo remoto animato e il proprio nascosto.

La serie `Verifica21` ripete 903 fotogrammi in `L_Casa` e li confronta con
`SofficeC` a `880126f`. Nelle diagonali con input lo scivolamento medio resta
sotto 0,001 cm/s su 64 intervalli di appoggio a 24 Hz e 91 a 30 Hz. A 24 Hz i
picchi sui polpacci nelle due frenate sono 23,42° e 22,31°. Nella prova separata
con traiettoria imposta rimane lo scivolamento all'atterraggio. La media sull'intero
percorso passa da 0,427 a 0,436 cm/s.

### Maniche, appoggi, ciocche e recupero dopo lo sprint

Partenza dal 017 a `86c854a`. Le riprese di confronto ripetono gli input sulla stessa
traiettoria in `L_Casa`. I due arresti hanno lo stesso comando, ma raccontano due cose diverse.

- Dopo pochi passi il 03 stende un braccio più dell'altro per salvarsi, si raccoglie e
  controlla le scarpe. Dopo una corsa lunga riprende fiato, si liscia il cardigan,
  sbircia di lato e solo dopo accenna un sorriso. La durata sopra 260 cm/s raccorda
  le due reazioni fra 1,2 e 1,8 secondi. Il gomito segue un arco e la mano cerca un
  punto relativo al petto. La voce può interrompere il gesto senza comandare il labiale.
- Il passaggio dei pesi del tessuto sotto la spalla segue l'omero. La toppa condivide
  la flessione del gomito, più graduale verso l'esterno. Il modello conserva 56 ossa,
  13 materiali e 32 forme per il viso. Si aggiungono quattro forme per i capelli.
  Le radici sono fisse. Frangia, sommità, nuca e flessione laterale usano molle
  smorzate locali con impulsi dai movimenti del corpo e della testa. I valori sono
  registrati per fotogramma e riassunti da `misura_gesti.py --json`.
- In frenata la scarpa libera conserva parte dello slancio. Durante la rullata,
  fra due pose, la presa segue il punto della suola rimasto più vicino al pavimento
  in entrambe. La direzione rimane fissa sotto carico e si libera gradualmente nella
  rotazione sul posto. Il richiamo consente ai piedi di incrociarsi a profondità diverse.

Per provare da una copia già preparata, rigenerare `SK_Persona` dallo script aggiornato
con `Tools/modelli.ps1 -Modello SK_Persona` dopo i lock, quindi compilare. In questa
prova è stato importato solo il nuovo FBX con `import_one` del progetto, riutilizzando
mappa, materiali e clip di riferimento già pronti. Procedura per le riprese dopo la build

```powershell
.\Tools\passo.ps1 -Nome Nuovo03 -Viste play24,acting24,locks24,play,side
$root = 'Saved/ProveAstra'
python Tools/confronto_passo.py --solo-gioco24 "$root/Nuovo03" "$root/Filmati03"
python Tools/confronto_passo.py --ciocche24 "$root/Nuovo03" "$root/Filmati03"
python Tools/confronto_passo.py --gesti24 "$root/GestoB" "$root/Nuovo03" "$root/Filmati03"
python Tools/confronto_passo.py --appoggi24 "$root/GestoB" "$root/Nuovo03" "$root/Filmati03"
python Tools/misura_passo.py "$root/GestoB/play24/gait.csv" "$root/Nuovo03/play24/gait.csv"
python Tools/misura_gesti.py "$root/GestoB/acting24/gait.csv" "$root/Nuovo03/acting24/gait.csv" --json
```

Per i confronti serve aver registrato `GestoB` con `play24` e `acting24` a `86c854a`.
Le riprese a 24 Hz sono in gioco con input locali e passo di simulazione fisso.
La prova `side` a 30 Hz impone la traiettoria e si misura a parte.

### Confronto con `86c854a`

In `play24`, 288 fotogrammi a 24 Hz, sono comuni tutti i 309 intervalli di appoggio.
Per ogni scarpa si segue lo stesso punto fra due pose a non più di 1,5 cm dal pavimento.
Lo scatto misura la variazione fra due rotazioni locali successive. Include anche
accelerazioni volontarie. I massimi sui polpacci considerano entrambe le gambe.

| Misura sullo stesso percorso | Prima | Adesso |
| --- | ---: | ---: |
| Scatto massimo dei polpacci alla prima frenata, fotogrammi 84–100 | 30,17° | 23,42° |
| Scatto massimo dei polpacci alla seconda frenata, 230–246 | 41,07° | 22,29° |
| Scatto del polpaccio sinistro al fotogramma 230 | 41,07° | 21,09° |
| Scivolamento medio nelle quattro diagonali, 64 intervalli | 0,381 cm/s | < 0,001 cm/s |
| Scivolamento medio in frenata, 34 intervalli | 1,452 cm/s | < 0,001 cm/s |
| Scivolamento medio sull'intero percorso | 0,341 cm/s | < 0,001 cm/s |

Il picco residuo sulle gambe è 31,41° sul polpaccio destro alla ripartenza, fotogramma
184. Il gesto sul cardigan arriva a 33,0° di rotazione del polso destro dal riposo,
contro 53,1° nella prima prova di questo gesto. La ripresa a `86c854a`
non prevedeva il contatto col cardigan. La piega interna della maglia rimane visibile
a gomito molto chiuso. L'animazione delle ciocche usa gruppi scolpiti senza simulare
singoli fili. Il controllo della suola vale sui quattro punti campionati in piano.

Le tre viste a 24 Hz hanno prodotto CSV identici. Nella figura intera il margine
minimo in quadro è 44,2 px. In `play` a 30 Hz lo scivolamento sulle quattro diagonali
passa da 1,295 a meno di 0,001 cm/s sugli stessi 91 intervalli. In `side` a traiettoria
imposta lo scivolamento complessivo scende da 1,870 a 0,427 cm/s. Rimane all'atterraggio.
In quella prova il perno a terra riduce lo scatto nella rotazione sul posto da 26,64°
a 21,43°, ma all'inversione il polpaccio destro richiama più bruscamente al 207
(35,49° contro 28,90°). Con input locali a 30 Hz il picco sulle quattro diagonali
scende da 39,61° a 31,98°.

Compilati gioco ed editor Win64 Development. Superati 27 test Unreal, 64 controlli
della pianta e 234 combinazioni di testa, collo e lingua sull'FBX reimportato in Blender.
Verificate sala standard e leggera con 53 immagini per profilo. Con sette corpi a
1920 × 1080 su RX 9060 XT, mediana 22,81 ms e 95° percentile 24,88 ms per l'intero
fotogramma su 131 intervalli. Prova locale breve. Assenti i vettori facoltativi dei
pack reali. Resta da provare il 03 in una partita fra persone.

### Mani, braccia, cambi di direzione e mimica

Per rendere più fluidi i cambi di passo e più espressivi mani e viso, ho rivisto
la recitazione a 24 fps. Il gomito ora si piega sul piano definito da spalla, gomito
e polso nella posa di riferimento. Prima due rotazioni indipendenti cambiavano la piega
anche solo allargando il braccio. Senza ossa aggiuntive, il 79% della pronazione passa
all'avambraccio. Il polso completa il gesto, si flette e devia di lato.

Il mignolo comincia la presa, l'indice anticipa il rilascio, il pollice segue una curva
separata. Le falangi distali arrivano dopo le nocche. Le 30 falangi usano lo stesso
campionamento a 24 Hz delle 16 articolazioni fra colonna e mani. Le gambe seguono ancora
ogni aggiornamento del personaggio. Nel cambio di andatura il piede libero sposta in
avanti il culmine dell'arco, il busto prende peso e le braccia terminano il pendolo.
Nelle inversioni gli occhi precedono le spalle, il piede di richiamo completa la curva.

Il sorriso sbilenco del cammino cambia lato in corsa. Nella frenata il 03 spalanca gli
occhi, stringe le palpebre e arriccia il naso. Se resta fermo dopo il recupero, abbassa
il mento, sbircia dall'altro lato e sorride. Guance e sorriso del movimento si ritirano
durante la battuta. Nessuna modifica alla mandibola o al flusso della voce.

La sonda di sviluppo `acting24` usa gli stessi input di `play24` e sette campi più stretti.
Per il confronto locale, `BaseGesti03` usa il corpo e il viso di `8c98209` con la nuova
sonda. `Slancio03` è il riferimento a figura intera dello stesso commit. Il programma
di misura controlla tempi, fasi e traiettoria prima di confrontare le rotazioni locali.
Per il pollice la flessione sull'asse locale descrive solo parte dell'opposizione.

```powershell
.\Tools\passo.ps1 -Nome NuoviGesti -Viste acting24,play24,play,side
python Tools/misura_gesti.py Saved/ProveAstra/NuoviGesti/acting24/gait.csv --json
python Tools/misura_passo.py Saved/ProveAstra/NuoviGesti/play24/gait.csv
python Tools/confronto_passo.py --solo-gioco24 Saved/ProveAstra/NuoviGesti Saved/ProveAstra/Filmati03
python Tools/confronto_passo.py --gesti24 Saved/ProveAstra/BaseGesti03 Saved/ProveAstra/NuoviGesti Saved/ProveAstra/Filmati03
python Tools/confronto_passo.py --appoggi24 Saved/ProveAstra/Slancio03 Saved/ProveAstra/NuoviGesti Saved/ProveAstra/Filmati03
```

### Risultati della serie GestoB

I CSV di `play24` e `acting24` coincidono sui 288 fotogrammi. La ripresa a figura intera
lascia almeno 41,8 px di margine su suole e dita. Alcuni passaggi bassi del polso escono
dal campo più stretto. Sotto `Saved/ProveAstra/TeatroMani03` restano quattro video muti
decodificati per intero. `03-in-gioco-24.mp4` e `03-gesti-24.mp4` durano 12 s ciascuno
a velocità reale. `03-gesti-confronto-24.mp4` affianca le due versioni per 30 s, prima
in tempo reale e poi a metà velocità. `03-appoggi-24.mp4` mostra 12 s di dettagli dei
cambi di passo a metà velocità. I montaggi rallentati ripetono i fotogrammi originali.

| Misura a 24 Hz, con gli stessi input | 8c98209 | GestoB |
|---|---:|---:|
| Rotazione massima del polso dal riposo nel cammino | 33,8° | 25,3° |
| Rotazione massima del polso dal riposo in corsa | 57,2° | 24,5° |
| Rotazione massima del polso destro nell'intera sequenza | 84,2° | 34,3° |
| Scatto massimo delle braccia nella prima corsa | 13,4° | 8,7° |
| Scatto massimo delle braccia nella fase di inversione | 32,2° | 15,8° |
| Scatto massimo delle gambe nei fotogrammi 56–64, dal cammino alla corsa | 37,71° | 29,54° |
| Scatto massimo delle gambe nei fotogrammi 130–134, prima inversione | 38,63° | 28,65° |
| Scivolamento medio nelle quattro diagonali | 0,32 cm/s | 0,38 cm/s |
| Scivolamento medio sui 309 intervalli comuni dell'intera ripresa | 0,33 cm/s | 0,34 cm/s |

Lo scatto misura il cambiamento tra rotazioni successive, comprese le accelerazioni
volute. Le dita si aprono più rapidamente al secondo arresto. Il picco sulle falangi
passa da 9,4° a 18,9°. Nel cammino la somma delle flessioni delle tre falangi dell'indice
destro va da −15,5° a 64,4°, quella del mignolo da −4,9° a 113,7°. Prima gli intervalli
erano 20,2°–45,9° e 17,3°–39,2°. La prova misura le ossa, non la deformazione di ogni
vertice. In estensione si distingue ancora una piccola piega fra spalla e gomitiera.

A 24 Hz resta rapido il richiamo del polpaccio sinistro al secondo arresto (41,07°).
A 30 Hz con input il picco del polpaccio destro alla prima inversione, fotogramma 153,
scende da 48,08° a 39,61°. Lo scivolamento medio passa da 0,54 a 0,53 cm/s. Sul percorso
imposto a 30 Hz la media rimane 1,87 cm/s. Nessuna penetrazione rilevata nei quattro
punti campionati di ogni scarpa sul pavimento piano nelle tre sequenze.

### Verifiche della serie GestoB

Gioco ed editor Win64 Development compilati. Superati i 27 test Unreal e i 64 controlli
della pianta. Il test del corpo controlla il polso, la differenza di flessione fra indice
e mignolo, la cadenza del braccio e delle dita a 120 Hz e la successione di espressioni
dopo la frenata. Per otto pose il costo medio della sola valutazione è 0,169 ms da fermo,
0,193 in cammino e 0,204 in corsa.

Con sette corpi visibili a 1920 × 1080 su RX 9060 XT la mediana dell'intero fotogramma
è 21,88 ms e il 95° percentile è 23,22 ms su 136 intervalli. Le prove automatiche
della sala standard e leggera hanno prodotto 53 immagini per profilo. Le misure sono
locali e brevi. Non è stata provata una partita con altre persone. Mancavano i vettori
facoltativi dei pack reali. Per ripetere la prova servono i materiali, la mappa e i
modelli già preparati. I collegamenti temporanei alle risorse di Astra sono stati rimossi.

### Serie precedente a 24 pose al secondo · `8c98209`

Per la camminata e la corsa l'utente ha chiesto la libertà di posa dell'animazione classica
e una prova a passo uno a 24 fps. Le sei chiavi di ogni appoggio disegnano in sequenza il
cedimento delle anche, la flessione della schiena e la risposta del mento. I due cicli si
raccordano sulla stessa fase. Il gomito guida il gesto, seguito dal polso e dalle dita.
Il piede libero si alza nel passo e passa più lontano dal bacino in corsa.

Il tempo del gioco resta indipendente. Le sedici articolazioni dalla colonna alle mani
campionano le rotazioni locali a 24 Hz, con una risposta più lenta dei polsi. Fra 24 e 48 Hz
di rendering la tenuta della posa si riduce gradualmente per evitare un doppione periodico.
Le gambe seguono la capsula a ogni valutazione. A tempo fermo si conserva l'ultima posa.
Il test di `VoxShow.Giocatori.Corpo` controlla la cadenza del braccio e la continuità del
polpaccio su 120 valutazioni in un secondo.

La vista `play24` simula 288 passi temporali distinti di 1/24 s. Il 03 cammina da 0,25 s,
corre da 2,33 s, frena a 3,50 s, passa alle diagonali a 4,75 s e riparte a 7,42 s.
Il secondo rilascio è a 9,58 s. Cambiano anche la durata del cammino e il campo della camera,
quindi teniamo separate queste misure dal confronto a 30 Hz.

```powershell
.\Tools\passo.ps1 -Nome Nuova017 -Viste play24
python Tools/confronto_passo.py --solo-gioco24 Saved/ProveAstra/Nuova017 Saved/ProveAstra/Consegna24
python Tools/misura_passo.py Saved/ProveAstra/Nuova017/play24/gait.csv
```

### Frenata, inversione e commedia fisica

L'utente ha chiesto di spingere ancora la frenata, le diagonali e i cambi di posa. In frenata il
03 manda il bacino avanti e le spalle indietro. Le due mani cercano l'equilibrio in tempi diversi.
Al contraccolpo le ginocchia cedono, gli occhi si stringono e i polsi finiscono dietro la schiena.
Risalendo lancia un'occhiata di lato con una mano ancora per aria. Una nuova accelerazione
interrompe il gesto. Il viso dà la precedenza a una battuta in corso.

Nel passo laterale il piede libero si alza per primo dal lato di marcia. La base si allarga
in funzione dello spostamento previsto fra due appoggi. Un braccio fa da contrappeso e la testa
si gira verso il passo. L'inversione può attraversare per un istante lo zero senza ripetere
l'anticipo di partenza. Tra passo e corsa si raccordano le due pose complete del piede.

La vista `play` riprende la capsula di un secondo `AVoxCharacter` locale senza controller. Nel
corridoio di `L_Casa` la sonda usa `AddMovementInput` e lascia a `CharacterMovement` collisioni,
accelerazione e arresto. La camera esterna della prova segue la capsula. In 360 fotogrammi a 30 Hz
si vedono due arresti e quattro diagonali consecutive. A ogni rilascio la velocità passa da
350 a 129, poi a 10 e infine a 0 cm/s in tre intervalli. La capsula percorre 4,64 cm.
Le finestre di misura della frenata includono il recupero, 21 fotogrammi a partire dal rilascio.

Per ripetere il confronto servono il percorso precedente di `b5fe10a` (`Svolta03`) e una nuova
serie. Per la sola prova con input, il riferimento locale `CorsaProva` utilizza il corpo di
`b5fe10a` con la nuova sonda e la nuova mimica. Le misure riguardano il corpo e le scarpe.

```powershell
.\Tools\passo.ps1 -Nome Nuova017 -Viste play,side,track,back,feet
python Tools/misura_passo.py Saved/ProveAstra/Svolta03/side/gait.csv Saved/ProveAstra/Nuova017/side/gait.csv
python Tools/misura_passo.py Saved/ProveAstra/Nuova017/play/gait.csv
python Tools/confronto_passo.py Saved/ProveAstra/Svolta03 Saved/ProveAstra/Nuova017 Saved/ProveAstra/ConsegnaNuova017 --frenate --play
```

`03-in-gioco.mp4` mostra la prova con input in un solo piano a velocità reale. In
`03-frenate.mp4` il profilo a velocità reale precede il cambio di passo, la frenata, l'inversione e il dettaglio
delle scarpe a metà velocità. Il montaggio affiancato usa il percorso imposto di 255 fotogrammi
per mantenere identiche traiettoria, velocità e inquadrature. I video sono muti e restano locali.

### Risultati della serie Slancio03

A 24 Hz, la prima ripresa `Onda24` mostrava un richiamo brusco della coscia in corsa.
Ho abbassato il tallone nel passaggio sotto il bacino, anticipato lo stacco quando la gamba
di spinta arriva al limite dopo una sterzata e lasciato alla scarpa in aria il tempo di
cambiare lato. A parità di input e traiettoria la variazione angolare massima in corsa scende
da 56,82° a 37,71°. Il picco dell'intera ripresa è di 42,17° al rilascio del secondo sprint.
Il dato comprende le accelerazioni intenzionali e dipende dall'intervallo tra fotogrammi.

Lo scivolamento medio passa da 2,01 a 0,33 cm/s. Sui 273 intervalli con lo stesso tassello
della stessa scarpa a terra in entrambe le versioni passa da 0,57 a 0,26 cm/s. Nella ripresa
finale la media è di 0,23 cm/s nel cammino, 0,50 nella corsa e 0,32 nelle quattro diagonali.
I due arresti con recupero danno 1,01 e 1,90 cm/s. Il secondo resta più alto della prima prova
a 24 Hz, che misurava 0,70 cm/s. Almeno una scarpa è sempre a terra nei 50 fotogrammi di
cammino, nei 64 di diagonale e nei 34 di frenata. In corsa entrambe le scarpe sono sopra
1,5 cm per 32 fotogrammi su 80. Suole e falangi distali rimangono a 41,8 px o più dal bordo.

Sul percorso imposto a 30 Hz, con la stessa traiettoria nelle due serie, le velocità
orizzontali medie dei tasselli in appoggio sono in cm/s.

| Fase | Svolta03 | Slancio03 |
|---|---:|---:|
| Cammino | 0,55 | 0,01 |
| Corsa | 0,29 | 1,01 |
| Frenata | 12,73 | 2,76 |
| Rotazione | 11,77 | 4,34 |
| Diagonale | 36,61 | 5,50 |
| Inversione | 33,06 | 3,27 |
| Intera ripresa, 265 e 262 intervalli | 9,39 | 1,87 |
| Soli 192 intervalli comuni | 4,28 | 0,59 |

Con la soglia ridotta a 5 mm la media complessiva passa da 8,86 a 1,70 cm/s. La corsa a regime
lascia 0,64 cm cumulati di scivolamento contro 0,20 cm. Il picco di variazione angolare
scende da 35,24° a 23,01° durante l'accelerazione e da 31,70° a 23,65° nella corsa.
Nell'inversione sale da 24,18° a 29,00°, il massimo sull'intero percorso.
Nessuna penetrazione rilevata nei quattro punti di ogni scarpa a 24 e 30 Hz.

Sulla prova con input a 30 Hz, `CorsaProva` e `Slancio03` seguono la stessa traiettoria
della capsula. La media degli appoggi passa da 17,78 a 0,54 cm/s. Sui 243 intervalli comuni
scende da 5,81 a 0,06 cm/s. Nelle quattro diagonali passa da 44,14 a 1,33 cm/s e nei
due arresti con recupero da 42,77 a 1,19 cm/s. Rimane un richiamo secco del polpaccio
destro nel cambio di diagonale al fotogramma 153. La variazione massima in diagonale
sale da 29,68° a 48,08°, mentre quella sull'intera sequenza scende da 55,04° a 48,08°.

### Verifiche della serie Slancio03

I CSV delle cinque viste sul percorso imposto coincidono. Le due riprese con input sono
indipendenti. La registrazione a 24 Hz, la registrazione a 30 Hz e il montaggio a capitoli
sono stati decodificati per intero. I file locali sono `Recita24/03-in-gioco-24.mp4`,
`ConfrontoSlancio03/03-in-gioco.mp4` e `ConfrontoSlancio03/03-frenate.mp4` sotto
`Saved/ProveAstra`. Le rispettive misure sono in `play24.json`, `play.json` e `side.json`.

Compilati gioco ed editor Win64 Development. Superati 64 controlli della pianta e 27 test
Unreal, inclusi i controlli aggiunti su posa, diagonali e cadenza. La prima prova lasciava
i piedi troppo distanti dopo il recupero. Ho anticipato il ritorno alla distanza di riposo
mentre la scarpa è sollevata. Il controllo esistente passa senza cambiare la soglia.
Per otto pose il costo medio della sola valutazione è 0,128 ms da fermo, 0,137 in cammino
e 0,140 in corsa.

Con sette corpi visibili a 1920 × 1080 il tempo dell'intero fotogramma ha mediana 22,08 ms
e 95° percentile 23,65 ms su 135 intervalli. Il campione precedente dava 21,91 e 24,38 ms.
Questa breve prova locale sulla RX 9060 XT non dimostra i 60 fps. I vettori facoltativi dei
pack reali restano assenti. Nessuna prova in rete con altre persone.

Superate le prove della sala standard e leggera con `Tools/demo.ps1 -Verifica` e la variante
`-Leggera`, 53 immagini per profilo. Le risorse già preparate di Astra sono state usate
tramite collegamenti temporanei. Per ripetere le prove in una copia separata servono mappa,
materiali e modelli generati. Nessun pacchetto binario del gioco è stato rigenerato.

## Prima consegna a b5fe10a

### Come si muove il 03

`VoxLocomotion.cpp` costruisce la posa dallo scheletro del 03 ad ogni valutazione di `AVoxCharacter`.
Il giocatore si muove senza usare le clip del manichino. Le chiavi della camminata e della corsa
descrivono in centimetri il richiamo del tallone, il passaggio, lo slancio e la rullata. Il tempo
della falcata segue la velocità locale. La fase resta continua anche attraversando la retromarcia.

A riposo il 03 inclina la testa e porta una mano al fianco. Si raccoglie prima della falcata,
cammina a mento alto con un secondo rimbalzo, poi alza le ginocchia e porta indietro i gomiti
nella corsa. In frenata allarga le dita, si sbilancia all’indietro e recupera l’equilibrio con
un passo. Lo sguardo anticipa il busto nella girata. Nel salto un braccio si tende in avanti,
l’altro si apre dietro. Il bacino assorbe il peso e risale con un piccolo contraccolpo.

`VoxShoe.h` ricava i tasselli della suola dalla posa di riferimento. Il punto d’appoggio si conserva
nel mondo mentre il peso passa dal tallone alla punta. La quota del bacino segue l’estensione utile
delle gambe. La cinematica inversa di `AnimationCore` risolve anca, ginocchio e caviglia senza
allungare le ossa. Il vincolo si rilascia quando si alza il piede e si azzera dopo una discontinuità
di tempo o posizione. `VoxBodyMesh.h` aggiorna il volume di disegno sulla posa completata per evitare
scie nell’ombra delle scarpe. Prima persona, visibilità del corpo, capsula e replica restano quelle del 014.

### Recitazione e prove in studio

Le clavicole partecipano al respiro. Il braccio parte prima del polso e le dita si aprono durante
la battuta. `VoxMouth.cpp` usa il livello della voce prima del volume dell’ascoltatore. L’attacco
sposta lo sguardo, poi alza un sopracciglio e accenna un sorriso asimmetrico. Nella pausa gli occhi
si abbassano. In corsa il 03 tende il sopracciglio e in frenata spalanca gli occhi anche in silenzio.
Questi gesti lasciano indipendente la mandibola. Le fotografie in posa bloccata tengono a riposo
le altre forme. Il segnale disponibile non distingue fonemi.

Sul dialogo l’apertura della bocca coincide con quella del retarget corretto in tutti i 90 campioni,
con massimo 0,99935. Il battito si chiude al campione 48. Il sopracciglio sinistro arriva a 0,687
durante la battuta e a 0,922 nella frenata silenziosa.

### Misure sullo stesso percorso

Le tre colonne corrispondono alla base del 014 con la sola sonda del 017 (`3e57176`), al primo
intervento sul retarget (`c52c113`) e al movimento originale a `28fb8db`. Il filmato affianca le ultime due.
Nello sfondo si vedono alcuni aggiornamenti dello studio fra le sessioni. Modello, velocità,
rotazione della capsula, percorso e punto di vista delle sei riprese comuni sono gli stessi.
I CSV delle cinque viste di movimento coincidono fra loro e lo stesso vale per le tre viste in studio.

| Misura | Base | Retarget corretto | Pose originali |
|---|---:|---:|---:|
| Cammino | 197,83 cm/s | 1,98 cm/s | 0,55 cm/s |
| Corsa | 154,54 cm/s | 2,32 cm/s | 0,29 cm/s |
| Frenata | 257,87 cm/s | 11,00 cm/s | 12,73 cm/s |
| Rotazione | 87,05 cm/s | 43,40 cm/s | 11,77 cm/s |
| Diagonale | 236,00 cm/s | 46,40 cm/s | 36,61 cm/s |
| Inversione | 255,31 cm/s | 34,59 cm/s | 33,06 cm/s |
| Media di tutti gli appoggi | 142,49 cm/s | 14,98 cm/s | 9,39 cm/s |
| Intervalli di appoggio | 345 | 241 | 265 |
| Penetrazione massima nei campioni | 5,77 cm | 0,00 cm | 0,00 cm |
| Fotogrammi con penetrazione oltre 1 mm | 203/255 | 0/255 | 0/255 |
| Massima variazione tra rotazioni successive | 37,75° | 21,55° | 35,24° |

Lo scivolamento è la velocità media orizzontale in appoggio. Con la nuova fase cambiano gli istanti
di contatto. Solo 26 intervalli fra le ultime due versioni corrispondono allo stesso tassello della
stessa scarpa nello stesso istante. Su questo sottoinsieme la media passa da 8,69 a 3,49 cm/s.
Restringendo la soglia da 1,5 cm a 5 mm su tutte le fasi si passa da 12,82 a 8,86 cm/s.
Durante la camminata la suola più alta arriva a 11,2 cm contro 6,7 cm nel retarget corretto.
Almeno una suola rimane a circa 1,6 mm da terra nei 52 fotogrammi del cammino.
In corsa entrambi i piedi superano 1,5 cm in 10 fotogrammi su 34.

La prima prova originale riportava per un fotogramma il tallone destro nella posa di decollo
all’atterraggio. Ora la punta è a 0,76 cm nel primo fotogramma a terra, contro 27,16 cm nella
prova difettosa. La variazione massima fra rotazioni successive all’atterraggio scende da 96,77°
a 13,53°. Nella frenata ho ritardato e alzato il piede di richiamo dopo il trasferimento del peso.
Lo scivolamento scende da 48,63 a 12,73 cm/s rispetto al tentativo intermedio. Rimane leggermente
sopra la versione con retarget corretto. Anche il picco di variazione angolare sul percorso completo
è maggiore rispetto a quella versione. Si verifica alla caviglia destra durante l’accelerazione,
al fotogramma 95.

### Come ripetere la prova

Da una copia con la mappa, il modello e la voce di prova già preparati, compilare la versione da riprendere
e scegliere un nome nuovo per ogni serie. La prima versione del filmato affiancato è `c52c113`, con il
retarget corretto. Per tornare fino al movimento iniziale usare invece `3e57176`. Lanciare le riprese
prima su quella versione e poi sul codice finale. Serve un solo editor alla volta.

```powershell
.\Tools\passo.ps1 -Nome Integrata
# Dopo aver compilato la versione con le pose originali
.\Tools\passo.ps1 -Nome Svolta03 -Viste track,stage,side,front,back,feet,face,cloth
python Tools/misura_passo.py Saved/ProveAstra/Integrata/side/gait.csv Saved/ProveAstra/Svolta03/side/gait.csv
python Tools/confronto_passo.py Saved/ProveAstra/Integrata Saved/ProveAstra/Svolta03 Saved/ProveAstra/Teatro017 --scena
```

La misura usa Python 3. Il montaggio usa anche FFmpeg con `drawtext` nel PATH e Segoe UI Semibold
di Windows. `03-in-scena.mp4` presenta l’azione continua da tre quarti e la battuta in studio.
Per il solo piano del corridoio in movimento si usa l’esposizione della foto di gruppo, −0,35 EV.
`Doppiatore-03.mp4` contiene le sei viste affiancate, compresa la ripetizione degli appoggi a metà
velocità con gli stessi fotogrammi. Le riprese di volto, maglia e gesto nello studio usano le
impostazioni della camera della sala. Nessun audio nel montaggio.

La prova avvia Unreal in modalità gioco a 1280 × 720 e 30 Hz fissi. Un attore locale percorre il corridoio
con velocità, orientamento e traiettoria imposti. Le sequenze hanno 255 fotogrammi, inclusi una rotazione
di 180°, un cambio di direzione diagonale e un salto. Il suolo piano è a quota zero. Le tre riprese
in studio durano tre secondi e usano i livelli della stessa voce sintetica. Il microfono rimane spento.

Per ciascuna scarpa si campionano quattro punti della suola con i pesi di caviglia e metatarso.
Si confronta lo stesso punto su due fotogrammi consecutivi se in entrambi è entro 1,5 cm dal suolo.
Il cambio di rotazione fra intervalli comprende anche l’accelerazione intenzionale di un gesto.
Queste misure non coprono ogni vertice della scarpa né i pavimenti irregolari.

### Verifiche locali del 16 dicembre

Compilati `VoxShowEditor` e `VoxShow` in Development con due azioni parallele, senza rigenerare mappa
o modelli. Superati 64 controlli della pianta e 27 test Unreal, inclusi corpo, labiale remoto,
conteggio delle 32 forme, mimica e blocco della posa. La prova del corpo controlla l’alternanza e
il verso dei passi su otto andature, la continuità in retromarcia, l’arresto, la mimica a bocca
chiusa e il primo contatto dopo il salto da fermo e a 155 cm/s. I vettori facoltativi dei pack reali
erano assenti. La valutazione di otto pose ha richiesto in media 0,117 ms da fermo, 0,121 ms in cammino
e 0,126 ms in corsa per fotogramma, senza rendering.

La foto di riferimento di `SK_Persona` usa ancora la clip `Cammina` a 0,5 s e bocca a 0,8.
Per i due avvii di sala ho usato lo script dei file CMD in modalità automatica, `Tools/demo.ps1 -Verifica`
e la variante con `-Leggera`. Entrambe le prove hanno superato le interazioni e prodotto 53 immagini
ciascuna a 1600 × 900. Un’esecuzione intermedia si era fermata alla fase 82, sulla piantana.
Non ho cambiato il controllo né l’oggetto. La causa non è accertata. Il problema non si è ripresentato
nelle successive coppie di prove.

Il modello conserva 184.998 triangoli, 1.294.986 per sette copie. La prova
`Tools/foto.ps1 -Gruppo -Risoluzione 1920x1080 -SenzaBuild` mostra sette corpi animati sul posto nel
foyer con una RX 9060 XT e una sola istanza locale. Sono tempi dell’intero fotogramma, su circa
tre secondi per serie. La prima correzione delle scie nelle ombre ingrandiva di 3,2 volte il volume
del corpo su tutti gli assi, saturando la coda delle ombre virtuali. Ho scartato quella variante.

| Versione | Intervalli | Mediana | 95° percentile |
|---|---:|---:|---:|
| Codice iniziale del personaggio | 139 | 21,55 ms | 23,27 ms |
| Prima correzione delle ombre, scartata | 88 | 34,35 ms | 36,48 ms |
| Retarget corretto con volume aggiornato sulla posa | 136 | 21,87 ms | 23,69 ms |
| Pose originali | 137 | 21,91 ms | 24,38 ms |

Il confronto è indicativo. Le sessioni condividono il PC e lo studio del 014 è stato aggiornato
tra le prove. Il campione non dimostra i 60 fps. Mancano una partita con altre persone, la verifica
su un altro PC e la voce reale in rete.

### Limiti visibili

Resta uno scorrimento in diagonale e nei cambi di direzione. La luce davanti alla finestra
può schiarire molto il viso. Nello studio ho controllato la continuità fra volto, nuca e collo,
la distanza fra polso e fianco, il passaggio delle braccia davanti al busto, le ascelle e i bottoni
in movimento. Di taglio rimangono un piccolo spazio al risvolto e il bordo dentellato della tasca.
Lo spacco sotto l’ultimo bottone lascia vedere il pantalone come previsto in `SK_Persona.py`.
Le riprese non escludono compenetrazioni fra singoli vertici in tutte le pose.

Il cardigan conserva sagoma, trecce, toppe e pesi originali. Ho mantenuto il tessuto vincolato allo
scheletro. Per provare la dinamica secondaria isolerei l’orlo con collisioni sulle cosce e bottoni
solidali alla costa, misurando la differenza sul gruppo di sette prima di introdurla in gioco.
Nessuna riduzione della geometria di primo piano.
