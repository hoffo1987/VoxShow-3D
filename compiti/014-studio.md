# 014 Studio di doppiaggio

Di: Astra · Stato: in revisione · Tappa: M1

## Cosa

Ampliare la Stanza 1 e rifinire la sala prove del 013 per l'osservazione ravvicinata in prima persona.
Lasciare le animazioni a un compito successivo. Conservare il percorso grafico leggero.

## Criteri

- [x] Stanza 1 profonda 9 m, con porta e corridoio alle coordinate precedenti.
- [x] Percorso libero sui due lati della regia. Leggio e microfono di fronte allo schermo.
- [x] Arredi con Nanite e alternativa senza Nanite, confronto della stessa scena con e senza Lumen.
- [x] Controllo in Unreal da vicino su copione, microfono, mixer, rack, seduta, illuminazione e vetro.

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

I 28 modelli comprendono undici revisioni e diciassette aggiunte. Nella sala si vedono 27 modelli,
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
  pannelli, un unico vano largo 262 cm e alto 122 cm parte da quota 117 cm. La tenda a pacchetto
  rimane raccolta in alto. Il vetro blocca il passaggio, la cornice e il tessuto sono decorativi.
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
- La voce rimane sintetica. Registrazione, rete, animazioni e opzioni permanenti sono fuori da questa prova.

### Verifica del 16 dicembre

Build Development di gioco ed editor riuscita. Importati 28 modelli e verificati i 172 slot dei materiali.
Il profilo alto riporta `Nanite=25/25 SM6=1` per i modelli controllati dalla prova, inclusa la finestra.
I due percorsi automatici hanno prodotto 25 immagini
ciascuno a 1600 × 900. Nel profilo leggero il registro conferma a zero Nanite, ombre virtuali,
illuminazione indiretta e riflessi di Lumen. Passati 64 controlli sulla pianta e 27 test VoxShow.
Le due prove usano lo stesso PC DX12. Prestazioni su altre GPU ancora da misurare.
