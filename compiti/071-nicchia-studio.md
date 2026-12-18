# 071 Nicchia numerata dello studio

Di Astra · M1 · 18 dicembre 2026 · ramo locale `astra/071-nicchia-studio` da `bb2b7a8`

## Cosa

Ricostruire la nicchia numerata sulla parete sinistra della sala, dalla cornice alla minuteria, mantenendo la lettura del numero e della scritta SALA PROVE dal microfono. [Brief, riferimenti fotografici, criteri di qualità e collegamento successivo](../docs/arte/nicchia-studio.md).

## Posa

Stesso riferimento Blender di parquet 068 e pareti 069. Superficie del tessuto a X −438 cm. Centro a Y 0, Z 166 cm. Ingombro 112 × 150 cm, profondità massima 9,152 cm. Quota del numero 172 cm, scritta 134 cm, barra luminosa 119 cm.

## Avanzamento

Posare senza trasformazioni aggiuntive gli oggetti della scena `Saved/071/nicchia.blend`. Caricare la radice `SM_NicchiaStudio` e gli otto figli `SM_NumeroStudio01` … `SM_NumeroStudio08`. La radice è già a (−4,38, 0, 1,66) in metri Blender, guarda +X, rotazione nulla, scala unitaria. Conservare queste trasformazioni. Per una foto statica basta caricare solo `SM_NicchiaStudio` e `SM_NumeroStudio01`. Con le otto coppie caricate la proprietà intera `root["Sala"]` da 1 a 8 commuta insieme visibilità in viewport e render. Dopo la variazione chiamare `root.update_tag()` e `bpy.context.scene.frame_set(1)`. Non forzare la visibilità di tutti i figli durante lo scatto.

**Pronta per la posa nel set del 070.** File salvato e riaperto in Blender, nove mappe incorporate, otto stati di visibilità verificati. Le luci di scena si possono omettere. La barra e i diffusori hanno materiale emissivo proprio. La proprietà intera `Luce` riprende i tre colori di `SetLighting`, con 0 Lavanda, 1 Laguna e 2 Tramonto. La prima posa nel 070 è avvenuta con diffusore neutro. In caso di nuovo scatto comune si può impostare `root["Luce"]` sullo stesso indice di scena del soffitto.

## Consegna locale in Saved/071

- `nicchia.blend` contiene la radice con i suoi otto figli, le nove mappe dei materiali e le sole luci di anteprima.
- `studio.blend` contiene il set fotografico con le pareti 069. Le pareti sono indipendenti. Le diciotto immagini dei materiali sono incorporate.
- `galleria.blend` si apre nell’editor immagini con gli otto render Cycles incorporati. Sono disponibili una vista della sala 01, la tavola 01–08, il profilo dei numeri, le lettere, il taglio a mitra, il terminale del diffusore, il retro e il pannello di servizio.
- `Modello/SM_NicchiaStudio.fbx` e `Modello/SM_NumeroStudio01.fbx` … `SM_NumeroStudio08.fbx` hanno in comune origine e assi. Nella stanza si usa il corpo con una coppia alla volta. Le nove mappe in `Modello` sono delle serie `NoceLeggio`, `FeltroNicchia` e `Officina`. La scritta usa la satinatura di `Officina`.

## Riproduzione

Dalla radice del ramo, con Blender nel percorso dei comandi e in background.

```powershell
blender -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/esporta_nicchia.py
blender -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/nicchia_blender.py -- hip
blender -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/album_nicchia.py -- hip tutte
```

Per riprodurre le foto serve il file `Saved/069/pareti.blend` della copia `muri069`. L’ultimo comando accetta anche `pareti <percorso>` o `solo` per fotografare la nicchia su sfondo neutro. Le scene già salvate sono autonome.

## Verifiche

Rilettura in Blender dei nove FBX, degli assi, delle UV, degli ingombri, degli slot e del solo UCX sul corpo. Il corpo ha 35 604 vertici, 70 544 triangoli, 248 solidi chiusi e otto materiali. Ogni coppia ha 23 solidi e cinque materiali. La più leggera è 07 con 9 134 triangoli e la più dettagliata è 08 con 18 832. Nessun solido invertito, nessuna autointersezione tra triangoli disgiunti dello stesso solido e nessuna UV collassata.

Verificati i tre colori e gli otto stati di visibilità dopo la riapertura di `nicchia.blend` e le prove dell’importatore con dati simulati in `python -B Tools/prova_modelli.py`. Nessun avvio di Unreal, nessun test in gioco e nessuna modifica a mappa o asset Unreal. Restano alla fase di integrazione l’importazione e la selezione del numero di ogni stanza.

## Domande

Nessuna.
