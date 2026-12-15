# Decisioni

Le decisioni di partenza sono nel `BRIEF.md` del 15 dicembre 2026, dalle risposte dell'utente al questionario.
Da qui in poi ogni decisione si aggiunge in fondo: chi propone la scrive «da confermare», l'utente la conferma o la cambia.

## Proposte del brief da confermare

| # | Proposta | Stato |
|---|---|---|
| 1 | Solo amici, su invito: niente stanze pubbliche né matchmaking. | da confermare |
| 2 | Steam: l'host fa da server, relay di Valve con SteamSockets, App ID di prova 480 in sviluppo. | da confermare |
| 3 | PC di riferimento: 60 fps a 1080p, dettagli medi, scheda della classe GTX 1660 o RX 580. | da confermare |
| 4 | Italiano all'uscita, tutte le scritte in tabelle di traduzione fin dal primo giorno. | da confermare |
| 5 | Una scena alla volta, con la scaletta come in VoxShow. | da confermare |
| 6 | Foyer a metà corridoio, con l'ingresso. | da confermare |
| 7 | Un computer in ogni stanza: terminale del giocatore; quello dell'host è anche la regia. | da confermare |
| 8 | Visitatori mandati via con una botola o un ventilatore gigante; si sceglie al collaudo. | da confermare |
| 9 | ON AIR: chi doppia non sente i visitatori; loro sentono lui e vedono la clip ritardata quanto la voce. | da confermare |
| 10 | Nelle stanze, i poster dei film doppiati davvero. | da confermare |
| 11 | Steam Audio per la voce: HRTF, occlusione, porte, riverbero. Le regole delle porte stanno sopra la fisica. | da confermare |
| 12 | Personaggi, oggetti e animazioni da asset pronti; concept con Nano Banana 3. | da confermare |
| 13 | Interfacce costruite dal codice, con l'aspetto in un file di token. | da confermare |
| 14 | ffmpeg (build LGPL) installato con il gioco, per convertire i video dei pack. | da confermare |
| 15 | La Sala montaggio resta in VoxShow 2D e il gioco 3D la apre con un tasto. | da confermare |
| 16 | Scena dimostrativa: «Tears of Steel» della Blender Foundation (CC BY 3.0). | da confermare |
| 17 | «Oscar» per scherzo, votati da tutti; nessuna classifica. | da confermare |
| 18 | Ripresa dell'host: la lobby passa a un altro giocatore, stato e take già copiati su un secondo PC. | da confermare |
| 19 | Claude lavora sul PC dell'utente, per compilare e provare da solo. | confermata: sessione locale |

## Altre proposte da confermare

| # | Proposta | Chi | Stato |
|---|---|---|---|
| 20 | Unreal MCP per guardare, provare e lanciare gli script dentro l'editor; quello che deve restare si scrive in script e dati di testo (vedi sotto). | Claude, compito 001 | da confermare |

### 20. Come usare Unreal MCP

Provato il 15 dicembre sul PC dell'utente, con il plugin `ModelContextProtocol` di UE 5.9 (sperimentale). È un
server HTTP sul PC (`http://localhost:8000/mcp`) con gli strumenti dell'editor. Claude ha:
- letto il livello aperto e gli attori;
- creato un livello, aggiunto un cubo, spostato e scalato un attore, salvato;
- eseguito Python nell'editor: anche `genera_mappa.py` con una pianta cambiata (corridoio più lungo e una stanza in
  più), e la mappa è cambiata;
- fatto foto della scena da punti scelti e le ha guardate. Così ha trovato le targhette illeggibili e le ha corrette.

Non è riuscito a cancellare un asset ancora caricato nell'editor.

La proposta:
1. **Si usa per guardare e provare.** Controllare livelli e asset, fare foto da punti fissi, eseguire gli script e i
   test, vedere subito l'effetto di una modifica.
2. **Quello che deve restare non si fa a mano con MCP.** Va in uno script di `Tools/`, in un JSON di `Data/` o nel C++,
   che si rilanciano e si rivedono come testo. Un `.uasset` cambiato via MCP è un binario: l'altro agente non lo può
   rivedere e va bloccato con `git lfs lock`. Resta la regola «testo prima dei binari».
3. **Il server non si accende da solo.** Gli agenti aprono un editor senza finestra con il server acceso
   (`Tools/editor_mcp.ps1`) e lo chiudono a fine lavoro. Nell'editor dell'utente il server si accende solo quando
   l'utente lo chiede (Preferenze dell'editor, Agentic Workflows, Model Context Protocol). Con l'editor aperto non si compila.
4. **Astra.** Lavora anche lui sul PC dell'utente (proposta 21), quindi può collegarsi allo stesso server. Lo usa per
   guardare la casa con i suoi modelli dentro e per fare le foto per la direzione artistica. Si apre un editor di
   Unreal alla volta: chi lo apre lo chiude quando ha finito, e mentre è aperto Claude non compila. Anche per Astra
   quello che deve restare va in script e file di testo, consegnati dentro un compito.

## Registro

| Data | Decisione | Chi | Perché |
|---|---|---|---|
| 2026-12-15 | Unreal Engine 5.9, fissata per tutto lo sviluppo (al posto della 5.8.4 installata). | utente | È uscita il 10 dicembre: più editor guidabile da Python e Unreal MCP per gli agenti; ultima grande versione prima di UE6. |
| 2026-12-15 | Il `main` di `voxshow` (0.9.6, Sala montaggio) è su GitHub. | utente | Serve a Claude e Astra per leggerlo. |
| 2026-12-15 | Correzione al brief: l'editor dei pack esiste già, è la Sala montaggio (0.9.0–0.9.6) sul `main` del PC dell'utente. | utente | Il brief diceva che non esisteva perché su GitHub non c'è. |
