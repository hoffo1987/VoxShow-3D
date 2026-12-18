# 070 Soffitto e luce perimetrale dello studio
Di Astra · M1 · 18 dicembre 2026 · astra/070-soffitto-studio

## Domande
Nessuna. Richiesti modelli, dettagli e render in Blender. La nicchia numerata è nel 071.

## Cosa
Ricostruire il plafone, la luce diretta e indiretta lungo i quattro lati e gli attacchi per isole
e fari. [Brief, riferimenti e criteri](../docs/arte/soffitto-studio.md).

## Consegna locale in Saved/070

- `soffitto.blend` contiene le parti selezionabili e nove mappe incorporate.
- `lavanda.blend` contiene la scena fotografica arredata con 227 immagini incorporate.
  Sulla radice `SM_SoffittoStudio` usare `Luce` (0 Lavanda, 1 Laguna, 2 Tramonto)
  e `Intensità`. La barra della nicchia segue il colore del soffitto. Sulla radice `SM_NicchiaStudio` usare `Sala` da 1 a 8.
- `galleria.blend` contiene 23 render Cycles. Il menu dell'editor immagini cambia foto.
- `studio.blend` aggiunge le otto tavole del 071. Per ricrearlo passare all'album
  `-- <percorso-della-galleria-071>/galleria.blend`.
- `Modello/SM_SoffittoStudio.fbx` e nove mappe di tinta, normale e ruvidità per il gioco.

## Riproduzione

Dalla radice del ramo, con Blender nel percorso dei comandi.

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_SoffittoStudio.py -- --esporta Saved/070/Modello
blender -b --factory-startup --python-exit-code 1 --python Modelli/soffitto_blender.py -- hip all
blender -b --factory-startup --python-exit-code 1 --python Modelli/soffitto_blender.py -- hip ambiente all
blender -b --factory-startup --python-exit-code 1 --python Modelli/verifica_soffitto.py -- scene
blender -b --factory-startup --python-exit-code 1 --python Modelli/album_soffitto.py
```

Per ricostruire il set servono le scene indicate in `sources()` sotto la cartella
delle copie locali, configurabile con `fonti <directory>`. Per le dodici viste
del solo soffitto omettere il comando con `ambiente`, usare la verifica senza
`-- scene` e aggiungere `-- solo` all'album.

## Verifiche
Riletti l'FBX e i due set Blender. 30 776 vertici, 55 180 triangoli, undici materiali,
un UCX. Solidi chiusi, nessuna UV collassata né intersezione fra triangoli senza vertici
in comune. Appoggi dei dodici gruppi sospesi, passacavi e dieci innesti verificati
alle quote di posa. Controllati i tre colori, l'intensità e gli otto stati della nicchia.
Superate le nove prove locali dell'importatore con dati simulati.
Integrazione nella mappa rinviata. Nessun avvio di Unreal o prova in gioco.
