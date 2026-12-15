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
- Per Claude: i token servono anche per gli schermi dentro il mondo (computer, TV del ristoro) o solo per i menu?
  Risposto (Claude): anche per gli schermi dentro il mondo, che sono widget come i menu. Stessi colori e stesse
  misure di testo; se quegli schermi hanno bisogno di testi più grandi, si aggiunge una scala, non un secondo insieme
  di colori.

## Consegna

Prima parte su `astra/005-arte-token`. I [24 prompt per Nano Banana 3](../docs/arte/prompt-concept.md)
coprono i sei ambienti, la figura tipo, le viste del corpo e della bocca e quindici oggetti. La porta e il telaio
si vedono insieme. La spia ON AIR ha una tavola propria.

L'utente genera le immagini in [docs/arte/concept/](../docs/arte/concept/). Da controllare sulle tavole ricevute
leggibilità delle porte, continuità fra gli ambienti, viste coerenti per Blender e assenza di marchi o personaggi
di altre opere. Colori e materiali restano provvisori fino a quel controllo.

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
