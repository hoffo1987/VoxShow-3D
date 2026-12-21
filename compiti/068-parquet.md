# 068 Il parquet della sala di registrazione
Di Astra · M1 · 18 dicembre 2026 · ramo locale `astra/068-parquet` da `bb2b7a8`

## Cosa
Ricostruire il pavimento degli studi. In Blender conservare orientamento, passo, appoggi degli arredi e passaggio
della porta. Il compito 069 si occupa delle pareti e dei battiscopa. Riferimenti, criteri di lettura e accordi di
posa nel [brief](../docs/arte/parquet-studio.md).

## Raccordo col 069

Il parquet è pronto per le foto delle pareti nella copia `parquet068`. In `Saved/068/parquet.blend`
la radice `SM_ParquetStudio` ha 200 figli, da caricare insieme a trasformazione identità. Il piano
finito è a 0,285 cm. Nell'altra direzione `sala.blend` richiama la mesh 069 in origine.

## Consegna locale in Saved/068

- `parquet.blend` contiene le 198 doghe selezionabili, il traverso sagomato e il giunto. Sei mappe incorporate.
- `sala.blend` riunisce parquet e pareti 069 nella zona del divano con porta 067, finestra, boiserie,
  spia, diffusore, stampe, piante e arredi. Le sorgenti fotografiche restano esterne al progetto.
- `galleria.blend` contiene i 21 render Cycles. Selezionare un'immagine dal menu dell'editor immagini.
- `studio.blend` unisce la galleria del pavimento a quella del 069. Per rigenerarlo aggiungere
  `-- <percorso-della-galleria-069>/galleria.blend` al comando dell'album.
- `Modello/SM_ParquetStudio.fbx` riunisce il pavimento e la soglia per il gioco.

## Riproduzione

Dalla radice del ramo, con Blender in PATH e in background.

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_ParquetStudio.py -- --esporta Saved/068/Modello
blender -b --factory-startup --python-exit-code 1 --python Modelli/parquet_blender.py -- hip all ambiente
blender -b --factory-startup --python-exit-code 1 --python Modelli/verifica_parquet.py -- --scene
blender -b --factory-startup --python-exit-code 1 --python Modelli/album_parquet.py
```

Per ricreare la fotografia arredata servono le scene indicate in `sources()` sotto la cartella
comune delle copie locali, configurabile con `fonti <directory>`. Per le dieci viste del solo legno
omettere `ambiente`, usare la verifica senza `--scene` e aggiungere `-- solo` all'album.
Il file arredato già salvato si apre autonomamente.

## Verifiche

Rilettura dell'FBX in Blender con 14 564 vertici, 28 320 triangoli, tre slot e un UCX. Solidi chiusi,
nessuna intersezione fra triangoli senza vertici condivisi, UV valide. La lunghezza nominale dei pezzi
va da 46 a 219 cm. Gioco sotto l'anta di 2,15 mm. Nessun avvio di Unreal né modifica ai binari della mappa.
L'importazione e la sostituzione delle geometrie provvisorie restano alla fase di integrazione.

## Domande
Nessuna.
