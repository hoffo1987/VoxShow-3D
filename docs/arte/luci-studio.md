# Luci degli studi

La piantana e il leggio sono i primi due punti a cui va l'occhio. La luce ambrata sul noce accompagna verso la regia senza abbagliare chi guarda il telo. Fra una zona e l'altra le ombre rimangono morbide. L'insegna ON AIR e il contenuto sui monitor hanno sorgenti indipendenti.

## Riferimenti

- [Starke Lake Studios, Studio B](https://www.starkelakestudios.com/studios). Rivestimento in cedro e faretti regolabili in sala di ripresa. Per VoxShow il colore più caldo si concentra sui piani di lavoro, il parquet restituisce una luce più larga e la parte alta della stanza resta in penombra.
- [Lutron, comandi da parete](https://luxury.lutron.com/uk/en/controls). Le finiture metalliche della serie Alisse e la leggibilità dei tasti retroilluminati Palladiom sono il punto di partenza. La ghiera, il fregio a cinque barre e il quadrante riprendono invece il banco della regia.
- Nel gioco 2D la lampada del leggio rischiara il copione. La resa delle pagine resta prioritaria anche con la stanza al minimo, come in `src/renderer/styles.css` e `src/renderer/fx.js` di VoxShow.

## Uso

Il pannello è accanto al numero della sala, all'altezza degli occhi. Avvicinati entro 2,2 metri e guarda il quadrante.

- In partita premi **E** per passare da Tramonto a Lavanda, Laguna e di nuovo Tramonto. Nella visita locale usa **F**. Il computer di regia resta disponibile per la serata.
- Usa la **rotella**, **PagSu** o **PagGiù** per cambiare l'intensità di dieci punti alla volta. Il valore rimane lo stesso quando cambi atmosfera.
- La regolazione vale per tutto lo studio, regia compresa. Gli altri sette mantengono le loro impostazioni. Una nuova partita inizia con Tramonto al 50%.

## Taratura

La scala fra 10% e 100% indica la posizione della manopola. Una curva progressiva lascia più precisione in penombra. La dissolvenza dura 420 ms e riparte dal valore corrente se si aziona di nuovo la manopola. Il leggio conserva almeno il 78% della sua sorgente locale. Il dimmer rispetta lo stato della piantana. Il raggio delle sorgenti di riempimento si ferma ai muri della stanza.

Le viste di confronto si rigenerano con `Tools/foto.ps1 -LuciStudio -Profilo Epic -Risoluzione 2560x1440`. La fotocamera e l'esposizione usano il profilo della partita. Le immagini sono in `Saved/Foto/LuciStudio`.
