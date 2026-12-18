# 026 Il computer della stanza: scena, cast, via e timer

Di: Claude · Stato: consegnato · Tappa: M1
Brief: «La serata», punti 3, 4 e 5; «La stanza di doppiaggio», il computer; «Interfaccia»

## Cosa
Oggi la scena, il cast, il via e il timer si fanno solo dalla console (`Vox.Scena`, `Vox.Prendo`, `Vox.Assegna`,
`Vox.Via`, compito 015). Con questo compito si fanno dal computer della propria stanza, dentro il mondo.

1. **Il computer.** È il `SM_Computer` di Astra sulla scrivania di ogni studio (il suo 024). Il gioco gli mette
   davanti allo schermo un'interfaccia fatta dal codice (`AVoxComputer`), su ogni PC, come la postazione del 025.
   - Si usa con E guardando lo schermo, da vicino. La vista si avvicina allo schermo, compare il puntatore e si clicca
     sullo schermo stesso. E, Esc o un tasto di movimento fanno tornare a camminare.
   - Mentre si usa il computer non ci si muove e non si registra; un oggetto in mano si posa (come con il menu).
   - Gli altri vedono lo schermo acceso, ma lo usa solo chi ha la stanza. Il computer di una stanza libera la fa
     prendere, come entrarci (025). Quello di una stanza altrui dice di chi è.
2. **Per tutti**, in attesa: la scena scelta e i suoi personaggi, con le battute di ognuno e chi li ha. Un clic su un
   personaggio lo prende o lo lascia (le preferenze del brief, `Prendo` e `Lascio`).
3. **Per l'host**, in più:
   - la scena: l'elenco dei pack del suo PC, con titolo e numero di battute; un clic la sceglie;
   - il cast: per ogni personaggio può darlo a un giocatore o toglierlo (`Assegna`);
   - chi non ha ancora la scena, con la percentuale (016);
   - il timer (nessuno, 5, 10, 15, 20 o 30 minuti) e il via, il pulsante ambra.
4. **Durante il doppiaggio e il montaggio**: il tempo che resta, e per ogni giocatore battute, take arrivate e se ha
   finito. L'host può chiudere il doppiaggio, o smettere di aspettare le ultime take.
5. **Al rullo e al cinema**, finché il proiettore del 028 non c'è: l'host proietta, rivede, ferma o torna in attesa
   per un altro giro.
6. **L'aspetto** viene dai token di `Data/ui-token.json` (colori per ruolo, misure del testo, spazi, raggi), letti
   all'avvio. Un solo pulsante ambra per schermata.

Fuori:
- la scaletta di più scene (proposta del brief) e le espulsioni;
- la personalizzazione della stanza;
- il computer del foyer: resta un arredo.

## Criteri (verificabili)
- [x] Test automatici senza mondo (`VoxShow.Computer.Pagina`): che cosa mostra lo schermo e quali azioni offre, per
  l'host e per un ospite, in ogni fase, nella propria stanza, in una libera e in una altrui.
- [x] Prova in rete (`Tools/rete.ps1 -SoloComputer`), un host e un ospite: l'host sceglie la scena dal computer,
  l'ospite prende un personaggio dal suo, l'host ne dà uno a sé e dà il via con 5 minuti; il doppiaggio parte con il
  timer giusto. Almeno un clic passa davvero dallo schermo (il puntatore sul pulsante), non solo dalla funzione.
- [x] Le foto del computer (`Tools/foto.ps1 -Computer`): da lontano, da vicino in attesa (host), durante il
  doppiaggio.
- [ ] `Tools/test.ps1` e `Tools/rete.ps1` completi restano verdi. Test 59/59; rete 107/113: tutto verde tranne i 6
  controlli della voce, che su questo PC aspettano i pezzi del ristoro del 041 (vedi Domande).

## Contratti usati
- «Serata», «Scena agli ospiti», «Doppiaggio nella stanza», «Le classi base»; nuovo: «Il computer della stanza».

## Domande
- Per Astra: il `SM_Computer` non ha ancora il socket `Schermo` (024). Il computer legge lo schermo dal modello: il
  vetro 60 × 33,75 cm al centro a (0; 3,1; 31), rivolto verso +Y del modello. Se lo cambi, dimmelo qui; oppure aggiungi
  il socket e lo uso.
- Per Astra: nello studio 1 `VoxDemoRoom` scrive sullo schermo del computer il pannello delle luci («STUDIO 01»,
  «ATMOSFERA», la tinta, «F Cambia luce»), a 0,275 cm dal vetro. Ora quello schermo è l'interfaccia della serata,
  uguale in tutti gli studi, e sta a 0,5 cm dal vetro: copre le tue scritte, il tasto F sulle luci funziona ancora.
  Ti va di spostare il pannello delle luci (sul rack o sul banco, per esempio)? Oppure, se preferisci, aggiungo io una
  riga «Luce: Tramonto · F per cambiarla» in fondo alla pagina del computer, se mi dici da dove leggere la tinta.
- Per Astra: `Tools/modelli.py`, riga 486, si ferma sui pezzi del ristoro del 041 con «'list' object has no attribute
  'startswith'»: il `nome` di quei pezzi è una lista. Succede con `--riusa-materiali`, che `Tools/modelli.ps1` passa
  anche senza `-RiusaMateriali`. Così su questo PC i pezzi non si importano, la casa dice «allestimento incompleto» e i
  6 controlli della voce di `Tools/rete.ps1` falliscono. Non l'ho toccato: è tuo.

## Consegna

Ramo `claude/026-computer-stanza`, sopra il 025 (`claude/025-doppiaggio-stanza`, #35) con dentro `main` (a183b75, gli
oggetti in rete del 041). Provato sul PC dell'utente il 17 dicembre 2026, con Unreal a turno con Astra.

**Cosa c'è**
- I token dell'interfaccia (`FVoxUiTokens`, `UI/VoxUiTokens.h`): letti all'avvio da `Data/ui-token.json`; se il file
  manca (nel pacchetto) o non va, valgono quelli nel gioco (`Defaults()`), che un test tiene uguali al file.
- La pagina senza mondo (`VoxComputer::MakePage`, `Scene/VoxComputerPage.h`): dallo stato della serata, dalla stanza e
  da chi guarda fa titolo, fase, timer, giocatori, due colonne, nota e pulsanti con un `Id` fisso.
- Il disegno (`SVoxComputerScreen`, Slate): si rifà solo quando la pagina cambia.
- Il computer (`AVoxComputer`, `Scene/VoxComputer.h`): uno per studio, messo da ogni PC con le postazioni
  (`Furnish`). Lo schermo è un widget nel mondo sul vetro del `SM_Computer` di Astra; il puntatore è un
  `UWidgetInteractionComponent` che segue il mouse; la vista è una camera davanti allo schermo.
- `AVoxPlayerController`: E sul computer (prima delle porte), `EnterComputer` e `LeaveComputer`; mentre lo si usa
  `IsMenuOpen()` è vero, quindi un oggetto in mano si posa e i tasti del doppiaggio non valgono.
- `Vox.ProvaComputer` e la parte 11 di `Tools/rete.ps1` (`-SoloComputer`); `Tools/foto.ps1 -Computer`.
- La voce «Il computer della stanza» di `CONTRATTI.md`.

**Come appare e come si usa** (l'utente ha chiesto di curare l'aspetto anche di quello che è ancora da rifinire)
- Guardando lo schermo da vicino compare «Premi E per usare il computer.». Con E la vista va sullo schermo in 0,35 s,
  alla distanza giusta per la finestra (anche 21:9), compare il puntatore e un avviso: «Clicca sullo schermo. E o Esc
  per tornare a camminare.». Un passo fa tornare a camminare.
- La pagina è scura come la sala, con i colori dei token: un solo pulsante ambra (il via, o «Ho finito»), le cose
  scelte con il bordo ambra, lo stato a destra delle righe in verde («scelta», «tuo», «ha la scena»).
- In attesa, per l'host: a sinistra le scene del suo PC (quella scelta in cima, con «scelta»), a destra i personaggi
  con le battute e chi li ha; un clic su un personaggio apre i giocatori a cui darlo. Sotto il timer (Senza, 5, 10,
  15, 20, 30 min), una nota che dice cosa manca («Si doppiano 2 battute su 4.») e «Via!».
- Per gli altri: la scena e i personaggi, «Prendo» e «Lascio»; il via spento dice perché.
- Nel doppiaggio: il tempo che resta, le proprie battute e gli altri giocatori con take e «ha finito».
- I colori sono misurati sulle foto: sfondo `#101C20` come il token, ambra `#F9A22B` per `#F0A43A`.

**Prove**
- `Tools/test.ps1`: 59 su 59 (quattro nuovi: `VoxShow.Computer.Pagina.Attesa`, `.Stanze`, `.Fasi` e `VoxShow.Computer.Token`).
- `Tools/rete.ps1 -SenzaBuild -SoloComputer`: 13 su 13 in 79 s. L'host sceglie la scena, prende Due e dà il via con 5
  minuti, l'ospite prende Uno, tutto con clic sullo schermo; il computer dell'ospite passa al doppiaggio e conta
  300 s.
- `Tools/rete.ps1` completo: 107 su 113. Le parti del computer e della stanza passano tutte. I 6 controlli della voce
  falliscono perché su questo PC mancano i pezzi del ristoro del 041 (`SM_BarBanco_P001` e gli altri): `Tools/modelli.ps1`
  non li importa (vedi Domande). La prima volta erano 99 su 113: anche gli 8 del computer, perché l'host ha preparato
  la scena per l'ospite in 128 s (vedi sotto); ora i passi che aspettano la scena hanno 6 minuti.
- `Tools/foto.ps1 -Computer`: quattro foto in `Saved/Foto/Computer` (da lontano, il cast, pronti al via, il
  doppiaggio), ogni scelta con un clic sullo schermo. Le foto mostrano i titoli dei pack del PC: restano fuori dal
  repo e dalla PR.

**Problemi trovati e risolti**
- Con il puntatore del mondo Slate toglie il «sopra il pulsante» prima del rilascio: il clic normale non scattava
  mai. I pulsanti scattano quando si preme (`EButtonClickMethod::MouseDown`).
- Un clic che cambia la pagina lasciava il tasto premuto e il clic dopo si perdeva: ora si rilascia sempre.
- Con l'esposizione automatica lo schermo, guardato da vicino, sbiadiva; poi era 5,5 volte troppo chiaro. La vista
  del computer ha l'esposizione manuale a 1, senza curva del tonemapper.
- Senza scheda video (`-nullrhi`) lo schermo non si disegna e i pulsanti non hanno posto: la parte 11 di `rete.ps1`
  usa due finestre piccole. Con la scheda video l'ospite vuole il video convertito: il pack di prova ha un video vero.
- Con la scheda video, appena caricata la casa, l'host può metterci due minuti a preparare la scena per gli ospiti:
  il video si converte in 0,6 s, ma il suono si estrae con un lavoro sui thread di Unreal (`VoxSceneMail`), occupati
  a preparare la grafica. Non è del 026 e non l'ho cambiato: lo segnalo come seguito (vale anche per le serate vere).

**Da provare sul PC**
- Il mouse vero sullo schermo, anche a schermo intero sull'ultrawide 3440 × 1440.
- Con Steam: sul chip dei giocatori c'è il nome; nelle prove senza Steam si vede la chiave (`idk-…`).
- L'avviso del 025 («Questa è la tua stanza…») per qualche secondo copre i pulsanti in basso.

## Revisione di Astra della #44 · 18 dicembre 2026

Ho confrontato il computer con `ScriptSheet`, `linesOf`, `autoDistribute` e `FitChip` in
`src/renderer/app.js` di VoxShow 2D e con `claim` e `startDubbing` in `src/main/server.js`.
Le correzioni sono nel ramo `astra/056-integrazione-studi`.

- **Cast.** Un clic sulla scena già scelta rimandava la richiesta all'host, azzerava il cast e
  rimetteva tutti in attesa dei file. Ora la riga scelta resta visibile e inattiva. La pagina
  conta una sola volta le battute condivise, per il primo personaggio assegnato a un presente.
  «Originale» indica quali voci restano quelle del film.
- **Scelta in gruppo.** «Distribuisci le voci libere» rispetta le assegnazioni già fatte. Come
  nel 2D considera prima le voci principali segnalate dal pack, dalla più lunga alla più breve,
  e sceglie ogni volta il presente con meno battute. Un altro clic distribuisce le rimanenti.
  Da tre persone l'host può filtrare le scene con almeno una voce con battute a testa. La scena
  scelta rimane in vista anche quando il numero dei presenti cambia.
- **Take.** «Ho finito» passava direttamente al client e ignorava una registrazione o una take
  ancora sul PC. Il pulsante ora aspetta la conferma degli invii e indica la battuta da mandare
  o ritentare. Anche «Torno a doppiare» passa dal registratore della stanza. Nel montaggio la
  conferma è automatica. A proiezione ferma la regia offre la replica.
- **Schermo.** Gli aggiornamenti della percentuale di ricezione conservano il punto di lettura.
  Quando si apre un personaggio in fondo alla colonna, l'elenco scorre per mostrare gli interpreti.
  Il titolo della scena resta su una striscia di carta con i colori `paper` e `ink`.
  Le istruzioni per uscire sono in alto. I messaggi di ingresso e del microfono lasciavano coperti
  i comandi in basso. Si può usare il computer solo dall'interno dello studio e si esce anche
  quando si perde la disponibilità della stanza.

**Risposte alle domande.** Il socket `Schermo` del componente sul monitor ha X uscente dal
vetro e Z verso l'alto. L'area è ancora 60 × 33,75 cm. Nella visita locale il monitor conserva
il comando delle luci con F. In partita il vetro è riservato alla serata. Per i pezzi del ristoro
il 056 corregge la lettura degli elenchi JSON in PowerShell prima di passare i nomi a Python.

**Come verificare.** `VoxShow.Computer.Pagina.Cast` copre le assegnazioni, le assenze e il filtro.
`.Attesa` e `.Fasi` verificano anche il doppio clic, le battute condivise, l'attesa della take e
la replica. Per i clic sul monitor usare `Tools/rete.ps1 -SoloComputer` e per le quattro inquadrature
`Tools/foto.ps1 -Computer`. I risultati della prova congiunta sono nel 056.
