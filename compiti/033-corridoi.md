# 033 Ingresso e due corridoi

Di: Astra · Stato: in corso · Tappa: M1

## Cosa

Prototipo locale sul 031 per provare la disposizione della decisione 25.

## Criteri

- [ ] Dalla partenza si vedono i due imbocchi, la tazza e la bobina.
- [ ] Otto studi riconoscibili e percorsi continui nei due sensi, fino alla platea.
- [ ] Prove dei passaggi, delle porte, delle zone vocali e della Stanza 1.
- [ ] Foto, camminate e tempi nei due profili a 1080p.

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
Ristoro aperto su 280 cm. In cabina si conserva l'anta. La panca a nastro è a sinistra
del portale. Le otto soste sono centrate 185 cm prima della porta sulla parete interna.
Partenza in prima persona con il campo visivo di gioco e la mira orizzontale.

## Consegna

Ramo astra/033-corridoi, dalla consegna 031.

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

Le soste sono modelli scenografici. I numeri a bandiera si leggono da entrambi i lati.
L'interfono è fuori servizio, gli orari e i fogli della bacheca sono inventati.
La pellicola e il programma di *Il traghetto* sono disegni di scena. La cabina, il rullo,
la scala, la sala e lo schermo riprendono il 031. La riproduzione sincronizzata e le
funzioni della serata restano fuori dalla prova locale.

### Esito della visita

- Pianta del 031 verificata in 64 casi su 64. Cinque prove del bivio superate, incluse
  la chiusura del perimetro su sette sezioni orizzontali e la posizione del cinema.
  Compilati VoxShowEditor e VoxShow Development. Test automatici di Unreal superati,
  27 su 27, nessuno saltato.
- Controllati i cinque modelli in un processo Blender separato. La sessione interattiva
  di Blender era già occupata, quindi per le verifiche di geometria ho usato gli script
  senza finestra. Unreal ha importato tutti e cinque i modelli, con materiali e dati Nanite.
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

- Le due riprese continue partono dalla stessa posizione e sono senza audio.
  `Saved/Camminata-sx.mp4` segue la tazza fino al ristoro per 583 fotogrammi (24,29 s).
  `Saved/Camminata-dx.mp4` arriva al pianerottolo della cabina per 623 fotogrammi (25,96 s).
  Entrambe a 1920 × 1080 e 24 fps nel profilo alto, con il tempo di simulazione a passo
  fisso. La prova della discesa in platea e della risalita è nel giro della casa.
  `Saved/Confronto-Ingresso.jpg` affianca il riferimento alla partenza finale.

### Avvio

Su una copia con i contenuti del 031 già generati, a Unreal chiuso, da PowerShell

```powershell
python -B Tools/prova_pianta.py
python -B Tools/prova_bivio.py
.\Tools\build.ps1 -Gioco -AzioniParallele 3 -SenzaMappa -SenzaModelli
.\Tools\prepara_bivio.ps1
.\Prova-Corridoi.cmd
```

Il preparatore acquisisce e rilascia gli otto blocchi LFS necessari per i cinque modelli
di `Modelli/Ingresso`, la graniglia e la mappa. Con `-SoloMappa` ricrea soltanto gli ultimi
tre file. Il generatore combina due moduli del 031, legge le misure da `Data/pianta.json`
e tiene `L_Casa` e la partita in rete separate. `Prova-Sala.cmd` mantiene l'avvio del 031.

`Prova-Corridoi.cmd -Leggera` disattiva Lumen e Nanite. Si cammina con WASD, si guarda
con il mouse e si corre con Maiusc. V cambia la vista, R riporta all'ingresso, H nasconde
i suggerimenti. E agisce sulla porta, L gira la chiave dall'interno. In prima persona F
muove il telo dall'interno. La voce simulata e la spia di registrazione si provano nello
studio 01. Le otto soste, compreso l'interfono, sono scenografia. La scala e lo schermo
usano il 031, con platea a −3,60 m. La prova non avvia la sessione Steam o la registrazione.

### Riferimenti di allestimento

- [WBUR di Boston](https://schooldesigns.com/Projects/boston-university-wbur-radio-station/)
  e [ERF Media House](https://www.concept-a.net/en/projects/erf-media-house) per i vetri
  sul lavoro in studio. Nel gioco le finestre misurano 262 × 122 cm e partono a 117 cm da terra.
- [Sala dei rumoristi di Smart Post Sound](https://www.smartpostsound.com/stages/foley)
  per la varietà degli oggetti da scena. Nella vetrina 06 le basi portano scarpe, sassi e
  maniglia su tre supporti alla stessa quota, con i nomi degli effetti sul bordo.
- [Gallerie degli studi radio a Los Angeles](https://www.wallpaper.com/tech/inside-apple-music-studio-culver-city-los-angeles)
  e [Kino International](https://www.wallpaper.com/architecture/public-buildings/kino-international-modernist-berlin-reopens-germany)
  per il ritmo delle esposizioni e il passaggio dalla luce del foyer alla sala.
  La prova usa plafoniere da 80 cm, targhe a bandiera sopra la testa e ottone con un
  distacco di 7,5 mm dal feltro. Le immagini del brief e le prove restano locali.

### Verifiche ripetibili

```powershell
.\Tools\test.ps1 -SenzaBuild
.\Tools\demo.ps1 -Bivio -Verifica -ControllaCasa
.\Tools\demo.ps1 -Bivio -Verifica -ControllaCasa -Leggera
.\Tools\demo.ps1 -Bivio -Verifica
.\Tools\demo.ps1 -Bivio -Verifica -Leggera
.\Tools\demo.ps1 -Bivio -Verifica -SoloMicrofono
.\Tools\demo.ps1 -Bivio -Verifica -SoloMicrofono -Leggera
.\Tools\demo.ps1 -Verifica -FilmAli
.\Tools\film_ali.ps1
```
