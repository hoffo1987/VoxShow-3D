# 065 Nuvola acustica sospesa dello studio

Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa

Rifare `SM_Nuvola` per le dodici posizioni a soffitto della sala di registrazione. Conservare
l'onda originale in noce, le dimensioni, le sospensioni e le sostituzioni di materiale della stanza.
Il [brief della nuvola](../docs/arte/nuvola.md) riunisce fotografie, schede, quote e criteri delle viste.

## Domande

Nessuna.

## Consegna

Ramo locale `astra/065-nuvola` dalla base `bb2b7a8`. Il [generatore](../Modelli/Stanze/SM_Nuvola.py)
riunisce [cassa, sospensioni e illuminazione](../Modelli/sospensione_nuvola.py),
[onda e rivestimento](../Modelli/onda_acustica.py) e [finiture](../Modelli/finiture_nuvola.py).
Lo [script delle fotografie](../Modelli/nuvola_blender.py) prepara le viste e incorpora le immagini
nella galleria. Da PowerShell, nella radice di progetto e con Python, Pillow e NumPy disponibili, usare

```powershell
. ./Tools/comune.ps1
& (Get-VoxBlender) -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/Stanze/SM_Nuvola.py -- --esporta Saved/065/Modello
& (Get-VoxBlender) -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/nuvola_blender.py -- hip tutte verifica
```

Per aggiornare una vista singola si può sostituire `tutte verifica` con il nome del render senza
estensione. Con `galleria verifica` si ricostruisce la raccolta dai PNG locali e si rileggono i file.

| File in `Saved/065` | Contenuto |
|---|---|
| `nuvola.png` e `gruppo.png` | Anteprime della singola isola e delle dodici istanze di sala |
| `nuvola.blend` | Radice `SM_Nuvola` e otto figli, 21 mappe incorporate. Luci, fondale e tamponi di posa separati |
| `galleria.blend` | Quattordici viste Cycles incorporate, tra cui luce radente, esploso, tirante, cavo, orlo e viti |
| `Modello/SM_Nuvola.fbx` | Mesh unica, 59.607 vertici sorgente, 116.158 triangoli, 16 materiali, nessun volume UCX aggiunto |
| `Modello/T_*.png` | Tinta, rilievo e ruvidità delle serie Vena, Fibra, Studio_Satinato, Officina, FaldaNuvola, TrecciaNuvola e MarcaNuvola |

## Verifiche e limiti

- Riaperte le due scene e reimportato l'FBX in Blender 5.3.1. Controllati i nomi delle parti,
  i volumi, la continuità degli spigoli, le UV e gli ingombri di 222,4 × 121,4 × 27,95 cm.
- Controllate le quattordici viste. La posizione di gruppo segue le coordinate della regia. I
  tamponi da 5 mm sopra i rosoni sono esclusi dall'FBX per conservare le quote di partenza.
- Collegamenti alle finiture aggiornati in `Tools`. Resta invariato l'obiettivo della geometria di
  riserva di 5.000 triangoli per isola. La resa delle cuciture nella versione ridotta andrà
  controllata all'importazione.
- Solo Blender in background. Mappa e asset Unreal invariati. Nessuna prova in gioco e nessuna
  pubblicazione del ramo.
