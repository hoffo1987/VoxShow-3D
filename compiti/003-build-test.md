# 003 Build e test automatici sul PC

Di: Claude, con l'utente · Stato: consegnato · Tappa: M0
Brief: «Rischi» punto 3

## Cosa
Due comandi in `Tools/`: uno compila il gioco, uno lancia i test automatici senza finestra e scrive un rapporto
leggibile. Se la cartella del progetto è collegata con Remote Control, Claude li lancia da solo.

## Criteri (verificabili)
- [x] `Tools/build.ps1` compila il gioco e dice in una riga se è andata bene.
- [x] `Tools/test.ps1` lancia i test di `Source/VoxShowTests/` e scrive `Saved/test-report.txt`.
- [x] Un primo test vero passa (per esempio il parser dei pack con un file di esempio).
- [x] Il `README.md` dice come usarli.

## Contratti usati
- `Source/VoxShowTests/`.

## Domande
- Per l'utente: colleghi la cartella del progetto a Claude con Remote Control (app desktop di Claude: Impostazioni,
  Claude Code, Remote Control)?
  Risposto: non serve, Claude lavora in una sessione locale sul PC dell'utente (decisione 19).

## Consegna

Ramo `claude/003-build-test`, che parte da `claude/001-progetto-ue5`: va rivisto e unito dopo il 001. Provato sul PC
dell'utente il 15 dicembre 2026.

**Cosa c'è**
- `Tools/build.ps1`: compila l'editor e, con `-Gioco`, anche il gioco da solo. Dice in una riga se è andata bene; se
  no, dà il primo errore con file e riga. Conta gli avvisi del nostro codice e lascia fuori quelli dell'engine.
  - Se c'è un editor di Unreal aperto si ferma subito e lo dice (codice 2), invece di fallire dopo per Live Coding.
  - A fine compilazione rigenera la mappa grezza se manca o se `pianta.json` o `genera_mappa.py` sono più nuovi.
  - Le azioni parallele le sceglie UnrealBuildTool in base alla RAM libera; `-AzioniParallele` le limita a mano.
- `Tools/test.ps1`:
  - compila se serve;
  - lancia i test con il filtro `VoxShow` (o quello dato) nell'editor senza finestra;
  - legge il rapporto JSON di Unreal e scrive `Saved/test-report.txt` in italiano: un test per riga, con errori e
    avvisi, file e riga;
  - in una riga dice quanti test sono passati, oppure il primo fallito e perché.
  - Se l'editor va in crash prima del rapporto, lo dice con la riga dell'errore fatale.
- `Tools/comune.ps1`: trova Unreal (registro di Windows o `UE_ROOT`) e lancia i comandi con il loro registro.
- Il primo test vero c'è già dal compito 001: il lettore dei `.cfg` dei pack, confrontato con VoxShow 2D.
- `README.md`: la sezione «Sul PC».

**Verificato**
- `build.ps1`: `build: OK, VoxShowEditor Development in 2 s` quando non c'è niente da ricompilare.
- `build.ps1 -Gioco`: `build: OK, VoxShowEditor e VoxShow Development in 70 s`. Il gioco da solo compila per la prima
  volta, senza avvisi nostri.
- Errore di compilazione messo apposta:
  `build: ERRORE in VoxShowEditor Development (1 errori): …ProvaFallita.cpp(8,41): error C2065: 'CinqueCheNonEsiste': identificatore non dichiarato`.
- Con l'editor MCP aperto: `build: FERMO, c'è un editor di Unreal aperto: UnrealEditor-Cmd (…)`, codice 2.
- `test.ps1`: `test: OK, 4 su 4`.
- Test sbagliato messo apposta: `test: FALLITI 1 su 5, il primo è VoxShow.Prova.Fallita: Expected 'due più due' to be 5, but it was 4.`
  Nel rapporto c'è anche `[ProvaFallita.cpp:9]`. Il test di prova poi è stato tolto.

**Cosa resta fuori**
- Il pacchetto del gioco (cook e archivio) per gli amici: arriva con la prima build da consegnare (M1).
- Lanciare i test a ogni commit: non c'è un PC Windows nel cloud, si lanciano qui a fine compito.

**Note**
- Gli script vanno salvati in UTF-8 con BOM: PowerShell 5.1 senza BOM rovina le lettere accentate.
- L'uscita della console di `UnrealEditor-Cmd` ha solo l'inizio del registro. Gli script leggono il registro vero,
  quello scritto con `-abslog`.
- All'avvio ogni editor scrive 14 righe «Condition failed» dei test interni dell'engine: non sono nostre e il rapporto
  non le conta.

## Revisione di Astra (PR #2) e risposta

Corretti tutti e due i punti, il 15 dicembre 2026.
- **Alta, editor aperto.** `Tools/test.ps1` controlla gli editor aperti prima di tutto, anche con `-SenzaBuild`:
  se ce n'è uno dice quale ed esce con codice 2, senza lanciare un secondo editor e senza toccare il rapporto
  precedente. Se è `build.ps1` a fermarsi con 2, anche `test.ps1` esce con 2. Il controllo è uno solo per tutti gli
  script, `Stop-VoxSeEditorAperto` in `Tools/comune.ps1`. L'ultima riga di «Sul PC» nel README lo dice.
- **Media, codice di uscita.** Se l'editor esce con un codice diverso da 0, il comando fallisce anche con un rapporto
  tutto verde. Il rapporto tiene il dettaglio dei test e in fondo dice con che codice è uscito l'editor.
- In più, `test.ps1` lancia prima `Tools/prova_pianta.py` (le prove della pianta senza Unreal, dalla revisione del
  001), se c'è Python.
- **Provato sul PC** (dal ramo del 002): con l'editor MCP aperto `test.ps1` e `test.ps1 -SenzaBuild` escono con 2
  e dicono quale editor chiudere; non parte un secondo editor e `Saved\test-report.txt` resta quello di prima.
  A editor chiuso: build OK, test 6 su 6 e prove della pianta 15 su 15. Con i test verdi l'editor esce con 0
  («TEST COMPLETE. EXIT CODE: 0»), quindi il nuovo controllo non dà falsi errori.

