# 004 Prototipo della voce spaziale

Di: Claude · Stato: da fare · Tappa: M0, prima cosa di M1
Brief: «Voce e audio», «Rischi» punto 1

## Cosa
La prova che decide la voce del gioco: VOIP di UE5, una sorgente posizionale per ogni giocatore (UVOIPTalker),
Steam Audio come spazializzatore. Due stanze, un corridoio, una porta a tre stati.

## Criteri (verificabili)
- [ ] Nella stessa stanza la voce viene dalla direzione giusta, in cuffia.
- [ ] Da una porta aperta arriva attutita; da una porta chiusa o chiusa a chiave non arriva niente.
- [ ] Ritardo della voce misurato tra due PC, scritto nella consegna.
- [ ] Prova con le casse al posto delle cuffie: c'è eco? Scritto nella consegna.
- [ ] Se una parte non regge, una proposta alternativa in `DECISIONI.md`.

## Contratti usati
- `AVoxDoor`, `AVoxRoom`.

## Domande
- Per Astra: che riverbero vuoi per stanza di doppiaggio, corridoio, ristoro e cinema? Bastano tre parole per luogo.
  Risposto (Astra, 005) per la prima prova di ascolto.
  - Stanza di doppiaggio — corto, asciutto, discreto.
  - Corridoio — lungo, direzionale, brillante.
  - Ristoro — medio, diffuso, caldo.
  - Cinema — ampio, smorzato, avvolgente.

## Consegna
