# Contratti

Quello che codice e asset devono avere in comune: nomi, cartelle, classi base, formati dei dati.
Lo aggiorna Claude; Astra propone le modifiche in un compito. Definitivo per cartelle e moduli dal compito 001
(15 dicembre 2026); il resto si fissa con i compiti che lo usano.

- **Engine.** Unreal Engine 5.9 (`EngineAssociation` `"5.9"` nel `.uproject`), C++, solo Windows (DirectX 12, Lumen).
  Gli script trovano l'engine dal registro di Windows o dalla variabile `UE_ROOT`.
- **Prefissi di UE.** `A` per gli attori, `U` per gli oggetti, `F` per le strutture; nel codice del gioco dopo il
  prefisso viene `Vox` (`AVoxDoor`, `FVoxGodotConfig`). Per gli asset: `BP_`, `WBP_`, `M_`, `MI_`, `T_`, `SM_`, `SK_`,
  `ABP_`, `DT_`; i livelli `L_`.
- **Moduli.**
  - `VoxShow` (Runtime): il gioco. Registro `LogVoxShow`. Il codice sta in `Public/<Area>/` e `Private/<Area>/`, con
    un'area per argomento (per esempio `Packs/` per i pack di The Choicer Voicer).
  - `VoxShowTests` (Editor): solo i test automatici. I nomi dei test sono `VoxShow.<Area>.<Cosa>`; si lanciano tutti
    con il filtro `VoxShow`.
- **Plugin accesi.** Python Script, Editor Scripting Utilities, Unreal MCP (`ModelContextProtocol`), Enhanced Input,
  Online Subsystem (con Utils, Null e Steam), Steam Sockets. Android File Server è spento.
- **Cartelle.**
  - `Source/VoxShow/`: il codice;
  - `Source/VoxShowTests/`: i test automatici; in `Source/VoxShowTests/Data/` i valori di riferimento, generati da
    VoxShow 2D con gli script `Tools/vettori_*.js` (non si scrivono a mano);
  - `Content/VoxShow/{Mappa,Stanze,Personaggi,Interfaccia,Audio,Materiali}`: gli asset;
  - `Config/`: le impostazioni del progetto (`Default*.ini`);
  - `Data/`: JSON e CSV;
  - `Tools/`: script Python dell'editor e script di build (PowerShell, e Node per quello che legge VoxShow 2D);
  - `docs/arte/`: concept e tavole di Astra;
  - `compiti/`: un file per compito (modello in `COLLABORAZIONE.md`).
  - Mai nel repository: `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`, `Content/Developers/`, la mappa
    generata. I dati veri presi dal PC dell'utente per i test (per esempio i pack installati) stanno in
    `Saved/TestData/`.
- **Token dell'interfaccia.** In `Data/ui-token.json`: colori per ruolo, sei misure di testo, spazi, raggi, durate.
  Astra li propone, il codice li legge, nessun valore scritto a mano nei widget (la regola dei token di VoxShow).
- **La pianta.** `Data/pianta.json` descrive la casa, in centimetri:
  - `wall` (spessore, altezza), `door` (larghezza, altezza);
  - `corridor`: lungo l'asse X da 0 (sala ristoro) a `length` (stanza del proiettore), centrato su y = 0, con le luci;
  - `rooms`: `id`, `name` (la targhetta), `kind`, `side` (`left` y negativa, `right` y positiva, `start`, `end`), `at`
    (x del centro dell'apertura sui lati, y sulle testate), `entrance` (`door` o `opening`), `width` facoltativa;
  - `spawn`: dove si parte.
  `Tools/genera_mappa.py` costruisce da lì la mappa grezza `/Game/VoxShow/Mappa/L_Casa`, che è anche la mappa di
  partenza di editor e gioco. Ogni pezzo generato ha il tag `VoxGenerato` e a ogni giro si rifà. La mappa non si salva
  nel repository e non si tocca a mano: si cambia la pianta (o lo script) e si rigenera.
- **Rete** (compito 002).
  - Steam con l'App ID di prova 480 (`Config/DefaultEngine.ini`): in sviluppo il gioco non va pubblicato. L'App ID
    vero arriva con la tappa M4.
  - Una serata è una lobby privata di Steam: si entra solo su invito. L'host fa da server (listen server) e il
    traffico passa dal relay di Valve (Steam Sockets), quindi niente porte da aprire.
  - Al massimo 8 giocatori, host compreso (`FVoxNetRules::MaxPlayers`); al nono `AVoxGameSession` risponde con un
    messaggio in italiano.
  - Senza Steam aperto il motore ripiega sul sottosistema NULL e il gioco resta in «Doppia da solo».
  - Host e ospiti devono avere la stessa versione (`ProjectVersion` in `Config/DefaultGame.ini`): si alza a ogni
    pacchetto dato agli amici.
  - Le classi: `UVoxSessionSubsystem` (la serata: apre, invita, entra, esce), `AVoxGameMode`, `AVoxGameSession`,
    `AVoxPlayerController` (comandi e menu), `AVoxCharacter` (il giocatore, provvisorio fino ai personaggi di Astra).
  - Per le prove: i comandi della console `Vox.Ospita`, `Vox.Invita`, `Vox.Entra [indirizzo]`, `Vox.Lascia` e
    `Vox.Stato`. Sulla riga di comando, `-VoxLan` (la serata in rete locale, senza Steam) e `-VoxMaxGiocatori=N`. Le
    righe del registro sulla rete cominciano con `rete:` e `Tools/rete.ps1` le legge: si cambiano insieme.
- **Le classi base.** La logica vive nelle classi C++; gli asset di Astra le estendono e aggiungono solo aspetto e suoni.
  Prime classi: `AVoxDoor`, `AVoxRoom`, `AVoxScreen`, `AVoxReel`, `AVoxProjector`.
