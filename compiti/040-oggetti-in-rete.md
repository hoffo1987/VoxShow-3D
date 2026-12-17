# 040 Oggetti in rete

Di Astra · Consegnato · M1 · 17 dicembre 2026

## Cosa

L'utente ha chiesto che chiunque possa prendere, spostare e lanciare gli oggetti interagibili
nella partita e che gli altri vedano la stessa azione. Si estendono gli arredi del 024 alla
mappa condivisa della prima serata.

## Criteri

- L'host e ogni ospite possono prendere, allontanare, ruotare, lasciare e lanciare.
- Un solo giocatore alla volta tiene ciascun oggetto. Due giocatori possono usarne due diversi.
- Il movimento resta fisico durante la presa. La mira si ferma sul primo ostacolo.
- Un ospite che arriva trova gli oggetti nella posa corrente, anche dopo un lancio.
- Uscire dalla partita libera la presa. Il corpo ricade e può essere raccolto.
- La verifica su processi indipendenti confronta posizione e orientamento effettivi.

## Contratti usati

`CONTRATTI.md`, oggetti della sala prove e rete. `AVoxCharacter`, `AVoxHouse` e `AVoxStudioProp`.

## Domande

- Per Claude: aggiornare «Oggetti della sala prove» con il funzionamento in rete descritto qui.

## Consegna

Ramo `astra/040-oggetti-in-rete`, [#40](https://github.com/hoffo1987/VoxShow-3D/pull/40).
Versione Windows 0.0.4, la stessa per tutti i giocatori.

### Oggetti mobili

| Dove | Quanti | Cosa si prende |
|---|---:|---|
| Studio 01, archivi | 6 | Bobine sciolte sui due scaffali |
| Studio 01, regia | 5 | Cuffie, mouse, tastiera, rivista, occhiali |
| Studio 01, zona divano | 8 | Cuscino, guanciale, rivista, libro, tazza, piattino, due biscotti |
| Studi 02–08 | 7 | Un libro sul tavolino di ciascuno studio |
| Cinema | 4 | Secchielli di popcorn sulle poltrone |

Le bobine del proiettore, il mobilio, gli apparecchi installati e le decorazioni incorporate
nelle superfici, come le bottiglie del bancone, restano parte del rispettivo modello.
Il rullo della serata conserva le regole del 021 e del 028. Il cavo delle cuffie e il riordino
generale con Backspace rimangono comandi della visita locale.

### Come provarli

Punta un oggetto entro 2,25 m e premi **F**. Con la rotella regoli la distanza, con **Z** e **X**
ruoti l'oggetto. Con **F** o il tasto destro lo lasci cadere. Tieni premuto il sinistro fino alla
carica desiderata e rilascialo per lanciare. La carica raggiunge il massimo in 0,82 secondi.

### Rete

`UVoxGrabComponent` appartiene al personaggio. L'host ripete la mira dalla posizione degli occhi
del giocatore e controlla la disponibilità dell'oggetto. Solo il server applica il vincolo
elastico della presa, la carica e l'impulso in base a massa, direzione e movimento del giocatore.
Se il percorso della presa si interrompe contro una parete, la mano lascia l'oggetto.

`AVoxHouse` usa lo stesso ordine di allestimento su ogni macchina. Per ciascun indice conserva
la posa dopo la fisica, la quiete, l'identità di chi lo tiene, la carica e il numero di lanci.
Gli ospiti usano corpi di sola interrogazione e interpolano i movimenti. La prima posa e quella di
quiete si applicano subito. La posa finale resta disponibile a chi si collega in ritardo.
Gli oggetti fuori dai limiti esterni della mappa tornano alla posizione d'origine.

Sul personaggio remoto la mano segue l'oggetto fino al limite anatomico del braccio.
Ciascun PC calcola la piega dei cuscini e l'apertura dell'archetto delle cuffie.
Le prese e gli urti della stoffa arrivano in coordinate locali, senza trasmettere tutti i vertici.

### Prove ripetibili

Chiudi l'editor. Dalla radice del progetto usa PowerShell. Le prove avviano al massimo due
processi per volta su 127.0.0.1. La prova principale avvia un ospite nuovo dopo l'uscita del primo.

| Comando | Verifica |
|---|---|
| `Tools\prova_oggetti.ps1 -Pacchetto` | Contesa, rotazione, distanza, lancio, ripresa da parte dell'altro giocatore, scollegamento e rientro |
| `Tools\prova_oggetti.ps1 -Pacchetto -Tutti` | Mira nella posizione originale e prova di F, sollevamento, carica e volo per tutti gli oggetti. Verifica anche due prese simultanee |
| `Tools\prova_oggetti.ps1 -Pacchetto -ConRitardo` | Prova principale con 50 ms di ritardo e 2% di perdita in uscita su ciascun processo |
| `Tools\prova_oggetti.ps1 -Pacchetto -ConFoto` | Tre inquadrature dell'host in `Saved/Foto/Oggetti` durante la prova principale |

Con l'editor già compilato usa `-SenzaBuild` al posto di `-Pacchetto`. I rapporti sono
in `Saved/oggetti*-report.txt`. La mira in sede cerca un punto con spazio per la capsula del
personaggio e un percorso libero dagli occhi fino alla superficie. Per isolare i lanci
dagli arredi la prova porta poi un oggetto per volta nella stessa corsia libera.
Per libro e cuscino la prova principale confronta le trasformazioni dei corpi a riposo nei
processi separati. Le tolleranze sono 1 cm sulla posizione e 2 gradi sull'orientamento.

### Risultati del 17 dicembre

- `Tools\test.ps1 -SenzaBuild`, 53 test su 53 e verifiche della pianta e delle due ali.
- Windows Development 0.0.4. Un'unica mappa `L_Casa`, 494 risorse del progetto. Preparazione
  dei contenuti senza errori o avvisi. Tutti i 49 file dello ZIP corrispondono per dimensione
  e CRC alla copia usata nelle prove.
- `-ConFoto`, 21 controlli su 21. Scarto massimo a riposo di 0,49 mm e 0,03°.
  La mano del personaggio remoto si appoggia al bordo inferiore del libro.
- `-Tutti`, 34 su 34. Raggiungibili 30 oggetti su 30. L'ospite ha usato il tasto F simulato
  per ogni presa e i comandi di carica e lancio del personaggio. Entrambe le copie hanno
  registrato 30 voli. Durante il lancio della bobina da parte dell'ospite, l'host ha
  mantenuto la presa sul proprio libro.
- `-ConRitardo`, 21 su 21. Il libro e il cuscino avevano uno scarto massimo a riposo di
  0,52 mm e 0,03° fra i due processi. L'ospite ha rilevato 19 campioni del volo del libro
  e l'ospite rientrato 18 del cuscino. Le misure a riposo non descrivono il ritardo durante il volo.
- `Tools\rete.ps1 -Pacchetto -ConVideo`, 90 controlli su 90. L'ospite è tornato in platea
  a 13,48 s di proiezione. Nei due giri con video reale nessun salto, scarto medio di
  13 e 14 ms. Gli avvisi di ffmpeg provengono dal file di solo testo della prova
  `Vox.ProvaSerata`.

Prova locale con host e un ospite alla volta. Restano da verificare la connessione Steam fra
PC diversi e una serata a otto persone. Se la rotella allontana l'oggetto oltre la portata
del braccio, la mano lo segue solo fino alla massima estensione.
