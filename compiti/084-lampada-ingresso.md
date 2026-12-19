# 084 · Lampada del banco d’accoglienza

**Prima l’inventario numerato con i totali. Un modello per sottosessione, foto reali e brief prima
di modellare, Blender sempre tramite MCP, qualità da primo piano per ogni parte. Prove in Unreal
e in gioco soltanto a foyer completato e su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/084-lampada-ingresso` da `e2954f3`

## Domande

Risolto il controllo delle fonti. Astra ha osservato le sette fotografie nel browser integrato
della sessione principale. Riscontri raccolti nel brief prima della modellazione.

Le foto comuni usano la lampada a sei slot dalla scena `084 · Lampada`. Gomma e tessuto
hanno finiture distinte. La versione precedente resta in `084 · Studio delle guarnizioni`.

## Consegna

[Brief e verifiche](../docs/arte/084-lampada-ingresso.md). Sorgente
[SM_LampadaIngresso.py](../Modelli/Ingresso/SM_LampadaIngresso.py). Fotografie, controlli
geometrici e rilettura tramite [lampada_ingresso_blender.py](../Modelli/lampada_ingresso_blender.py).

La voce 02 conserva la posa, l’altezza di 48 cm e il vetro largo 39 cm. Nuovi stelo,
opalina a coste, coppa, pomolo, piede smaltato, variatore, serracavo e guaina. La manopola
resta statica. La sorgente del gioco non cambia.

Su Blender tramite MCP, riscontro di 121 volumi e 133 contatti sia alla fonte sia sul
ritorno FBX. 171.620 triangoli, sei materiali, nessuna differenza di posizione.
Riscontrate anche le esportazioni 083 e 084 montate insieme. I 650 punti di appoggio
cadono sul piano a 104 cm, nessuna interferenza con gli accessori. La guaina ora poggia
per 202 vertici. Scarto minimo campionato dalla parte anteriore destra del piede agli
oggetti del banco 12,44 cm.

In `Saved/084` sono disponibili `Lampada.blend`, `SM_LampadaIngresso.fbx`, `misure.json`
e `appoggi.json`. Le immagini Cycles sono `01-lampada.png`, `02-retro.png`,
`03-variatore.png`, `04-cavo.png`, `05-opalina.png`, `06-fondo.png`, `07-pomolo.png`,
`08-uscita.png` e `09-passacavo.png`. Ripetuti i controlli sull’FBX a sei materiali
e le riprese in cui compaiono le guarnizioni corrette.

Corretto il variatore segnalato dall’utente. La ghiera rientra fra i filetti con almeno
2,92 mm liberi. Controllate anche sette viste Cycles dell’FBX riletto, con prefisso
`fbx-` per fronte, retro, variatore, fondo, passacavo, profilo e sede. Scena comune
`Saved/083/Accoglienza.blend` e galleria autonoma di 26 viste in
`Saved/083/Accoglienza.html`. L’integrazione in Unreal resta separata.
Nessuna prova UE o in gioco.
