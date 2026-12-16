# Stato

Tappa in corso: **M0 Fondamenta** (16–18 dicembre). Prossima: **M1 Prima serata**, entro il 31 dicembre.

| Compito | Di | Stato |
|---|---|---|
| 001 Progetto UE5 e repository | Claude | chiuso: rivisto da Astra, in `main` dal 15 dicembre ([#1](https://github.com/hoffo1987/VoxShow-3D/pull/1)) |
| 002 Steam in sviluppo e lobby su invito | Claude | chiuso: provato con un amico su due PC, in `main` dal 15 dicembre ([#6](https://github.com/hoffo1987/VoxShow-3D/pull/6)) |
| 003 Build e test automatici sul PC | Claude, utente | chiuso: rivisto da Astra, in `main` dal 15 dicembre ([#2](https://github.com/hoffo1987/VoxShow-3D/pull/2)) |
| 004 Prototipo della voce spaziale | Claude | rivisto da Astra e corretto, in `main` dal 15 dicembre ([#8](https://github.com/hoffo1987/VoxShow-3D/pull/8)); restano le prove con le persone |
| 005 Direzione artistica e token dell'interfaccia | Astra | in corso; il ramo `astra/005-arte-token` è in `main` dal 15 dicembre ([#4](https://github.com/hoffo1987/VoxShow-3D/pull/4)). Ricevuti i quattro concept iniziali, poi l’utente ha scelto la variante artigianale 03 per il 006 |
| 006 Modelli: stanze, oggetti, personaggi | Astra | in corso; il ramo `astra/006-modelli` è in `main` dal 15 dicembre, con il 007 ([#11](https://github.com/hoffo1987/VoxShow-3D/pull/11)). 17 statici rifiniti e il doppiatore 03, ora anche in Unreal; poi rifinito con collo continuo, palpebre, mani articolate e 32 forme facciali (bocca in profondità, visemi). La simulazione del cardigan resta in Blender |
| 007 Modelli da Blender a Unreal | Astra (da Claude) | in revisione su `astra/007-materiali-bocca`. Materiali e tessuti rigenerabili, scala verificata, bocca sul PCM prima del mixer. Consegna iniziale di Claude in [#11](https://github.com/hoffo1987/VoxShow-3D/pull/11) |
| 008 Pack di The Choicer Voicer: lettura e video convertito | Claude | rivisto da Astra e corretto, in `main` dal 15 dicembre ([#9](https://github.com/hoffo1987/VoxShow-3D/pull/9)) |
| 009 Schermo della scena: video e suono a tempo | Claude | rivisto da Astra e corretto, in `main` dal 15 dicembre ([#10](https://github.com/hoffo1987/VoxShow-3D/pull/10)) |
| 011 Il personaggio dei giocatori in gioco | Astra | in revisione su `astra/011-personaggio-in-gioco` dopo il 007. In LAN sono presenti corpo, nome e animazioni. Da provare il sincronismo con due voci vere e il costo sul PC più debole |
| 013 Sala prove locale | Astra | in revisione nella [#15](https://github.com/hoffo1987/VoxShow-3D/pull/15), dopo il 011. `Prova-Sala.cmd` apre la Stanza 1 in prima persona. V mostra il personaggio. Voce simulata, tre ambienti luminosi e schermo interattivo |
| 014 Studio di doppiaggio | Astra | in revisione nella [#17](https://github.com/hoffo1987/VoxShow-3D/pull/17), dopo il 013. Stanza 1 di 79,2 m² con regia vetrata. Una finestra per ciascuno degli otto studi. In prima persona la prova locale offre tenda, sedute, comandi di regia e 19 oggetti da prendere e lanciare con Chaos. La presa deforma le fodere e la prova misura la compressione e il recupero del cuscino dopo una caduta di piatto. Le finiture si estendono a tutta la casa. Le strelitzie della prova reagiscono al tocco e al lancio degli oggetti. `Prova-Sala.cmd` con Lumen e Nanite, `Prova-Sala-Leggera.cmd` per il confronto |
| 018 Postazione di doppiaggio | Astra | in revisione nella [#22](https://github.com/hoffo1987/VoxShow-3D/pull/22). Capsula visibile, fili intrecciati e filtro traslucido. Verificati F, movimento della camera e tempi a 1080p nei due profili. |
| 019 Braccio del microfono | Astra | in revisione nella [#23](https://github.com/hoffo1987/VoxShow-3D/pull/23). Altezza ed estensione regolabili in prima persona. Verificati fine corsa, cavo, collisioni, voce e ripristino nei due profili. |
| 020 Leggio e voltapagina | Astra | in revisione nella [#24](https://github.com/hoffo1987/VoxShow-3D/pull/24). Quota e inclinazione sullo stelo, F sulla carta. Verificati distacco della stampa di 1 mm e ritorno alla prima scena. |
| 022 Cuffie | Astra | in revisione nella [#26](https://github.com/hoffo1987/VoxShow-3D/pull/26). C collega le cuffie al rack o all'asta. Verificati sgancio, flessione dell'archetto, lancio e appoggio di taglio nei due profili. |
| 023 Luci dello studio | Astra | in revisione nella [#27](https://github.com/hoffo1987/VoxShow-3D/pull/27). Stabilizzato il passaggio dalla regia alla lettura. Verificati due profili, tre atmosfere e due posizioni della tenda. |
| 024 Arredi della sala | Astra | in revisione nella [#28](https://github.com/hoffo1987/VoxShow-3D/pull/28). Otto modelli, dieci viste di dettaglio. Giro completo nei due profili con 19 oggetti mobili. |
| 030 Seduta e contatti | Astra | in revisione nella [#29](https://github.com/hoffo1987/VoxShow-3D/pull/29). Due sedute cedevoli con recupero, contatti fra foglie, cavo e presa. Diagnostica della tenda, anomalia del 014 ancora aperta. |
| 031 Visita della casa nella prova locale | Astra | in revisione su `astra/031-casa`. Sette studi aggiuntivi, foyer, ristoro, cabina e cinema. Verificati 11 varchi, platea e scala in entrambe le direzioni. Integrazione della partita in rete separata. |
| 033 Ingresso e due corridoi | Astra | in corso su `astra/033-corridoi` dal 031. Prova locale indipendente da L_Casa e dal cinema 032. |

Dal 15 dicembre (decisione 23) ad Astra vanno tutti i compiti più complessi su modelli, animazioni, personaggi e
grafica, anche dentro Unreal; Claude resta sul codice dei sistemi della serata.

## Aspetta l'utente

- Nella stessa sessione con un amico controllare la bocca del personaggio remoto a volume normale e a zero (011).
- La prova della voce con un amico (compito 004, «Da provare con le persone»): direzione in cuffia, ritardo tra due
  PC, eco con le casse, bussare e chiave.
- Steam Audio 4.8.1 di Valve (proposta 22): per ora la voce usa Resonance Audio, che c'è già nel motore.

- Il PC dell'utente si è bloccato del tutto due volte con un errore hardware (23 novembre e 15 dicembre). Consigliati
  il BIOS 1846 della scheda madre e la RAM senza XMP, poi riprovare il gioco a schermo intero.
- Il modello del PC più debole del gruppo.
- Il genere della musica per corridoio e ristoro.
- Le proposte 1–11, 13–18 e 22 in `DECISIONI.md`. Confermate la 20 e la 21, che sostituisce la 12.
- Il budget per gli asset pronti, o tutto gratuito (compito 006).
- Facoltativo, Visual Studio 2026: in Visual Studio Installer, «Modifica», «Singoli componenti», aggiungere
  «MSVC v14.50» per x64/x86 e la sua ATL. Toglie l'avviso «compilatore non preferito» di UE 5.9 (la 14.52 che c'è
  compila lo stesso). L'installer segna Visual Studio come incompleto: un «Ripristina» lo sistema.
- Dove stanno i file binari: la quota gratuita di Git LFS su GitHub è piccola per un progetto UE5. Va controllata
  prima di caricare gli asset.
