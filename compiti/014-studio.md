# 014 Studio di doppiaggio

Di: Astra · Stato: in revisione · Tappa: M1

## Cosa

Ampliare la Stanza 1 e rifinire la sala prove del 013 per l'osservazione ravvicinata in prima persona.
Rendere interattiva la tenda. Lasciare le animazioni del personaggio a un compito successivo.
Conservare il percorso grafico leggero.

## Criteri

- [x] Stanza 1 profonda 9 m, con porta e corridoio alle coordinate precedenti.
- [x] Percorso libero sui due lati della regia. Leggio e microfono di fronte allo schermo.
- [x] Arredi con Nanite e alternativa senza Nanite, confronto della stessa scena con e senza Lumen.
- [x] Controllo in Unreal da vicino su copione, microfono, mixer, rack, seduta, illuminazione e vetro.
- [x] In prima persona F aziona la tenda dal lato interno. Una seconda pressione inverte
  il movimento anche in corsa. Le altre sette tende restano ferme.

## Contratti usati

Modelli del 006, generazione del 007, stanza del 013, decisione 23.
La pianta usa la profondità già prevista per la singola stanza. La richiesta dell'utente del 16 dicembre
estende il dettaglio degli statici della prova. Le geometrie fini superano il budget indicativo del 006.

## Domande

Nessuna.

## Consegna

Ramo `astra/014-studio` sopra `astra/013-prova-sala`, [richiesta di merge 17](https://github.com/hoffo1987/VoxShow-3D/pull/17).

La pianta porta la prima stanza da 52,8 a 79,2 m². L'allestimento nasce in `FVoxDemoRoom` all'avvio
locale con `-VoxDemo`. Il resto degli studi mantiene le dimensioni originali. Come riferimento per la disposizione di
schermo, postazione del doppiatore e banco ho usato le [foto di Studio 1 di krADR](https://www.kradr.co.uk/studios/studio1).
I modelli e il fotogramma del porto sono originali. Il copione sul leggio racconta la scena proiettata.

I 29 modelli comprendono undici revisioni e diciotto aggiunte. Nella sala si vedono 28 modelli,
compresi la finestra, la porta e il telaio. Il tendaggio verticale resta disponibile nella libreria.
Per riprodurre la verifica
su un'altra copia, preparare la mappa e i modelli con `Tools/build.ps1 -Gioco`. I binari generati
rimangono locali.

Nella seconda passata ho rifinito l'intero insieme per la vista in prima persona.

- In cabina il morsetto si aggancia al piatto dell'asta. La spia accanto alla manopola segue la
  prova di voce. Il leggio ha fermagli, segno di lettura e lampada. La griglia del microfono,
  la sospensione e le molle del braccio si distinguono anche dal lato del copione.
- In regia il monitor mostra l'atmosfera selezionata sopra una forma d'onda illustrata.
  Ho aggiunto manopole, cablaggi, indicatori, finiture delle cuffie e due stampe originali.
  I comandi di mixer e rack sono scenografici.
- Il salotto ha un plaid a frange, cuscini profilati e una piantana con paralume plissettato.
  Per la sala ho rifinito tende, pannelli, diffusori, faretti e isole sospese a soffitto.
- Ogni studio ha una sola finestra sul corridoio (brief, q27). Sopra il divano, al posto dei tre
  pannelli, un unico vano largo 262 cm e alto 122 cm parte da quota 117 cm. Il vetro blocca
  il passaggio anche quando la tenda è raccolta in alto.
  La mappa genera le otto finestre. Le finiture del corridoio visibili dal divano sono locali alla prova.
- I materiali opachi degli arredi dichiarano l'uso con Nanite già durante la generazione
  senza renderer. La verifica intercetta nei registri l'avviso di utilizzo mancante o di
  compilazione fallita per i materiali di VoxShow.

- Il profilo alto usa DX12, SM6, Lumen, ombre virtuali e Nanite sugli arredi. Il profilo leggero
  disattiva questi ultimi tre effetti e abbassa la risoluzione interna. I due profili sono avvii
  dedicati della prova. Le preferenze di una serata restano separate.
- Il [modello di riserva di Nanite](https://dev.epicgames.com/documentation/unreal-engine/nanite-technical-details)
  conserva il 100% dei triangoli di quindici oggetti con dettagli fini. Il valore automatico faceva
  sparire fili del filtro, scale del mixer e parti del tappeto. Gli altri statici di Stanze
  hanno un obiettivo del 62%.
- `Tools/demo.ps1 -Verifica` prova i comandi e fa scorrere una capsula delle dimensioni del
  giocatore lungo i due varchi e contro il divisorio. Le foto 11–18 documentano studio, mixer,
  divano, ingresso, regia, rack, archivio e cabina vista attraverso il vetro.
  Le foto 19–23 mostrano asta, stampe, soffitto, tavolino e ingresso. Le foto 24 e 25 guardano
  attraverso la finestra dai due lati. Ripetere con `-Leggera` per confrontare le stesse inquadrature.
- La voce rimane sintetica. Registrazione, rete, animazioni del personaggio e opzioni permanenti
  sono fuori da questa prova.

### Tenda e arredi da vicino

Nella prova locale avvicinati al divano, inquadra la finestra in prima persona e premi F.
La distanza massima lungo la mira è di 245 cm. Si può puntare anche il vetro scoperto o il
cordino. Il suggerimento cambia da «Abbassa la tenda» ad «Alza la tenda» appena parte la discesa.

`AVoxStudioWindow` separa il telaio e il tirante fissi da quattro istanze della falda in lino.
Le pieghe cambiano altezza e profondità in successione. La corsa dura 1,45 secondi, si inverte
con F e a fine corsa il calcolo si ferma. Lo stato è locale a ogni finestra e si azzera al riavvio.
La mappa genera il serramento anche in partita. Il comando è riservato a `-VoxDemo`.

Le foto 26–29 mostrano la finestra aperta, in movimento, chiusa e vista dal corridoio.
`Tools/demo.ps1 -Verifica -FilmTenda` salva 145 fotogrammi a passo fisso in
`Saved/Foto/Tenda/`. Il percorso verifica anche la distanza, il lato del cordino, la corsa
invertita, le quote del bordo e l'indipendenza delle otto tende.

Ho rifinito altri nove arredi. In cabina il selettore rimane libero accanto al filtro,
i cavi seguono l'asta e gli angoli dei fogli si sollevano dal leggio. In regia si distinguono
gli strumenti, i cursori, le prese del rack e gli snodi delle cuffie. Nel salotto il plaid
segue il bracciolo, il tavolino ha un libro con copertina in rilievo e una tazza di cappuccino.
Le foglie hanno nervature e inclinazioni diverse.

### Verifica del 16 dicembre

Build Development di gioco ed editor riuscita. Dopo i primi 28 modelli ho importato la falda,
il telaio modificato e i nove arredi rifiniti. Tutti gli 11 modelli di questo passaggio hanno
dati Nanite e materiali assegnati. Il profilo alto riporta `Nanite=26/26 SM6=1` per le mesh
controllate all'avvio, incluse le due della finestra.

Il controllo geometrico in 201 posizioni, con 183 sezioni della falda, ha dato un sormonto
verticale minimo di 2,6 mm fra pieghe e un margine minimo di 5,6 mm sul davanzale.
La battuta in noce dietro l'orlo intercetta la luce radente dal corridoio.

Le due prove automatiche hanno prodotto 29 immagini ciascuna a 1600 × 900. Nel profilo
leggero risultano disattivati Nanite, le ombre virtuali, la luce indiretta e i riflessi
di Lumen. Verificati anche i 145 fotogrammi della corsa in prima persona con il profilo alto.
Superati 64 controlli sulla pianta e 27 test VoxShow. Le prove usano lo stesso PC con DX12.
Restano da misurare le prestazioni su altre GPU.
