# Insegna ON AIR della regia

Il primo controllo si fa dalla posizione del doppiatore, sotto lo schermo.
Si devono leggere le due parole senza confondere il riflesso sull'opalina
con il segnale di registrazione. Chi entra di lato vede prima le feritoie
illuminate. A distanza di una mano si distingueranno la cornice del vetro,
i tagli delle viti, gli occhielli delle cerniere e il distacco dal muro.

## Riferimenti reali

- Il [frontale RCA Victor](https://www.1stdibs.com/furniture/lighting/table-lamps/classic-vintage-streamline-rca-on-air-art-deco-machine-age-studio-light/id-f_33701232/)
  e le [fotografie laterali della cassa in alluminio](https://www.1stdibs.com/furniture/more-furniture-collectibles/collectibles-curiosities/historical-memorabilia/streamline-aluminum-light-up-on-air-radio-recording-sign-rca/id-f_41529342/)
  guidano il disegno delle lettere in rilievo, le nervature orizzontali e
  il raccordo della fusione intorno allo spigolo. Il corpo color petrolio e i
  filetti in ottone riprendono le finiture del mixer della regia.
- Le [istruzioni D&R](https://www.broadcastpartners.nl/wp-content/uploads/2024/04/81427.pdf#page=1)
  illustrano il fissaggio su due asole, lo spazio per il passaggio dei
  conduttori e l'uso di tamponi. Lo [schema Sonifex per il montaggio a filo](https://www.sonifex.com/company%2Flogos-images/handbooks/signalled_combined_hb.pdf#page=12)
  spiega la separazione fra staffa a muro e corpo illuminante.
- La [tavola delle spie da studio nel catalogo Bradley, p. 39](https://www.worldradiohistory.com/Archive-Catalogs/Distributors/Bradley-1993.pdf#page=39)
  riporta modelli Titus da 24 V. Ho scelto questa tensione per il modello
  immaginario Vox S 24. I 6 W, il numero di serie e il cablaggio disegnato
  sulla piastra appartengono alla scena. La scheda D&R descrive un'altra
  alimentazione da 12 V.

## Disegno e finiture

Il fondo rosso e la scritta chiara riprendono `.onair.live` di
`src/renderer/styles.css` del gioco 2D. Le due spie laterali riprendono il
vetro convesso nella ghiera scura di `.lamp.red`. L'unica dicitura frontale
è ON AIR, già prevista dal brief. Le altre scritte sono in italiano.

La O supera di poco le aste per compensarne otticamente la curva. La A ha
un'apertura passante, la R una spalla curva e una gamba obliqua. Lo smusso
si chiude anche dentro le lettere. Lo zoccolo brunito le separa dal campo
rosso che, a lampada spenta, diventa bruno scuro. Tre strie lungo il bordo
del vetro fanno leggere la curvatura anche nella vista di profilo.

La scocca smaltata si chiude con una guarnizione scura fra i due gusci.
Le quattro teste a taglio hanno anelli torniti e sedi distinte dalla finitura
del corpo. La cornice porta due cerniere a tre occhielli con cappucci sul
perno. Su ogni fianco le sette alette proteggono la finestra del segnale
e proseguono il motivo delle nervature attorno alle due spie secondarie.

Sul retro, le asole lasciano un passaggio per la testa della vite fra la
piastra e il supporto. Il fascio di quattro conduttori attraversa un anello
di gomma e si apre dopo il fermacavo. I tamponi arrivano tutti al piano di
montaggio. Il cartellino di metallo ha una superficie stampata separata.

## Confronto in Blender

La galleria contiene due frontali con la stessa camera e la stessa
esposizione. Il nodo `Registrazione` di `MI_InOnda` commuta insieme la lente,
le due spie circolari e le finestre sui fianchi. Il colore di partenza e
l'intensità di picco seguono `FVoxDemoRoom::SetLiveStudios`. Per i render
Cycles la luce si attenua verso le pareti del vano e sui bordi curvi.
Nel gioco il materiale dinamico esistente continua a ricevere `Tint` e
`Glow` dalla stanza.
