# 073 Luce soffusa e pannello negli otto studi

Di Astra · M1 · Ramo locale astra/073-luci-studio

## Domande
Nessuna. L'utente vuole una stanza calda, rilassante, con luce molto soffusa e un pannello da cui cambiarla e regolarne l'intensità.

## Scelta libera del colore

Su richiesta del giocatore il pannello ora apre con **C** un’inquadratura temporanea della sala con selettore a sinistra. Nella visita il comando del cavo rimane disponibile quando si hanno in mano le cuffie o si guarda altrove.

- Il selettore Slate `SVoxLightPicker` usa i token del progetto. La ruota ha il bianco al centro e un mirino a doppio contorno. Un clic, un trascinamento o uno dei sette campioni mostrano l’effetto dell’illuminazione, lasciando intatta l’intensità. Le frecce orizzontali regolano la tinta, le verticali la saturazione. Maiusc riduce il passo.
- `VoxLightControls.cpp` conserva la vista precedente e gestisce mouse, tastiera e ripristino. Le prove sono locali. Applica o Invio inviano solo il colore all’host, che lo combina con l’intensità corrente. Annulla o Esc tornano all’ultimo valore condiviso. La scena resta attiva durante la scelta.
- La tinta personalizzata agisce sulla luce diffusa della regia e della sala, sui profili e sui riflessi del soffitto. La lampada da lettura, la piantana e il segnale di registrazione mantengono il proprio colore. Il pannello mostra «Personale». La prima pressione di E ripristina l’atmosfera di partenza, le successive scorrono gli altri preset.

## Allestimento

[Brief, riferimenti e comandi](../docs/arte/luci-studio.md). La sala parte in penombra con la piantana e il leggio in evidenza. La regia mantiene una luce calda sul banco. Il pannello è accanto al numero negli otto studi.

- `FVoxStudioLighting` conserva le sorgenti, la parete, gli accenti e il pannello di ogni sala anche dopo il montaggio. Le luci della segnalazione ON AIR rimangono separate. Nessuna modifica ai dati della mappa o agli asset.
- La manopola, il collare luminoso, la scala, l'indice, la barra e le scritte sono costruiti in UE sullo stesso palco dei mobili. Nell'ala specchiata testi e quadrante mantengono il proprio verso.
- Il livello mantiene un minimo di luce sulla pagina e sul paralume e può cambiare senza alterare la tinta delle pareti scelta nella visita. Le sorgenti vengono regolate solo durante la dissolvenza, senza accumulare errori di scala.
- Nella visita locale `F` cambia l'atmosfera anche dal pannello. Il monitor dello studio 01 mantiene la scorciatoia originale. In partita il computer resta riservato ai comandi della serata.

## Esito comandi e replica

In partita **E** cambia atmosfera, la **rotella** oppure **PagSu e PagGiù** cambiano l’intensità di dieci punti percentuali fra 10% e 100%. La rotella viene letta senza consumare l’evento. Restano prioritari menu, computer, proiettore, oggetti in mano e registrazione o ascolto della take. Fuori mira E mantiene le funzioni preesistenti. La conferma è locale e lascia liberi gli avvisi di doppiaggio.

`ServerAdjustLight` sull’`AVoxPlayerController` invia indice, gesto, rotazione e l’eventuale colore. Il valore della tinta personalizzata deve stare in 24 bit e avere almeno un canale al massimo. L’host controlla il personaggio posseduto, mani libere, stato in onda, passo −1/0/+1, volume dello studio, lato, portata e mira. Compensa un ritardo angolare massimo di 15°. La camera arretrata proietta il raggio alla profondità degli occhi e in assenza di camera si usano gli occhi del personaggio. Le posizioni vengono ricavate sul posto.

`AVoxHouse` replica un valore a 32 bit per studio con `FVoxLightSetting`. Il byte basso conserva l’atmosfera e il livello, gli altri tre codificano il colore RGB normalizzato. Zero indica l’uso della tinta predefinita. La regolazione iniziale è Tramonto al 50%. L’host applica subito la modifica, gli ospiti ricevono lo stato attuale anche all’ingresso tardivo. `ReceiveLights` ripete la lettura dopo il montaggio se il pacchetto arriva prima. `TickLighting` aggiorna la dissolvenza nella partita. Per il collaudo si possono leggere `AimedLightPanel` e `GetStudioLight` sulla casa. Nessuna modifica ad assegnazioni, voce o rete del doppiaggio.

Verificati il diff e le dichiarazioni dei comandi negli header locali di UE 5.9. Una simulazione aritmetica separata delle formule ha coperto 56 casi di mira nelle due ali e 1.200 combinazioni di studio, impostazione e gesto, compresi i limiti e l’arrivo anticipato dei dati.

## Consegna

- Compilati editor e gioco Windows in Unreal Engine 5.9. Le modifiche sono nel ramo locale `astra/073-luci-studio`, a partire dall'integrazione 072.
- Superati tutti i 71 test automatici del progetto con `Tools/test.ps1 -SenzaBuild`, compreso `VoxShow.Studio.PannelloLuci` sulle 30 combinazioni di atmosfera e intensità, 1.800 coppie di tinta e saturazione, la codifica, i limiti e la mira.
- In una partita locale sono state verificate le transizioni fra le tre atmosfere e i limiti di intensità. Per i cambi di atmosfera e l'ultimo scatto di intensità sono stati simulati gli input del giocatore. Prima di ogni foto il controllo ha confrontato il valore richiesto e quello raggiunto e ha verificato che lo studio 02 mantenesse la propria impostazione. La sincronizzazione con un secondo giocatore non è stata provata dal vivo.
- La prova del selettore simula C sul pannello della sala 01, poi usa le stesse funzioni di scelta e conferma del widget. Controlla che l’anteprima non modifichi lo stato condiviso, confronta i valori RGB alla conferma e verifica l’annullamento dopo una scelta successiva. Confermati blu, giada, rosa e bianco. E ripristina Tramonto, sempre al 50%. I nove scatti sono raccolti in `Saved/Foto/ColoreStudio/Studio-01-Colori.zip`.
- Dodici scatti con profilo Epic a 2560 × 1440 in `Saved/Foto/LuciStudio`. Il confronto a camera fissa comprende Tramonto al 10%, al 50% e al 100%, Lavanda e Laguna al 50%. Le altre viste mostrano il pannello, la lettura al minimo, il divano e la regia. Archivio per il telefono in `Saved/Foto/LuciStudio/Studio-01-Luci.zip`.
