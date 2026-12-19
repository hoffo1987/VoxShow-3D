# 095 · Bobina e freccia verso il cinema

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/095-pellicola` da `7e6ccef`

## Domande

Nessuna aperta.

## Perimetro

[Inventario 13](../docs/arte/inventario-ingresso.md). Ultimo dei 13 oggetti, prima delle otto strutture. Conservare verso e ingombro di `SM_Pellicola`. Collegare il nastro alla bobina, verificare gli attacchi, il mozzo e le forature anche sull’FBX. Controllare le tre insegne alle quote di posa. Nessuna modifica alle interazioni del rullo di gioco.

## Consegna

[Brief, foto reali e misure](../docs/arte/095-pellicola.md). Per rigenerare da Blender MCP eseguire `runpy.run_path` su `Modelli/Ingresso/pellicola_blender.py`, poi la funzione `run(range(1,17))`. La posa riusa i due FBX della scena comune in `Saved/094/set.json`. Se si parte da una sessione nuova, richiamare prima `run()` di `marchio_blender.py`, poi `run()` di `caffe_blender.py`. I controlli condivisi di 094 sono parametrizzati. Sul ristoro restituiscono le stesse 52 misure dei riporti e le stesse impronte dei 73 fissaggi con il marchio.

In `Saved/095` sono presenti `Pellicola.blend`, `SM_Pellicola.fbx`, rapporti JSON e 16 viste Cycles. Il file Blender comprende le scene del sorgente, del ritorno e della posa delle tre insegne. Tutti gli 84 attacchi arrivano al setto e la freccia verso il cinema lascia 14,68 mm al bordo. Nessuna prova UE o in gioco.

[Inventario](../docs/arte/inventario-ingresso.md) a 13 su 21. Gli oggetti sono terminati. La prima struttura è il portone.
