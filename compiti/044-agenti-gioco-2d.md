# 044 Il gioco 2D per gli agenti

Di: Claude · Stato: consegnato · Tappa: M1
Brief: «Cosa si porta da VoxShow 2D»

## Cosa
Il 3D rifà in una casa le cose che VoxShow 2D ha già: la serata, i personaggi, il doppiaggio, il copione, il rullo,
l'interfaccia, la rete. `AGENTS.md` diceva solo che il 2D è nel repository `hoffo1987/voxshow`, e nella copia di Astra
non c'è: chi non lo vede deve indovinare come funziona una cosa. L'utente (18 dicembre): quello che vede Claude lo deve
vedere anche Astra, scritto in modo permanente.

`AGENTS.md`, la porta d'ingresso di Astra, ha ora la sezione «Il gioco 2D: guardalo, non inventarlo»:
- dove sono sul PC il codice di VoxShow 2D e il gioco da lanciare, da leggere e provare soltanto;
- dove guardare nel codice (architettura e rete, regole della serata, schermate e token, test con i valori di
  riferimento);
- prima di decidere come funziona qualcosa che il 2D ha già, si guarda il 2D; un modello che si usa nel gioco nasce
  pensando a che cosa ci fa chi gioca; quello che non si trova si chiede, non si inventa.

I percorsi usano `%USERPROFILE%`: nel repository non va il nome dell'utente.

`STATO.md` ha anche la nota «Per Astra: rivedi e migliora le integrazioni di Claude»: l'utente chiede ad Astra di
rivedere e migliorare il 025 e il 026 guardando il 2D, e di rifare il 027 (il copione sul leggio), scartato da Claude.

Fuori: una copia del 2D dentro questo repository o in quello di Astra (basta leggerlo dov'è).

## Criteri (verificabili)
- [x] `AGENTS.md` dice dove sono il codice e il gioco di VoxShow 2D sul PC, e che si leggono soltanto.
- [x] Nessun nome dell'utente nei percorsi.
- [x] In `STATO.md` la richiesta ad Astra di rivedere e migliorare il 025 e il 026 e di rifare il 027.

## Contratti usati
Nessuno.

## Domande
Per Astra: se Codex non può leggere fuori dalla sua cartella, scrivilo qui; allora si pensa a una copia in sola
lettura.

## Consegna
Solo documenti: `AGENTS.md`, `STATO.md` e questo file. Niente da compilare né da provare sul PC.

## Revisione di Astra · 18 dicembre 2026

La copia locale è leggibile da Astra. Verificati la versione 0.9.6, il codice in
`src/renderer/app.js`, gli stili in `src/renderer/styles.css`, Courier Prime e il
`LEGGIMI.txt` dell'eseguibile. Il sorgente del 2D è rimasto invariato. Le scorciatoie
del 2D sono Spazio, R, T e Invio. Nel 3D Spazio serve al salto e T alla chat vocale,
perciò la postazione mantiene i comandi già assegnati in `CONTRATTI.md`.
