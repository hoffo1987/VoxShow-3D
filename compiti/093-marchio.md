# 093 · Marchio VoxShow sul setto

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/093-marchio` da `5461ffb`

## Domande

Nessuna aperta.

## Perimetro

[Voce 11](../docs/arte/inventario-ingresso.md). Conservare il disegno di `logo-classico.svg`, i colori assegnati dal foyer, il perno e la posa originale. Rivedere sul setto i distanziali, i quattro angoli e il mirino. Il sopraluce del portone usa `lettering(m,corners=False)` con una trasformazione propria. Conservarlo invariato. Controllare ogni appoggio su sorgente e FBX reimportato. Nessuna prova UE o in gioco.

## Consegna

[Brief, foto e misure](../docs/arte/093-marchio.md). In Blender tramite MCP eseguire `runpy.run_path` su `Modelli/Ingresso/marchio_blender.py`, quindi la funzione `run(range(1,13))`. Il modello usa `rilievi_setto.py`. Studio e verifica usano `studio_setto.py` e `controllo_setto.py` in scene separate.

In `Saved/093` sono presenti `Marchio.blend`, `SM_VoxShow.fbx`, rapporti JSON e 12 render Cycles. Su entrambe le mesh i 58 distanziali sono a filo del fondale. Verificata anche la compatibilità con il sopraluce. Integrazione e collaudo UE rimandati. [Inventario](../docs/arte/inventario-ingresso.md) a 11 su 21. Segue la tazza del ristoro.
