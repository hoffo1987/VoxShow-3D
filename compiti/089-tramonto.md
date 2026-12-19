# 089 · Trittico del lago

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/089-tramonto` da `78f15b0`

## Domande

Nessuna aperta. [Brief e riferimenti](../docs/arte/089-tramonto.md).

## Perimetro

[Voce 07](../docs/arte/inventario-ingresso.md). Un solo SM_Tramonto con tre cornici, paesaggio del lago, retro e ferramenta. Conservare posizione, distanza dagli arredi, nomi dei materiali e assenza di collisioni. Controllare modello e FBX reimportato nella sessione Blender collegata. Nessuna modifica al progetto Unreal.

## Riproduzione

Caricare lo [studio](../Modelli/tramonto_blender.py) con `runpy.run_path` nella sessione Blender tramite MCP. La funzione `run()` costruisce in scene nuove, richiama la verifica dell’FBX, allestisce il gruppo con gli arredi, salva e produce le viste Cycles. Per i soli controlli eseguire `s, obj = assemble()`, `paint(obj)`, `stage(s)` e `check, model, report = verify(s, obj)`. Per la posa usare `lounge(model)` con la scena del gruppo 087 già aperta o passarne esplicitamente il nome come secondo argomento. I set preesistenti restano aperti.

## Esito delle verifiche

In `Saved/089` si trovano `Tramonto.blend`, `SM_Tramonto.fbx`, i render e i resoconti `modello.json`, `ritorno.json`, `esportazione.json`, `uv.json` e `posa.json`. Le 1.268 parti risultano collegate alle dodici superfici di appoggio a muro, senza scarti sui vertici al ritorno. [Correzioni e misure](../docs/arte/089-tramonto.md). Nessuna integrazione in Unreal e nessuna prova in gioco.
