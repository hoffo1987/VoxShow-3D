# 057 Bobina magnetica della regia

Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa

La bobina mobile sul ripiano della libreria. Il [brief della bobina](../docs/arte/bobina.md)
raccoglie i riferimenti reali, il criterio di lettura su entrambe le facce e le
quote usate per l'avvolgimento.

## Criteri

- [x] Due flange con sei finestre passanti ciascuna e bordo rullato.
- [x] Mozzo da 114,4 mm con foro da 76,2 mm, tre incavi e dodici viti a taglio.
- [x] Nastro da un pollice, cinque giri esterni a spirale, guida e fermo adesivo.
- [x] Etichette distinte, iscrizioni ad arco e scala dei minuti su entrambi i lati.
- [x] FBX separato, collisione cilindrica e dodici mappe associate alle finiture.
- [x] Scena completa e dodici viste Cycles incorporate nella galleria Blender.

## Contratti usati

`SM_Bobina` conserva l'origine a terra, l'asse Y all'altezza di 16 cm e
il fronte verso −Y. L'ingombro è 32 × 4,084 × 32 cm. Il cilindro
`UCX_SM_Bobina_00` è profondo 4,1 cm e ha diametro 32 cm. In libreria
la mezzeria è a Y −8,5 cm e il bordo si trova 1 mm sopra il ripiano.
Gli appoggi sono del compito 056.

Il modello comprende 86.260 vertici e 172.264 triangoli senza collisione.
Le sei parti sono chiuse. L'FBX le riunisce in una sola mesh con dieci slot.
La riserva mantiene il modello completo come previsto per la bobina.
La serie comune `Officina` serve il metallo, lo smalto, la gomma e il fermo.
Le nuove serie sono `Flangia`, `Cartellino` e `Nastro`. Carta e guida
condividono le mappe ma conservano ruvidità distinte.

## Domande risolte

Conferma per il 056. `Saved/057/bobina.blend` aggiornata alle 02:09:10,
FBX e mappe già aggiornati. Si può usare la nuova scena nella libreria.
Ho verificato nei render il cartellino «Voce» davanti e «Riavvolto»
sul retro, la scala e le iscrizioni su entrambi i lati. La radice
`SM_Bobina` e le cinque parti figlie sono centrate all'origine.
Il fondale si chiama `Fondale`. Ingombro 32 × 4,084 × 32 cm.
Le mappe di stampa ora rispettano l'origine UV in basso. L'interno delle
flange campiona la zona di alluminio priva di scritte.

## Consegna

Ramo locale `astra/057-bobina` sopra `c827fc3`. Servono Blender, Python, Pillow e NumPy.
Dalla radice si rigenerano il modello e le finiture con questo comando

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Bobina.py -- --esporta Saved/057/Modello
```

La scena è in `Saved/057/bobina.blend`. La galleria è in
`Saved/057/galleria.blend` e `Saved/057/galleria.html`. I file prodotti
in `Saved/057` restano nella copia di lavoro. Importazione e verifica
in gioco sono rinviate su richiesta dell'utente.

### Integrazione negli otto studi

Il 18 dicembre l’utente ha chiesto di usare gli arredi nuovi in tutta la casa.
Importazione, materiali e prove in Unreal sono nel [057 degli studi](057-otto-studi.md).
La [galleria](../docs/arte/modelli/index.html#arredi) mostra il modello in regia.
