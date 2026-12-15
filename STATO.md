# Stato

Tappa in corso: **M0 Fondamenta** (16–18 dicembre). Prossima: **M1 Prima serata**, entro il 31 dicembre.

| Compito | Di | Stato |
|---|---|---|
| 001 Progetto UE5 e repository | Claude | consegnato: ramo `claude/001-progetto-ue5`, da rivedere |
| 002 Steam in sviluppo e lobby su invito | Claude | consegnato: ramo `claude/002-steam-lobby` (dopo il 003), da rivedere; manca la prova con due PC |
| 003 Build e test automatici sul PC | Claude, utente | consegnato: ramo `claude/003-build-test` (dopo il 001), da rivedere |
| 004 Prototipo della voce spaziale | Claude | da fare |
| 005 Direzione artistica e token dell'interfaccia | Astra | da fare |
| 006 Asset pronti: personaggi, stanze, animazioni | Astra | da fare |

## Aspetta l'utente

- La prova di Steam con due PC (compito 002): un amico con il suo account Steam, lo zip di `Tools\pacchetto.ps1` e
  un invito. Prima, con Steam aperto su questo PC, `Tools\rete.ps1 -ConSteam`.
- Il modello del PC più debole del gruppo.
- Il genere della musica per corridoio e ristoro.
- Le proposte 1–18 del brief e la 20 su Unreal MCP, in `DECISIONI.md`.
- Facoltativo, Visual Studio 2026: in Visual Studio Installer, «Modifica», «Singoli componenti», aggiungere
  «MSVC v14.50» per x64/x86 e la sua ATL. Toglie l'avviso «compilatore non preferito» di UE 5.9 (la 14.52 che c'è
  compila lo stesso). L'installer segna Visual Studio come incompleto: un «Ripristina» lo sistema.
- Dove stanno i file binari: la quota gratuita di Git LFS su GitHub è piccola per un progetto UE5. Va controllata
  prima di caricare gli asset.
