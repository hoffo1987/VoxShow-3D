# 086 · Tavolino a calice

**Prima l’inventario numerato con i totali. Una voce per sessione, fotografie e brief prima della modellazione, Blender sempre tramite MCP, qualità da primo piano per ogni parte. Unreal e partita soltanto alla fine del foyer su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/086-tavolo-lettura` da `b859c3d`

## Domande

Risolto il controllo delle dieci foto nel browser integrato di Astra. Riscontri in
`Saved/086/riscontro.md`, riportati nel [brief](../docs/arte/086-tavolo-lettura.md).

## Ingombro per l’accostamento al divano

Nel foyer il tavolino ha centro (−642, −171, 0), imbardata −12°, raggio massimo 30,06 cm,
piano a 47,50 cm, labbro a 47,98 cm, piede di raggio 19,48 cm.
In Blender locale rispetto al divano, traslazione (+35, −94, 0) cm e rotazione +12° su Z.

Il controllo congiunto col divano usa i due FBX riletti. In Blender la scena singola
del tavolino è `086 · Tavolino`. I tre convessi sono invariati.
La superficie del tavolino, accessori compresi, ha quota massima 54,245 cm.

## Consegna

- [Modello](../Modelli/Ingresso/SM_TavoloLettura.py) e [controlli](../Modelli/tavolo_lettura_blender.py)
  con il [resoconto delle verifiche](../docs/arte/086-tavolo-lettura.md).
- In `Saved/086` sono pronti `Tavolino.blend`, `SM_TavoloLettura.fbx`, `misure.json`,
  `perimetri.json`, le 16 fotografie Cycles numerate e sette viste del ritorno FBX.
- [Controllo dei due FBX](../Modelli/lettura_blender.py). In `Saved/085`, misure
  in `salotto-calice.json`, scena comune `Lettura.blend`, immagini 13 e 14.
  Nessuna interferenza. Distanza in pianta fra i mobili 26,47 cm, fra i sette
  convessi dei due gruppi 27,33 cm. Il feltro resta a 4 cm dalla fascia del seminato.
- 153.372 triangoli, 271 volumi chiusi e 282 contatti. Controllate anche le 19 coppie
  di ingombri indipendenti. Scarto massimo 0 mm sul ritorno FBX, inclusi i tre UCX.
  Intervallo minimo fra accessori distinti di almeno 10,88 mm fra cucchiaino e piattino.
  L’oggetto più vicino al filetto è il cucchiaino, a 17,07 mm.
- Il carattere del programma e la sua illustrazione sono parte della mesh. Le finiture per
  i primi piani sono specifiche di Cycles. Nessuna integrazione in UE e nessuna prova in gioco.
