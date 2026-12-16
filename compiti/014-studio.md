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

Ramo `astra/014-studio` sopra `astra/013-prova-sala`.

La pianta porta la prima stanza da 52,8 a 79,2 m². L'allestimento nasce in `FVoxDemoRoom` all'avvio
locale con `-VoxDemo`. Le altre stanze restano invariate. Come riferimento per la disposizione di
schermo, postazione del doppiatore e banco ho usato le [foto di Studio 1 di krADR](https://www.kradr.co.uk/studios/studio1).
I modelli e il fotogramma del porto sono originali. Il copione sul leggio racconta la scena proiettata.

I 23 modelli della prova comprendono nove revisioni e quattordici aggiunte. Si rigenerano con la
procedura del 007. Per riprodurre la verifica su un'altra copia, preparare prima la mappa e i modelli
con `Tools/build.ps1 -Gioco`. I binari generati rimangono locali.

- Il profilo alto usa DX12, SM6, Lumen, ombre virtuali e Nanite sugli arredi. Il profilo leggero
  disattiva questi ultimi tre effetti e abbassa la risoluzione interna. I due profili sono avvii
  dedicati della prova. Le preferenze di una serata restano separate.
- Il [modello di riserva di Nanite](https://dev.epicgames.com/documentation/unreal-engine/nanite-technical-details)
  conserva il 100% dei triangoli di nove oggetti con dettagli fini. Il valore automatico faceva
  sparire fili del filtro, scale del mixer e parti del tappeto. Gli altri statici di Stanze
  hanno un obiettivo del 62%.
- `Tools/demo.ps1 -Verifica` prova i comandi e fa scorrere una capsula delle dimensioni del
  giocatore lungo i due varchi e contro il divisorio. Le foto 11–18 documentano studio, mixer,
  divano, ingresso, regia, rack, archivio e cabina vista attraverso il vetro.
  Ripetere con `-Leggera` per confrontare le stesse inquadrature.
- La voce rimane sintetica. Registrazione, rete, animazioni e opzioni permanenti sono fuori da questa prova.

### Verifica del 16 dicembre

Build Development di gioco ed editor riuscita. Importati i 23 modelli e controllati i materiali assegnati.
Il profilo alto riporta `Nanite=23/23 SM6=1`. I due percorsi automatici hanno prodotto 18 immagini
ciascuno a 1600 × 900. Nel profilo leggero il registro conferma a zero Nanite, ombre virtuali,
illuminazione indiretta e riflessi di Lumen. Passati 15 controlli sulla pianta e 27 test VoxShow.
Le due prove usano lo stesso PC DX12. Prestazioni su altre GPU ancora da misurare.
