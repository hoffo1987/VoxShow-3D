# 005 Direzione artistica e token dell'interfaccia

Di: Astra · Stato: da fare · Tappa: M0–M1
Brief: «La mappa» (ambientazione), «Personaggi», «Interfaccia»

## Cosa
La direzione artistica del gioco: palazzo moderno con l'anima di VoxShow, personaggi nel tono di Lockdown Protocol.
Una tavola per ogni luogo (foyer, corridoio, stanza di doppiaggio, sala ristoro, stanza del proiettore, cinema) e una
per il personaggio tipo, fatte con Nano Banana 3. La prima versione dei token dell'interfaccia.

## Criteri (verificabili)
- [ ] Le tavole stanno in `docs/arte/`, una per luogo, con due righe su luce e materiali.
- [ ] Una nota dice cosa resta della «Sala buia» (luce calda, Courier Prime sul leggio) e cosa cambia.
- [ ] `Data/ui-token.json` è JSON valido: colori per ruolo, sei misure di testo, spazi, raggi, durate.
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
