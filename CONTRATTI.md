# Contratti

Quello che codice e asset devono avere in comune: nomi, cartelle, classi base, formati dei dati.
Lo aggiorna Claude; Astra propone le modifiche in un compito. Bozza del 15 dicembre 2026: si fissa con il compito 001.

- **Prefissi di UE.** `A` per gli attori, `U` per gli oggetti, `F` per le strutture. Per gli asset: `BP_`, `WBP_`, `M_`,
  `MI_`, `T_`, `SM_`, `SK_`, `ABP_`, `DT_`.
- **Cartelle.**
  - `Source/VoxShow/`: il codice;
  - `Source/VoxShowTests/`: i test automatici;
  - `Content/VoxShow/{Mappa,Stanze,Personaggi,Interfaccia,Audio,Materiali}`: gli asset;
  - `Data/`: JSON e CSV;
  - `Tools/`: script Python dell'editor e script di build;
  - `docs/arte/`: concept e tavole di Astra;
  - `compiti/`: un file per compito (modello in `COLLABORAZIONE.md`).
- **Token dell'interfaccia.** In `Data/ui-token.json`: colori per ruolo, sei misure di testo, spazi, raggi, durate.
  Astra li propone, il codice li legge, nessun valore scritto a mano nei widget (la regola dei token di VoxShow).
- **La pianta.** `Data/pianta.json` descrive stanze, porte e collegamenti. `Tools/genera_mappa.py` costruisce la mappa
  grezza nell'editor. Si cambia la pianta, non la mappa a mano.
- **Le classi base.** La logica vive nelle classi C++; gli asset di Astra le estendono e aggiungono solo aspetto e suoni.
  Prime classi: `AVoxDoor`, `AVoxRoom`, `AVoxScreen`, `AVoxReel`, `AVoxProjector`.
