# 003 Build e test automatici sul PC

Di: Claude, con l'utente · Stato: da fare · Tappa: M0
Brief: «Rischi» punto 3

## Cosa
Due comandi in `Tools/`: uno compila il gioco, uno lancia i test automatici senza finestra e scrive un rapporto
leggibile. Se la cartella del progetto è collegata con Remote Control, Claude li lancia da solo.

## Criteri (verificabili)
- [ ] `Tools/build.ps1` compila il gioco e dice in una riga se è andata bene.
- [ ] `Tools/test.ps1` lancia i test di `Source/VoxShowTests/` e scrive `Saved/test-report.txt`.
- [ ] Un primo test vero passa (per esempio il parser dei pack con un file di esempio).
- [ ] Il `README.md` dice come usarli.

## Contratti usati
- `Source/VoxShowTests/`.

## Domande
- Per l'utente: colleghi la cartella del progetto a Claude con Remote Control (app desktop di Claude: Impostazioni,
  Claude Code, Remote Control)?

## Consegna
