# 091 · Partitura

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/091-partitura` da `cbc8bd3`

## Domande

Nessuna aperta. [Brief e riferimenti](../docs/arte/091-partitura.md).

## Perimetro

[Voce 09](../docs/arte/inventario-ingresso.md). Conservare le due battute, posizione, ingombri, simboli musicali e le due file di canne. Verificare su sorgente e ritorno FBX le staffe, i distanziali, i rilievi e lo spazio dal ficus. Le scene precedenti rimangono aperte. Nessuna integrazione in Unreal né prova in gioco.

## Riproduzione e controlli

Dalla sessione Blender MCP, `runpy.run_path` su `Modelli/Ingresso/partitura_blender.py`, poi `run(comparison=[1,2,3,4,5,6,7,8,9,11,12,13,14], views=[10,15])`. La posa comune usa la scena aperta `090 · Accordo e accoglienza`. Ripristinare la scena attiva dopo le operazioni.

Verificate le 26 boccole e le facce di battuta dei piccoli perni contro le note e le stanghette. Sorgente e ritorno FBX coincidono su 570 volumi e 630 contatti. Controllato lo spazio dal ficus e dall’onda nelle pose di mappa. In `Saved/091` rimangono `Partitura.blend`, `SM_Partitura.fbx`, rapporti JSON con misure, impronte, confronto dell’esportazione e viste Cycles. Nessuna modifica alla mappa e nessun test in Unreal o in gioco.
