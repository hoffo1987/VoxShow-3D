# 073 Luce soffusa e pannello negli otto studi

Di Astra · M1 · Ramo locale astra/073-luci-studio

## Domande
Nessuna. L'utente vuole una stanza calda, rilassante, con luce molto soffusa e un pannello da cui cambiarla e regolarne l'intensità.

## Allestimento

[Brief, riferimenti e comandi](../docs/arte/luci-studio.md). La sala parte in penombra con la piantana e il leggio in evidenza. La regia mantiene una luce calda sul banco. Il pannello è accanto al numero negli otto studi.

- `FVoxStudioLighting` conserva le sorgenti, la parete, gli accenti e il pannello di ogni sala anche dopo il montaggio. Le luci della segnalazione ON AIR rimangono separate. Nessuna modifica ai dati della mappa o agli asset.
- La manopola, il collare luminoso, la scala, l'indice, la barra e le scritte sono costruiti in UE sullo stesso palco dei mobili. Nell'ala specchiata testi e quadrante mantengono il proprio verso.
- Il livello mantiene un minimo di luce sulla pagina e sul paralume e può cambiare senza alterare la tinta delle pareti scelta nella visita. Le sorgenti vengono regolate solo durante la dissolvenza, senza accumulare errori di scala.
- Nella visita locale `F` cambia l'atmosfera anche dal pannello. Il monitor dello studio 01 mantiene la scorciatoia originale. In partita il computer resta riservato ai comandi della serata.

## Esito comandi e replica

In partita **E** cambia atmosfera, la **rotella** oppure **PagSu e PagGiù** cambiano l’intensità di dieci punti percentuali fra 10% e 100%. La rotella viene letta senza consumare l’evento. Restano prioritari menu, computer, proiettore, oggetti in mano e registrazione o ascolto della take. Fuori mira E mantiene le funzioni preesistenti. La conferma è locale e lascia liberi gli avvisi di doppiaggio.

`ServerAdjustLight` sull’`AVoxPlayerController` invia indice, gesto e rotazione. L’host controlla il personaggio posseduto, mani libere, stato in onda, passo −1/0/+1, volume dello studio, lato, portata e mira. Compensa un ritardo angolare massimo di 15°. La camera arretrata proietta il raggio alla profondità degli occhi e in assenza di camera si usano gli occhi del personaggio. Le posizioni vengono ricavate sul posto.

`AVoxHouse` replica un byte per studio con `FVoxLightSetting`. La regolazione iniziale è Tramonto al 50%. L’host applica subito la modifica, gli ospiti ricevono lo stato attuale anche all’ingresso tardivo. `ReceiveLights` ripete la lettura dopo il montaggio se il pacchetto arriva prima. `TickLighting` aggiorna la dissolvenza nella partita. Per il collaudo si possono leggere `AimedLightPanel` e `GetStudioLight` sulla casa. Nessuna modifica ad assegnazioni, voce o rete del doppiaggio.

Verificati il diff e le dichiarazioni dei comandi negli header locali di UE 5.9. Una simulazione aritmetica separata delle formule ha coperto 56 casi di mira nelle due ali e 1.200 combinazioni di studio, impostazione e gesto, compresi i limiti e l’arrivo anticipato dei dati.

## Consegna

- Compilati editor e gioco Windows in Unreal Engine 5.9. Le modifiche sono nel ramo locale `astra/073-luci-studio`, a partire dall'integrazione 072.
- Superati tutti i 71 test automatici del progetto con `Tools/test.ps1 -SenzaBuild`, compreso `VoxShow.Studio.PannelloLuci` sulle 30 combinazioni di atmosfera e intensità, la codifica, i limiti e la mira.
- In una partita locale sono state verificate le transizioni fra le tre atmosfere e i limiti di intensità. Per i cambi di atmosfera e l'ultimo scatto di intensità sono stati simulati gli input del giocatore. Prima di ogni foto il controllo ha confrontato il valore richiesto e quello raggiunto e ha verificato che lo studio 02 mantenesse la propria impostazione. La sincronizzazione con un secondo giocatore non è stata provata dal vivo.
- Dodici scatti con profilo Epic a 2560 × 1440 in `Saved/Foto/LuciStudio`. Il confronto a camera fissa comprende Tramonto al 10%, al 50% e al 100%, Lavanda e Laguna al 50%. Le altre viste mostrano il pannello, la lettura al minimo, il divano e la regia. Archivio per il telefono in `Saved/Foto/LuciStudio/Studio-01-Luci.zip`.
