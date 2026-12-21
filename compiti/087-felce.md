# 087 · Felce a spada

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/087-felce` da `2153f83`

## Domande

Nessuna aperta. La foto di insieme e le macro, viste nel browser integrato, sono raccolte nel [brief](../docs/arte/087-felce.md).

## Perimetro

[Voce 05](../docs/arte/inventario-ingresso.md). [Felce completa](../Modelli/Ingresso/SM_Felce.py), con piedistallo di noce, vaso, fondo, terra, fronde mature e germogli. Una sola istanza statica. Conservare il perno al pavimento, i due convessi, l’imbardata e la distanza dagli ingombri della parete. Riferimento alla posa in [VoxFoyer.cpp](../Source/VoxShow/Private/Character/VoxFoyer.cpp#L159).

## Riproduzione

Nella sessione Blender tramite MCP, eseguire con `runpy.run_path` gli script seguenti. Ogni fase può essere richiamata lasciando aperti i set già presenti.

1. [Studio](../Modelli/felce_blender.py). `build()` restituisce il nome della nuova scena. Conservarlo in `name` e scrivere questo nome in `Saved/087/studio.txt` in UTF-8 per il controllo di gruppo.
2. [Controllo](../Modelli/controllo_felce.py). `report = verify(name)` misura la sorgente, esporta e ripete le prove in una seconda scena. Eseguire anche `verify_seats(name)` per le profondità e `verify_uv(name)` per gli abbinamenti fra vertici, UV e materiali.
3. Nello studio usare `shoot(name, range(1,15), save=True)` per le viste Cycles e la copia autonoma della scena. Con `fb = readback(name, report["scena"])` e `shoot(fb, [1,2,5,7,9,11,12], True, "fbx-")` rivedere la mesh di ritorno con le stesse finiture.
4. [Posa di gruppo](../Modelli/verde_foyer_blender.py). Con le scene del 085 e del 086 in memoria, `assemble(87)` e `shoot(87, False)` per le fotografie 15 e 16 e la copia separata `Insieme.blend`. La posa usa il nome della scena in `Saved/085/coppia.txt`.

## Esito delle verifiche

- In `Saved/087` sono registrati i resoconti `sorgente.json`, `ritorno.json`, `esportazione.json`, `prese.json` e `insieme.json`, le scene `Felce.blend` e `Insieme.blend`, `SM_Felce.fbx` e le viste Cycles.
- Le 4.087 parti sono connesse con 4.086 contatti, senza interferenze inattese. Nessun vertice spostato dopo il ritorno, inclusi i due convessi. Nel [brief](../docs/arte/087-felce.md) si trovano correzioni, misure e limiti dei materiali.
- Nessuna integrazione in Unreal e nessuna prova in gioco.
