# Stato

Tappa in corso: **M1 Prima serata**, entro il 31 dicembre. **M0 Fondamenta** è chiusa: il progetto compila sul PC e
la serata su invito è stata provata con un amico su due PC.

| Compito | Di | Stato |
|---|---|---|
| 001 Progetto UE5 e repository | Claude | chiuso: rivisto da Astra, in `main` dal 15 dicembre ([#1](https://github.com/hoffo1987/VoxShow-3D/pull/1)) |
| 002 Steam in sviluppo e lobby su invito | Claude | chiuso: provato con un amico su due PC, in `main` dal 15 dicembre ([#6](https://github.com/hoffo1987/VoxShow-3D/pull/6)) |
| 003 Build e test automatici sul PC | Claude, utente | chiuso: rivisto da Astra, in `main` dal 15 dicembre ([#2](https://github.com/hoffo1987/VoxShow-3D/pull/2)) |
| 004 Prototipo della voce spaziale | Claude | rivisto da Astra e corretto, in `main` dal 15 dicembre ([#8](https://github.com/hoffo1987/VoxShow-3D/pull/8)); restano le prove con le persone |
| 005 Direzione artistica e token dell'interfaccia | Astra | in corso; il ramo `astra/005-arte-token` è in `main` dal 15 dicembre ([#4](https://github.com/hoffo1987/VoxShow-3D/pull/4)). Ricevuti i quattro concept iniziali, poi l’utente ha scelto la variante artigianale 03 per il 006 |
| 006 Modelli: stanze, oggetti, personaggi | Astra | in corso; il ramo `astra/006-modelli` è in `main` dal 15 dicembre, con il 007 ([#11](https://github.com/hoffo1987/VoxShow-3D/pull/11)). 17 statici rifiniti e il doppiatore 03, ora anche in Unreal; poi rifinito con collo continuo, palpebre, mani articolate e 32 forme facciali (bocca in profondità, visemi). La simulazione del cardigan resta in Blender |
| 007 Modelli da Blender a Unreal | Astra (da Claude) | passato ad Astra il 15 dicembre (decisione 23); il lavoro di Claude è in `main` ([#11](https://github.com/hoffo1987/VoxShow-3D/pull/11)), cosa resta è nella «Consegna» del compito |
| 008 Pack di The Choicer Voicer: lettura e video convertito | Claude | rivisto da Astra e corretto, in `main` dal 15 dicembre ([#9](https://github.com/hoffo1987/VoxShow-3D/pull/9)) |
| 009 Schermo della scena: video e suono a tempo | Claude | rivisto da Astra e corretto, in `main` dal 15 dicembre ([#10](https://github.com/hoffo1987/VoxShow-3D/pull/10)) |
| 010 La take: registrare una battuta a 48 kHz | Claude | rivisto da Astra e corretto, in `main` dal 16 dicembre ([#14](https://github.com/hoffo1987/VoxShow-3D/pull/14)); il microfono vero lo prova l'utente (`Tools\take.ps1 -Vero`) |
| 011 Il personaggio dei giocatori in gioco | Astra | da fare (decisione 23) |
| 012 Le take all'host: a pezzi, con conferma e ripresa | Claude | rivisto da Astra e corretto, in `main` dal 16 dicembre ([#16](https://github.com/hoffo1987/VoxShow-3D/pull/16)); su Steam tra due PC si prova con la prossima serata con un amico |
| 015 La serata sull'host: scena, cast e fasi | Claude | rivisto da Astra e corretto, in `main` dal 16 dicembre ([#18](https://github.com/hoffo1987/VoxShow-3D/pull/18)); l'interfaccia del computer e la stanza vengono dopo |
| 016 La scena a chi non ce l'ha: pack e video dall'host | Claude | rivisto da Astra e corretto, in `main` dal 16 dicembre ([#20](https://github.com/hoffo1987/VoxShow-3D/pull/20)); su Steam tra due PC si prova con la prossima serata con un amico |
| 021 Il rullo e il cinema: le take a tutti e la proiezione insieme | Claude | rivisto da Astra e corretto, in `main` dal 16 dicembre ([#25](https://github.com/hoffo1987/VoxShow-3D/pull/25)); il cinema nella mappa e il proiettore sono di Astra, su Steam tra due PC si prova con la prossima serata con un amico |
| 024 La casa della prima serata: i luoghi, il cinema e gli oggetti dei sistemi | Astra | da fare; si parte quando le PR di Astra dalla #12 alla #27 sono in `main` |
| 025 Il doppiaggio nella stanza: registra, riascolta, rifai, invia | Claude | da fare, il prossimo di Claude |
| 026 Il computer della stanza: scena, cast, via e timer | Claude | da fare |
| 027 Il copione sul leggio | Claude | da fare |
| 028 Il rullo e il proiettore | Claude | da fare |
| 029 Le visite e la lampada ON AIR | Claude | da fare |
| 032 Il livello della voce per la bocca degli altri giocatori | Claude | consegnato, da rivedere su `claude/032-livello-voce`; poi Astra lo collega alla bocca nel 011 |

Dal 15 dicembre (decisione 23) ad Astra vanno tutti i compiti più complessi su modelli, animazioni, personaggi e
grafica, anche dentro Unreal; Claude resta sul codice dei sistemi della serata.

I numeri fino al 032 sono assegnati: il prossimo compito nuovo è il 033. Nelle PR dalla #28 alla #30 Astra usa il 024
(gli arredi; in `main` il 024 è la casa della prima serata), il 030 e il 031: da rimettere in ordine quando entrano. Le
dieci PR di Astra dalla #12 alla #27 (007, 011, 013, 014, 017–020, 022, 023, una sopra l'altra) sono state rivedute da
Claude il 16 dicembre; con il `main` del 16 dicembre l'unico conflitto è `STATO.md`.

## Aspetta l'utente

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
