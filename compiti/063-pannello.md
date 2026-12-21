# 063 Pannelli fonoassorbenti della sala di registrazione

Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa

Rifare `SM_Pannello` con stoffa tesa, gole e fermature, doghe in noce, minuterie in ottone,
illuminazione sotto la traversa e montaggio posteriore. Mantenere le sette pose previste per
ogni studio. Il [brief del pannello](../docs/arte/pannello.md) riunisce i riferimenti fotografici,
le sezioni costruttive e le quote.

## Domande

Nessuna.

## Consegna

Ramo locale `astra/063-pannello` dalla base `bb2b7a8`. Il [generatore](../Modelli/Stanze/SM_Pannello.py)
riunisce la [cassetta e gli agganci](../Modelli/cassetta_acustica.py), la
[trapuntatura](../Modelli/trapuntatura.py), le [doghe e la gola luminosa](../Modelli/profilo_acustico.py)
e le [finiture](../Modelli/finiture_pannello.py). Per l'esportazione da PowerShell, con Python,
Pillow e NumPy disponibili, nella radice della copia del progetto usare

```powershell
. ./Tools/comune.ps1
& (Get-VoxBlender) -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/Stanze/SM_Pannello.py -- --esporta Saved/063/Modello
```

| File locale in `Saved/063` | Contenuto |
|---|---|
| `pannello.blend` | Modello unitario con dieci parti e 21 mappe incorporate |
| `galleria.blend` | 19 render Cycles incorporati, tra cui il montaggio esploso e le due scale della sala |
| `Modello/SM_Pannello.fbx` | Una mesh senza collisioni, 71.228 vertici sorgente, 134.564 triangoli, 15 materiali |
| `Modello/T_*.png` | Tinta, rilievo e ruvidità. Il generatore del pannello produce le serie Officina, FibraPannello, BordoPannello e TarghettaPannello. La scena usa anche Fibra, Vena e Studio_Satinato dalle finiture comuni |

### Vista comune del 062

In `Saved/063/pannello.blend` caricare la radice `SM_Pannello` con tutti i figli diretti,
ovvero Fissaggi a parete, Materassino, Fodera a canali, Cuciture, Doghe, Traversa, Profilo LED,
Diffusore opalino e Cablaggio. Escludere il Fondale.

Scala modello unitaria in metri, fronte −Y, centro inferiore in (0, 0, 0), altezza 1 m.
Per la parete del telo impostare `scale.z=1.44` sulla radice e base a 1,14 m, due pannelli
in asse a X 1,43 e 2,09 m. Il diffusore a 3,26 m va 7 cm più avanti, verso −Y. I materiali
hanno già la compensazione UV per Z 1,44 e le texture sono incorporate. Per replicare la luce
radente dei provini duplicare l'area rettangolare «Luce radente», posizionata in metri a
(0, −0.043, 1.347) rispetto alla base, senza ulteriore scala.

## Verifiche e limiti

- Riaperte le due scene e reimportato l'FBX in Blender 5.3.1. Controllati i nomi della gerarchia,
  i volumi, la continuità degli spigoli, le UV, i materiali e gli ingombri di 60 × 8,322 × 100 cm.
  Il primo provino conservava sulla radice il nome del faro. La scena definitiva usa `SM_Pannello`.
- Verificati visivamente i 19 render. Le due scale di regia usano il passo reale fra moduli e i
  rapporti di ripetizione del legno e del tessuto indicati nel codice della stanza.
- Aggiornati i collegamenti alle finiture in `Tools`. Resta invariato l'obiettivo di 5.000 triangoli
  per la geometria di riserva già impostato nella stanza. La resa delle impunture nella versione
  ridotta andrà controllata all'importazione.
- Solo Blender in background, senza modifiche alla mappa e agli asset Unreal. Nessuna prova in gioco
  e nessuna pubblicazione del ramo.
