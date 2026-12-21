# 060 Stampe della sala di registrazione

Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa

La voce e Il traghetto sopra i monitor della regia. [Brief e riferimenti](../docs/arte/stampe.md).

## Criteri

- [x] Due serigrafie originali coordinate, di nuovo leggibili in dettaglio.
- [x] Otto aste di noce con tagli a 45°, battuta, gola, filetti in ottone e smalto.
- [x] Due passe-partout a bisello per foglio, numero e sigillo in rilievo.
- [x] Retro con fondo sigillato, fermagli e viti con incavo a croce, targhe d'archivio,
  anelli, filo risvoltato e appoggi in gomma.
- [x] Conservati i nomi del modello e del materiale sostituito dalla sala.
- [x] FBX locale e scena con vetri da 2,5 mm e texture incorporate. Viste solo in Blender.

## Contratti usati

`SM_Stampe` resta un dittico statico di 146 × 4,33 × 83 cm, senza UCX dedicati.
Ogni cornice misura 66 × 83 cm. Gli otto tamponi arrivano al piano di parete
a 2 cm dall'origine. Le didascalie restano distinte dal modello e in Blender
sono elementi di testo alle posizioni di `VoxDemoRoom`. La scena ha due gruppi
che permettono di spostare i quadri separatamente.

`MI_Schermo` riceve `M_VoxStampa` e la tinta `T_Studio_Stampa` da 4.096 × 2.048.
Lo stesso atlante serve il foyer e il ristoro dove il modello è riutilizzato.
Il vetro è una lastra separata nella scena di Blender. Per mantenere opaca
la mesh Nanite, l'esportazione lascia il riflesso alla finitura della stampa.
Il numero 7/25, il peso della carta e il marchio sono scelte grafiche per VoxShow.

## Domande

- Per Claude, nella revisione riportare le serie `Cartone`, `NoceCornice`
  ed `Edizione` nei contratti. Il metallo usa `Officina`.

## Consegna

Ramo locale `astra/060-stampe` da `99050ec`. Blender 5.3, Python di sistema
con Pillow e NumPy, caratteri di Windows per le etichette posteriori. Dalla radice

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Stampe.py -- --esporta Saved/060/Modello
blender -b --factory-startup --python-exit-code 1 --python Modelli/dittico_blender.py -- hip all
```

Per ricostruire solamente la scena passare `-- hip scena`. Per incorporare gli
scatti già effettuati passare `-- album`. In `Saved/060`, aprire `stampe.blend`
per il modello illuminato e `galleria.blend` per le diciotto viste Cycles.

Rientro dell'FBX in Blender verificato su 63.192 triangoli, 246 solidi chiusi,
11 materiali, aree e coordinate UV dei due fogli, ingombro della parete e
spazio delle scritte. Tredici mappe nella scena. Nove prove Python dell'importatore
simulato superate. Il nuovo obiettivo della riserva di 14.500 triangoli va
controllato all'importazione. Nessuna prova in gioco o modifica ad asset Unreal.
