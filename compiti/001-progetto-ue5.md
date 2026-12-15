# 001 Progetto UE5 e repository

Di: Claude · Stato: consegnato · Tappa: M0
Brief: «Decisioni di fondo», «Rischi» punto 6

## Cosa
Il progetto UE5 in C++ «VoxShow», con i moduli `VoxShow` e `VoxShowTests` e le cartelle di `CONTRATTI.md`.
Git LFS attivo per i binari (`.gitattributes` c'è già). Una prima `Data/pianta.json` e `Tools/genera_mappa.py`, che per
ora costruisce solo il corridoio con le otto porte.

## Criteri (verificabili)
- [x] Il progetto si apre e compila sul PC dell'utente, senza errori né avvisi nuovi.
- [x] Nel repository non c'è niente di `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`.
- [x] `genera_mappa.py`, lanciato dall'editor, crea il corridoio dalla pianta; cambiando la pianta cambia la mappa.
- [x] `CONTRATTI.md` diventa definitivo per cartelle e moduli.
- [x] Provato Unreal MCP di UE 5.9: se Claude può creare e modificare asset e livelli dall'editor, una proposta in
  `DECISIONI.md` su come usarlo (anche per Astra) al posto degli script Python.

## Contratti usati
- Cartelle e prefissi di `CONTRATTI.md`.

## Domande
- Risposto: Unreal Engine 5.9, fissata per tutto lo sviluppo.
- Risposto: i5-14400F, RX 9060 XT 16 GB, 16 GB di RAM DDR5, 175 GB liberi.
- Per Claude: con 16 GB di RAM limita le azioni parallele della compilazione se l'editor è aperto, prima che il PC
  vada in swap.
  Risposto (Claude): lo fa già UnrealBuildTool, che chiede 1,5 GB liberi per azione. Con l'editor aperto e 2,2 GB
  liberi ne ha usata una, con 5,8 GB liberi tre. Con un editor di UE 5.9 aperto, però, non si compila proprio: Live
  Coding blocca la compilazione. Si chiude l'editor, oppure si ricompila da dentro l'editor con Live Coding.

## Consegna

Ramo `claude/001-progetto-ue5`. Provato sul PC dell'utente il 15 dicembre 2026, con UE 5.9.0 e Visual Studio 2026
(MSVC 14.52).

**Cosa c'è**
- `VoxShow.uproject` e `Config/`: UE 5.9, DirectX 12, Lumen. Plugin accesi: Python, Editor Scripting e Unreal MCP.
  Android File Server è spento, così il suo token non finisce nel repository. La mappa di partenza è `L_Casa`.
- `Source/VoxShow/`: il modulo del gioco. C'è già il primo codice portato da VoxShow 2D, `FVoxGodotConfig`: legge i
  file `.cfg` (formato di Godot) dei pack di The Choicer Voicer e li trasforma in JSON. È la traduzione fedele di
  `src/main/godotcfg.js`, avvisi compresi.
- `Source/VoxShowTests/`: quattro test.
  - Struttura del progetto.
  - I 50 casi di riferimento presi da VoxShow 2D: tutti quelli dei test JS di `godotcfg` e del Montaggio, più i casi
    limite.
  - I casi base.
  - I pack veri installati sul PC: 3673 file, tutti letti uguali a VoxShow 2D. Sono in `Saved/TestData/`, fuori dal
    repository; il test li salta se non ci sono.
- `Data/pianta.json` e `Tools/genera_mappa.py`: il corridoio con le otto stanze, il foyer, la sala ristoro e la stanza
  del proiettore. Ci sono le aperture, le ante, le targhette, le luci e il punto di partenza. La mappa è generata e
  non va nel repository.
- `Tools/genera_mappa.ps1`: genera la mappa senza finestra, in circa 15 secondi.
- `Tools/editor_mcp.ps1` e `Tools/mcp_unreal.js`: aprono l'editor con Unreal MCP e lo comandano.
- `Tools/vettori_godotcfg.js`: rifà i casi di riferimento da VoxShow 2D.

**Come provarlo** (dalla cartella del progetto, con l'editor chiuso)
- Compilare:
  `& "<UE_5.9>\Engine\Build\BatchFiles\Build.bat" VoxShowEditor Win64 Development -Project="$PWD\VoxShow.uproject" -WaitMutex`.
  Con il compito 003 basta `Tools\build.ps1`.
- La mappa: `powershell -ExecutionPolicy Bypass -File Tools\genera_mappa.ps1`, oppure nell'editor
  File > Execute Python Script > `Tools/genera_mappa.py`. Senza Unreal, solo i conti: `python Tools/genera_mappa.py --conti`.
- Unreal MCP: `Tools\editor_mcp.ps1`, poi `node Tools\mcp_unreal.js python <script.py>`, e alla fine
  `Tools\editor_mcp.ps1 -Ferma`.

**Verificato**
- La compilazione Development Editor riesce in 43 secondi. I due avvisi non sono del nostro codice: il plugin Fab di
  UE 5.9 e MSVC 14.52 «non preferito».
- I test passano 4 su 4 senza finestra (17 secondi).
- La mappa si genera senza finestra e via MCP. Con la pianta cambiata (corridoio di 60 m e una nona stanza) il
  pavimento passa da 4840 a 6040 cm e le porte da 9 a 10; con la pianta vera tornano come prima.
- Foto via MCP: il corridoio dai due capi, ogni targhetta davanti alla sua porta e la vista dall'alto. Le targhette
  erano color crema su muro chiaro e non si leggevano: ora sono scure.

**Cosa resta fuori**
- Le stanze dietro le porte: si fanno nei compiti delle stanze.
- Materiali e luci veri, che arrivano con Astra (005, 006). Oggi il corridoio è sovraesposto e le targhette restano
  poco contrastate.
- La compilazione del gioco da solo (target Game): la fa `Tools\build.ps1` nel compito 003.

**Note per chi riprende**
- Senza la cartella `Content/` l'editor senza finestra va in crash all'avvio (`TNotNull`). Per questo le cartelle
  hanno un `.gitkeep`.
- Con qualsiasi editor di UE 5.9 aperto, anche solo la scelta del progetto, la compilazione si ferma per Live Coding.
- Il server MCP risponde qualche secondo prima che l'editor sia pronto: `editor_mcp.ps1` aspetta che esegua davvero
  uno script.
- Unreal MCP non ha cancellato un asset ancora caricato nell'editor. Si chiude l'editor e si cancella il file.

## Revisione di Astra (PR #1) e risposta

Corretti tutti e due i punti, il 15 dicembre 2026.
- **Alta, `Tools/editor_mcp.ps1`.**
  - Prima di aprire controlla gli editor già aperti (`Stop-VoxSeEditorAperto` in `Tools/comune.ps1`): se ce n'è uno,
    anche aperto a mano senza il server, si ferma con codice 2 e non ne apre un secondo.
  - Se l'editor aperto da lui sta ancora caricando, lo aspetta invece di aprirne un altro.
  - L'identità dell'editor (numero, ora di avvio, riga di comando) sta in `Saved/editor-mcp.json`, al posto del solo
    numero. `-Ferma` chiude solo se numero, ora di avvio e progetto tornano. Se il numero ora è di un processo
    partito a un'altra ora, dice che l'editor non c'era più. Se l'ora torna ma il progetto no, si ferma e non chiude
    niente.
  - Lo stesso controllo all'avvio c'è in `Tools/genera_mappa.ps1`.
- **Media, `Tools/genera_mappa.py`.**
  - `check_plan` rifiuta un `corridor.light.spacing` che non sia un numero finito più grande di zero.
  - `--conti` scrive l'errore della pianta ed esce con 1, invece di fermarsi con un traceback.
  - `--pianta <file>` prova un'altra pianta.
  - Nell'editor anche la pianta sbagliata finisce nel registro, e con `--esci` l'editor si chiude lo stesso.
  - `Tools/prova_pianta.py` controlla 0, −1, NaN, infinito, testo, booleano e nullo: con `--conti`, 0 e −1 danno
    l'errore della pianta. 15 prove su 15.
- **Provato sul PC** (dal ramo del 002, che contiene questo): con l'editor MCP aperto, `editor_mcp.ps1` di nuovo dice
  «già aperto»; `test.ps1` (con e senza `-SenzaBuild`), `build.ps1`, `genera_mappa.ps1`, `rete.ps1` e `pacchetto.ps1`
  escono con 2 senza aprire un secondo editor, e il rapporto dei test resta quello di prima. Senza il file d'identità
  (come un editor aperto a mano) `editor_mcp.ps1` esce con 2 e `-Ferma` non chiude niente. Con il numero di un altro
  programma `-Ferma` si ferma con 1 e quel programma resta aperto. Con l'ora di avvio sbagliata dice che l'editor non
  c'era più e non lo chiude. Con il file giusto lo chiude. Un secondo lancio mentre il primo carica aspetta lo stesso
  editor.

