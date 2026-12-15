# VoxShow 3D

Party game 3D di doppiaggio in Unreal Engine 5 (C++), solo Windows, online con Steam. Nasce da VoxShow 2D
(`hoffo1987/voxshow`), di cui porta la logica: filtri voce, take a pezzi, sincronia del Guarda, pack di The Choicer Voicer.

- Leggi `AGENTS.md`: vale anche per Claude. Il ruolo di Claude è il codice (`COLLABORAZIONE.md`).
- Dal cloud UE5 non si compila né si avvia: si compila sul PC Windows dell'utente, meglio se la cartella del progetto è
  collegata alla sessione con Remote Control. Senza, scrivi il codice e lascia nel compito i passi esatti per provarlo.
- Sul PC: `Tools\build.ps1` compila, `Tools\test.ps1` lancia i test e scrive `Saved\test-report.txt`,
  `Tools\rete.ps1` prova la serata in rete su un PC solo, `Tools\voce.ps1` misura la voce spaziale,
  `Tools\scena.ps1` misura il video a tempo con l'audio su
  un pack vero, `Tools\pacchetto.ps1` fa lo zip per gli amici,
  `Tools\editor_mcp.ps1` apre l'editor con Unreal MCP (sezione «Sul PC» del `README.md`).
- Il codice portato da VoxShow 2D si verifica con i valori di riferimento dei test JS di quel repository, non a orecchio.
- Niente giri di prove infiniti: si prova a fine compito e alle tappe.
- Interfaccia e messaggi del gioco in italiano. A ogni build consegnata agli amici, alza la versione.
