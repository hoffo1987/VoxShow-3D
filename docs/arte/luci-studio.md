# Luci degli studi

La piantana e il leggio sono i primi due punti a cui va l'occhio. La luce ambrata sul noce accompagna verso la regia senza abbagliare chi guarda il telo. Fra una zona e l'altra le ombre rimangono morbide. L'insegna ON AIR e il contenuto sui monitor hanno sorgenti indipendenti.

## Riferimenti

- [Starke Lake Studios, Studio B](https://www.starkelakestudios.com/studios). Rivestimento in cedro e faretti regolabili in sala di ripresa. Per VoxShow il colore più caldo si concentra sui piani di lavoro, il parquet restituisce una luce più larga e la parte alta della stanza resta in penombra.
- [Lutron, comandi da parete](https://luxury.lutron.com/uk/en/controls). Le finiture metalliche della serie Alisse e la leggibilità dei tasti retroilluminati Palladiom sono il punto di partenza. La ghiera, il fregio a cinque barre e il quadrante riprendono invece il banco della regia.
- Nel gioco 2D la lampada del leggio rischiara il copione. La resa delle pagine resta prioritaria anche con la stanza al minimo, come in `src/renderer/styles.css` e `src/renderer/fx.js` di VoxShow.
- [Philips Hue, selettore dei colori](https://www.philips-hue.com/en-au/support/release-notes/android). Il gesto di spostare un indicatore sulla ruota permette di provare il colore senza impostare tre canali numerici.

## Uso

Il pannello è accanto al numero della sala, all'altezza degli occhi. Avvicinati entro 2,2 metri e guarda il quadrante.

- Premi **C**. Il selettore si apre a sinistra e la visuale si allarga per mostrare subito l’effetto nella sala.
- Trascina il mirino sul disco. Ruotando cambi tinta, avvicinandoti al centro vai verso il bianco. Puoi anche scegliere uno dei sette campioni. Per affinare la scelta usa le frecce, tenendo premuto Maiusc per i passi piccoli.
- Scegli il livello sulla barra sotto i campioni. Puoi trascinare, fare clic o usare rotella, PagSu e PagGiù. Tutte le regolazioni restano locali durante la prova.
- Conferma con **Applica** o **Invio** per condividere tinta e intensità. **Annulla** o **Esc** chiudono la prova e ripristinano l'ultimo colore della sala.
- Con la dicitura **Personale**, premi **E** per tornare all’atmosfera di partenza. Poi **E** alterna Tramonto, Lavanda e Laguna come prima. Nella visita locale usa **F** al posto di E.
- Per cambiare soltanto la luminosità puoi anche guardare il pannello chiuso e usare la **rotella**, **PagSu** o **PagGiù** per cambiare l'intensità di dieci punti alla volta. Il valore rimane lo stesso quando cambi atmosfera.
- La regolazione vale per tutto lo studio, regia compresa. Gli altri sette mantengono le loro impostazioni. Una nuova partita inizia con Tramonto al 50%.

## Taratura

La scala fra 10% e 100% indica la posizione della manopola. Una curva progressiva lascia più precisione in penombra. La dissolvenza dura 420 ms e riparte dal valore corrente se si aziona di nuovo la manopola. Il leggio conserva almeno il 78% della sua sorgente locale. Il dimmer rispetta lo stato della piantana. Il raggio delle sorgenti di riempimento si ferma ai muri della stanza. In entrambi i lati della casa la luce indiretta usa la stessa taratura. I punti di servizio della mappa restano spenti negli otto studi arredati. Il quadrante conserva la propria luce anche al minimo.

Le viste di confronto si rigenerano con `Tools/foto.ps1 -LuciStudio -Profilo Epic -Risoluzione 2560x1440`. La fotocamera e l'esposizione usano il profilo della partita. Le immagini sono in `Saved/Foto/LuciStudio`.

Per il selettore usa `Tools/foto.ps1 -ColoreStudio -Profilo Epic -Risoluzione 2560x1440`. La vista `selettore.png` include l'interfaccia sopra l’anteprima. Dieci viste mostrano la targa, le tinte confermate, la regia dopo l'annullamento, il ritorno a Tramonto, il minimo e il montaggio specchiato. Le sette viste da `sala-02.png` a `sala-08.png` affiancano il numero di ciascuna sala al suo pannello. Per verificare l'indipendenza dei comandi, la prova assegna a ogni sala una tinta e un livello diversi e controlla tutte le regolazioni dopo ogni conferma. Il [brief del pannello](pannello-luce.md) descrive i due modelli e le finiture. Sono in `Saved/Foto/ColoreStudio`.
