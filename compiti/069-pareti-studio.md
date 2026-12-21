# 069 Pareti della sala di registrazione

Di Astra · M1 · 18 dicembre 2026 · ramo locale `astra/069-pareti-studio` da `bb2b7a8`

## Cosa

Rivestire le quattro pareti degli studi in tessuto teso. Ricostruire i battiscopa, i giunti, i profili dei vani e le protezioni dei montanti. Conservare la scelta del colore da parte del giocatore. [Brief, riferimenti fotografici, criteri di accettazione e collegamento successivo](../docs/arte/rivestimenti-studio.md).

## Accordo di posa

Le misure sono quelle di `BuildStudio` in centimetri, con Y invertita in Blender. Centro in pianta (0, 60), parete finestra e porta verso Y negativa. Sommità del parquet a Z = 0,285. Bordo interno degli zoccoli fino a X ±430 sui lati, Y −381,5 verso il corridoio e Y 504 sul fondo. Il giunto sotto la porta è del 068. Il soffitto, la cornice luminosa e la nicchia numerata restano separati.

## Avanzamento

Disponibile per la posa con il parquet. Richiamare la sola mesh `SM_ParetiStudio` da `Saved/069/pareti.blend`, senza figli né genitore. Origine a zero, rotazione nulla, scala unitaria. Vale per entrambe le scene del parquet 068 e della stanza.

```python
with bpy.data.libraries.load(str(path), link=False) as (src, dst):
    dst.objects = ["SM_ParetiStudio"]
bpy.context.scene.collection.objects.link(dst.objects[0])
```

## Consegna locale in Saved/069

- `pareti.blend` contiene le pareti e nove mappe incorporate. In Proprietà oggetto → Proprietà personalizzate → **Tinta** si cambia il tessuto da 0 a 4. Il nodo `Tint` dello slot `MI_TramaPareti` è pilotato dalla proprietà.
- `studio.blend` contiene il set fotografico con le pareti, il parquet 068, la porta 067, la finestra e una boiserie 064, le stampe 060 e un fondale del corridoio. Le 88 immagini utilizzate dai materiali sono incorporate nel file. Il supporto in muratura del corridoio serve alle sole viste fotografiche.
- `galleria.blend` contiene i 20 render Cycles. Il menu dell’editor immagini permette di scorrere tra vista d’insieme, pareti isolate, raccordi, ingresso, finestra, angolo, giunzione, vite, piede, taglio a mitra, spalla, davanzale, profilo, ordito, regia e cinque colori.
- `Modello/SM_ParetiStudio.fbx` e nove PNG per le finiture. Il modello comprende le sole pareti con le loro finiture. Le tre serie sono `TramaPareti`, `NocePareti` e `Officina`.

## Riproduzione

Dalla radice del ramo, con Blender nel percorso dei comandi e in background.

```powershell
blender -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/Stanze/SM_ParetiStudio.py -- --esporta Saved/069/Modello
blender -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/posa_pareti_studio.py
blender -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/pareti_studio_blender.py -- hip tutte parquet "../../parquet068/VoxShow-3D-astra/Saved/068/parquet.blend" SM_ParquetStudio
blender -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/pareti_studio_blender.py -- verifica
```

Per ricreare il set completo servono le copie indicate in `set_scene`. Si può cambiare la radice comune con `fonti <directory>` e passare il percorso del pavimento dopo `parquet`. Per una scena con il solo rivestimento usare `-- hip solo guscio` al posto delle opzioni del terzo comando e saltare la verifica del set arredato. Le scene salvate sono autonome.

## Verifiche

Confermati i cinque colori dopo la riapertura di `pareti.blend` e controllati i dati dell’FBX ricaricato in Blender. Il sormonto della guarnizione sul parquet misura 5,077 cm sui lati, 3,916 all’ingresso e 1,981 sul fondo. La mesh ha 42 574 vertici, 82 516 triangoli e sette materiali. I 722 solidi sono chiusi e hanno volume positivo. Nessuna autointersezione fra triangoli disgiunti dello stesso solido, nessuna UV collassata. I nove volumi UCX lasciano liberi il passaggio da 110 × 220 e la finestra da 262 × 122. Nessuna intersezione rilevata fra le pareti e le due mesh della porta con telaio e le 23 della finestra, davanzale e tenda in posa.

Le prove di importazione con dati simulati in `python -B Tools/prova_modelli.py` hanno coperto anche le nuove serie e il conteggio dei volumi. Nessun avvio di Unreal, nessun test in gioco e nessuna modifica a mappa o asset Unreal. Restano alla fase di integrazione l’importazione e il collegamento al comando di colore della stanza.

## Domande

Nessuna.
