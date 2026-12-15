# Stato

Tappa in corso: **M0 Fondamenta** (16–18 dicembre). Prossima: **M1 Prima serata**, entro il 31 dicembre.

| Compito | Di | Stato |
|---|---|---|
| 001 Progetto UE5 e repository | Claude | chiuso: rivisto da Astra, in `main` dal 15 dicembre ([#1](https://github.com/hoffo1987/VoxShow-3D/pull/1)) |
| 002 Steam in sviluppo e lobby su invito | Claude | chiuso: provato con un amico su due PC, in `main` dal 15 dicembre ([#6](https://github.com/hoffo1987/VoxShow-3D/pull/6)) |
| 003 Build e test automatici sul PC | Claude, utente | chiuso: rivisto da Astra, in `main` dal 15 dicembre ([#2](https://github.com/hoffo1987/VoxShow-3D/pull/2)) |
| 004 Prototipo della voce spaziale | Claude | consegnato, da rivedere (Astra) ([#8](https://github.com/hoffo1987/VoxShow-3D/pull/8)); restano le prove con le persone |
| 005 Direzione artistica e token dell'interfaccia | Astra | da fare |
| 006 Modelli: stanze, oggetti, personaggi | Astra | da fare (cambiato con la proposta 21) |
| 007 Modelli da Blender a Unreal | Claude | da fare: parte con il primo modello di Astra |
| 008 Pack di The Choicer Voicer: lettura e video convertito | Claude | consegnato, aspetta la revisione di Astra |
| 009 Schermo della scena: video e suono a tempo | Claude | consegnato, aspetta la revisione di Astra |

## Aspetta l'utente

- La prova della voce con un amico (compito 004, «Da provare con le persone»): direzione in cuffia, ritardo tra due
  PC, eco con le casse, bussare e chiave.
- Steam Audio 4.8.1 di Valve (proposta 22): per ora la voce usa Resonance Audio, che c'è già nel motore.

- Il PC dell'utente si è bloccato del tutto due volte con un errore hardware (23 novembre e 15 dicembre). Consigliati
  il BIOS 1846 della scheda madre e la RAM senza XMP, poi riprovare il gioco a schermo intero.
- Il modello del PC più debole del gruppo.
- Il genere della musica per corridoio e ristoro.
- Le proposte 1–18 del brief, la 20 su Unreal MCP e la 21 su Astra e i modelli, in `DECISIONI.md`.
- Con quale app usi Astra sul PC: deve potersi collegare a Blender MCP e a Unreal MCP. Poi Claude prepara la sua
  copia del repository, `VoxShow-3D-astra`.
- Il budget per gli asset pronti, o tutto gratuito (compito 006).
- Facoltativo, Visual Studio 2026: in Visual Studio Installer, «Modifica», «Singoli componenti», aggiungere
  «MSVC v14.50» per x64/x86 e la sua ATL. Toglie l'avviso «compilatore non preferito» di UE 5.9 (la 14.52 che c'è
  compila lo stesso). L'installer segna Visual Studio come incompleto: un «Ripristina» lo sistema.
- Dove stanno i file binari: la quota gratuita di Git LFS su GitHub è piccola per un progetto UE5. Va controllata
  prima di caricare gli asset.
