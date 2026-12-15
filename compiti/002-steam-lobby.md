# 002 Steam in sviluppo e lobby su invito

Di: Claude · Stato: consegnato · Tappa: M0
Brief: «Decisioni di fondo», riga Online

## Cosa
Steam con l'App ID di prova 480 e il plugin SteamSockets. L'host apre una lobby privata e invita dalla lista amici di
Steam; chi accetta entra nella partita, dove l'host fa da server. Niente porte da aprire, niente Hamachi.

## Criteri (verificabili)
- [x] Due PC su reti diverse, con due account Steam, entrano nella stessa partita con un invito. Provato dall'utente
  con un amico il 15 dicembre 2026, con lo zip 0.0.2: vedi «Provato con un amico».
- [x] Fino a 8 giocatori; il nono riceve un messaggio chiaro. Provato sul PC con il limite abbassato a 2.
- [x] Senza Steam aperto il gioco parte lo stesso, in «Doppia da solo», e lo dice.

## Contratti usati
- `CONTRATTI.md`, voce «Rete» (nuova) e plugin accesi.

## Domande
- Per l'utente: servono due account Steam per provare; hai un amico disponibile o un secondo account? Risolta: un
  amico, il 15 dicembre 2026.

## Consegna

Ramo `claude/002-steam-lobby`, che parte da `claude/003-build-test`: va unito dopo il 001 e il 003. Provato sul PC
dell'utente il 15 dicembre 2026, prima con Steam chiuso e poi con Steam aperto.

**Cosa c'è**
- **La serata** (`UVoxSessionSubsystem`, in `Source/VoxShow/.../Net/`):
  - «Ospita una serata» apre una lobby privata di Steam con 8 posti e ricarica la casa con questo PC come server;
  - «Invita amici» apre la finestra degli inviti di Steam;
  - chi accetta un invito entra nella lobby e si collega all'host passando dal relay di Valve (Steam Sockets);
  - chi era già in una serata ne esce prima di entrare nell'altra;
  - se la linea cade, o l'host chiude, si torna alla casa vuota con un messaggio che dice perché.
- **Le regole** (`FVoxNetRules`): al massimo 8 giocatori, host compreso, e i messaggi in italiano per ogni errore di
  rete o di ingresso. Il limite lo fa rispettare `AVoxGameSession`: il nono legge «La serata è piena: ci sono già 8
  giocatori su 8.».
- **Senza Steam** il motore ripiega da solo sul sottosistema NULL e sulla linea IP; il menu dice che si gioca solo
  «Doppia da solo» e come fare per giocare con gli amici. Il bottone «Ospita una serata» resta spento.
- **Per vedersi in partita**, provvisori:
  - `AVoxCharacter`, un cilindro alto 170 cm con una visiera e il nome di Steam sopra la testa, in prima persona;
  - `AVoxPlayerController`: W A S D, mouse, spazio, Esc per il menu. I comandi sono creati nel codice, senza asset;
  - `AVoxGameMode` mette chi entra accanto agli altri, in tre file da tre nel corridoio.
- **Il menu di prova** (`UI/SVoxNetMenu`), in Slate: com'è Steam, dove sei, l'ultimo avviso e i bottoni che servono
  in quel momento. Si rifà con i token di Astra (compito 005).
- **Configurazione**: Steam con l'App ID 480, Steam Sockets come linea della partita con la linea IP di riserva, la
  modalità di gioco di base, la mappa e le forme di base nel pacchetto. Plugin in `VoxShow.uproject`.
- **Test**:
  - `VoxShow.Rete.Regole.Giocatori` e `VoxShow.Rete.Regole.Messaggi`;
  - `Tools/rete.ps1`: la prova di rete su un PC solo (sotto), con `-ConSteam` anche la lobby di Steam.
- **Il pacchetto per gli amici**: `Tools/pacchetto.ps1` e `Tools/LEGGIMI-amici.txt`. La versione passa a 0.0.2.
- **La mappa**: le luci del corridoio ora sono mobili (`Tools/genera_mappa.py`). Con le luci fisse Unreal scriveva in
  rosso «LIGHTING NEEDS TO BE REBUILT» sullo schermo, anche nel pacchetto; con Lumen la luce precalcolata non serve.

**Verificato**
- `build.ps1`: `build: OK, VoxShowEditor Development`, senza avvisi nostri.
- `test.ps1`: `test: OK, 6 su 6`.
- `rete.ps1`: `rete: OK, 6 su 6`. Tre istanze del gioco senza finestra, in rete locale su 127.0.0.1:
  - l'host apre la serata con 2 posti (il limite abbassato con `-VoxMaxGiocatori=2`);
  - il primo ospite entra e l'host lo conta, 2 su 2;
  - il secondo ospite resta fuori e nel suo registro c'è «La serata è piena: ci sono già 2 giocatori su 2.»;
  - con Steam chiuso il gioco parte e dice che si gioca solo «Doppia da solo».
- Il menu, fotografato con la grafica accesa a 1600×900: si legge, e senza Steam «Ospita una serata» è spento.
- `pacchetto.ps1`: `pacchetto: OK, VoxShow 3D 0.0.2 Development in 1.3 min: …\Saved\VoxShow-3D-0.0.2.zip (293 MB)`.
  Il primo giro, con tutti gli shader, ci ha messo meno di 3 minuti. Nello zip non ci sono i `.pdb`.
- `rete.ps1 -Pacchetto`: la stessa prova di rete con il gioco cucinato invece dell'editor, `rete: OK, 6 su 6`. Nel
  pacchetto c'è la libreria di Steam (`steam_api64.dll`).
- `rete.ps1 -ConSteam`, con Steam aperto e l'account dell'utente: `rete: OK, 8 su 8`. Nel registro dell'host:
  - Steam risponde con l'App ID 480;
  - la serata è una lobby di Steam con 8 posti, inviti sì e «Unisciti» dalla lista amici no;
  - l'host ascolta con `SteamSocketsNetDriver` e il relay di Valve risponde.
  Al primo tentativo il relay ha dato «HTTP 504» e al secondo ha risposto: Steam Sockets riprova da solo.

**Provato con un amico** (15 dicembre 2026, zip 0.0.2, due PC e due account Steam)
- L'utente ha aperto la serata e invitato l'amico dalla finestra di Steam. L'amico ha accettato ed è entrato: nel
  registro dell'host «Join succeeded» e «rete: entrato un giocatore, 2 su 8», con la connessione attraverso il relay
  di Valve (Francoforte, circa 75 ms). L'utente conferma che funziona.
- Se in futuro qualcuno non entra, servono i due registri, quello dell'host e quello dell'ospite:
  `VoxShow\Saved\Logs\VoxShow.log` dentro la cartella del gioco.
- Prima di questa prova, all'apertura del gioco il PC dell'utente si è bloccato del tutto. Windows ha registrato un
  errore hardware irreversibile, lo stesso del 23 novembre, quando VoxShow 3D non c'era: non è un errore del gioco.
  Consigliati il BIOS nuovo e la RAM senza XMP.

**Cosa resta fuori**
- La «Doppia da solo» vera e propria: per ora è solo la casa vuota. Arriva con i compiti del gioco.
- Un nome e un'icona su Steam: con l'App ID 480 gli amici vedono «Spacewar». Quelli veri arrivano con l'App ID nostro
  (M4, 100 dollari a Steam Direct).
- Entrare con «Unisciti» dalla lista amici, senza invito: spento apposta, la serata è solo su invito.
- La voce: compito 004.
- I plugin per gli agenti (Python, Editor Scripting, Unreal MCP) finiscono anche nel pacchetto: il registro del gioco
  carica Unreal MCP, ma senza server (si accende solo con l'opzione di `editor_mcp.ps1`). Da limitare all'editor con
  `TargetAllowList` nel `.uproject`, al prossimo pacchetto.

**Note**
- Con l'App ID 480 VoxShow va aperto prima di accettare l'invito. A gioco chiuso, Steam prova ad aprire Spacewar.
  Steam lancia da solo il gioco giusto solo con il nostro App ID.
- Le prove di rete ascoltano solo su questo PC (`-multihome=127.0.0.1`): Windows non chiede il permesso del firewall
  e non esce niente in rete. Il gioco vero invece usa il relay di Steam, che non ha bisogno di porte aperte. Il
  firewall potrebbe chiedere il permesso la prima volta: va detto sì (è nel LEGGIMI degli amici).
- L'eseguibile si chiama `VoxShow.exe` come quello di VoxShow 2D: sono in cartelle diverse e non si disturbano, ma
  nel Gestione attività sembrano uguali.
- Le righe del registro sulla rete cominciano con `rete:`: `Tools/rete.ps1` le cerca, quindi se cambiano va cambiato
  anche lo script.
