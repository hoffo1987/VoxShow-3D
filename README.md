# VoxShow 3D

Party game 3D in prima persona per 2–8 amici. Ognuno doppia le sue battute in una stanza tutta sua; alla fine l'host
porta il rullo al proiettore e tutti guardano il risultato insieme, al cinema. Unreal Engine 5, Windows, Steam.

Da dove partire:

- `BRIEF.md`: cosa facciamo e perché.
- `COLLABORAZIONE.md`: come lavorano l'utente, Claude e Astra.
- `STATO.md`: a che punto siamo e cosa aspetta chi.

Il gioco 2D da cui nasce, con il codice da portare, è nel repository `hoffo1987/voxshow`.

## Sul PC

Servono Unreal Engine 5.9 e Visual Studio 2026 (o 2022 17.14) con gli strumenti C++ per i giochi. Gli script di
`Tools/` trovano l'engine da soli; se non ci riescono, la variabile `UE_ROOT` dice dov'è. Si lanciano dalla cartella
del progetto, con PowerShell.

- La mappa grezza: `powershell -ExecutionPolicy Bypass -File Tools\genera_mappa.ps1` la rifà da `Data/pianta.json`
  (serve il progetto compilato). Non è nel repository: la prima volta va generata.
- L'editor per gli agenti: `Tools\editor_mcp.ps1` apre l'editor senza finestra con Unreal MCP acceso,
  `node Tools\mcp_unreal.js python <script.py>` esegue uno script dentro l'editor, `Tools\editor_mcp.ps1 -Ferma` lo
  chiude.
- Con un editor di UE 5.9 aperto non si compila (Live Coding): prima si chiude.
