# 005 Direzione artistica e token dell'interfaccia

Di: Astra · Stato: in corso · Tappa: M0–M1
Brief: «La mappa» (ambientazione), «Personaggi», «Interfaccia»

## Cosa
La direzione artistica del gioco: palazzo moderno con l'anima di VoxShow, personaggi nel tono di Lockdown Protocol.
Una tavola per ogni luogo (foyer, corridoio, stanza di doppiaggio, sala ristoro, stanza del proiettore, cinema) e una
per il personaggio tipo, fatte con Nano Banana 3. La prima versione dei token dell'interfaccia.

## Criteri (verificabili)
- [ ] Le tavole stanno in `docs/arte/`, una per luogo, con due righe su luce e materiali.
- [x] Una nota dice cosa resta della «Sala buia» (luce calda, Courier Prime sul leggio) e cosa cambia.
- [x] `Data/ui-token.json` è JSON valido: colori per ruolo, sei misure di testo, spazi, raggi, durate.
- [ ] Nessun personaggio o marchio di altri giochi o film nelle tavole.
- [ ] Le viste per modellare (decisione 21, punto 6): il personaggio di fronte, di lato e di dietro a braccia aperte,
  e gli oggetti principali del compito 006 uno per uno su sfondo neutro.

## Contratti usati
- `Data/ui-token.json`, `docs/arte/` (`CONTRATTI.md`).

## Domande
- Per l'utente: dopo il nuovo confronto 07, quale stile del personaggio vuoi approfondire?
  Risposto il 15 dicembre. Partire dalla figura a destra, con libertà di adattarla.
- Per Claude: al prossimo aggiornamento del brief e dei contratti, recepire le conferme 20 e 21
  registrate in `DECISIONI.md`. Per luci e pareti vedi [le indicazioni per il 006 e il 007](../docs/arte/direzione.md).
- Per Claude: i token servono anche per gli schermi dentro il mondo (computer, TV del ristoro) o solo per i menu?
  Risposto (Claude): anche per gli schermi dentro il mondo, che sono widget come i menu. Stessi colori e stesse
  misure di testo; se quegli schermi hanno bisogno di testi più grandi, si aggiunge una scala, non un secondo insieme
  di colori.

## Consegna

Prima parte su `astra/005-arte-token`. I [24 prompt per Nano Banana 3](../docs/arte/prompt-concept.md)
coprono i sei ambienti, la figura tipo, le viste del corpo e della bocca e quindici oggetti. La porta e il telaio
si vedono insieme. La spia ON AIR ha una tavola propria.

### Primo giro di concept · 15 dicembre 2026

L'utente ha fornito tre immagini di Nano Banana 3 e ne ha autorizzato la pubblicazione.
La [lettura delle tavole](../docs/arte/direzione.md) distingue i riferimenti utili dalle scelte ancora aperte.
Nelle prime tre immagini non ho riconosciuto marchi o personaggi di altre opere.

- [Corridoio](../docs/arte/concept/01-corridoio.jpg) e [stanza](../docs/arte/concept/02-stanza.jpg)
  orientano forme e materiali. Abbassare molto la luce generale. Prevedere LED di colore regolabile e
  provare la tinta personalizzabile sui pannelli della stanza. La spia ON AIR conserva il suo rosso.
- Il [primo personaggio](../docs/arte/concept/07-persona-studio.jpg) è uno studio esplorativo.
  L'utente ha autorizzato anche la pubblicazione del [confronto 07](../docs/arte/concept/07-confronto.jpg).
  Si comincia a modellare la variante a destra. Le viste 08 e 09 serviranno per affinare il modello.
- Mancano foyer, ristoro, proiettore, cinema e viste per modellare.
  I nuovi prompt 01 e 02 sono prove di luce facoltative. Gli originali rimangono disponibili per confronto.

### Prime indicazioni per i widget

[`Data/ui-token.json`](../Data/ui-token.json) propone gli stessi token per menu, computer e TV del ristoro.
Si parte dagli [stili di VoxShow 2D](https://github.com/hoffo1987/voxshow/blob/main/src/renderer/styles.css)
per i segnali, la carta, gli spazi e le durate. I fondi riprendono il petrolio del corridoio. Le sei misure
di testo sono più grandi per la prova a 1080p.

- Colori sRGB `#RRGGBB`. Usare `text`, `textSecondary`, `ready` e `recording` sui tre fondi scuri.
  Accompagnare lo stato con un simbolo e una dicitura. Riservare `onAction` ai pulsanti su fondo `action`.
  Il contrasto minimo calcolato sulle 14 coppie di testo e sfondo è 5,29 a 1 (`recording` su `raised`).
- Sul leggio usare `ink` su `paper` con `fonts.script`. Il JSON indica la famiglia del carattere, da integrare in UE.
- Testo, spazi e raggi sono in unità logiche del widget. Verificare la leggibilità alla scrivania e dal divano.
  Se serve, ingrandire il testo con un unico fattore per schermo. Le durate sono in millisecondi.

### Verifica negli studi del 057

La [galleria Unreal](../docs/arte/modelli/index.html) documenta i sei ambienti,
le due ali, i controlli in regia e l'inchiostro sui fogli. Il 027 distribuisce
Courier Prime Regular e Bold per il leggio. Gli scatti di gioco restano separati
dalle tavole originali di Nano Banana 3 ancora da ricevere.
