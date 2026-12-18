# 061 Faro su binario della sala di registrazione

Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa

Rifare `SM_Faro` alla scala dei fari esistenti in regia, con presa, snodi, cavo, raffreddamento,
gruppo ottico, schermatura e targhe leggibili da vicino. Il [brief del faro](../docs/arte/faro.md)
raccoglie i riferimenti fotografici, le schede e i criteri delle viste.

## Domande

Nessuna.

## Consegna

Ramo locale `astra/061-faro` dalla base `99050ec`. Il [generatore](../Modelli/Stanze/SM_Faro.py)
assembla la [presa e la forcella](../Modelli/binario_faro.py), la [testa](../Modelli/testa_faro.py)
e le [finiture](../Modelli/finiture_faro.py). Per rigenerare il modello da PowerShell nella radice
della copia di lavoro, con Python, Pillow e NumPy disponibili, usare

```powershell
. ./Tools/comune.ps1
& (Get-VoxBlender) -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/Stanze/SM_Faro.py -- --esporta Saved/061/Modello
```

| File locale in `Saved/061` | Contenuto |
|---|---|
| `faro.blend` | Sette parti del faro, dodici mappe incorporate, tratto di binario separato e luci di presentazione |
| `galleria.blend` | Sedici render Cycles incorporati, tra cui acceso e spento a parità di inquadratura |
| `Modello/SM_Faro.fbx` | Una mesh senza collisioni, 48.306 vertici sorgente, 94.644 triangoli e 15 materiali |
| `Modello/T_*.png` | Tinta, rilievo e ruvidità per Officina, GuscioFaro, TargaFaro e TrecciaFaro. La routine condivisa produce anche NoceLeggio, inutilizzato sul faro |

## Verifiche e limiti

- Riaperte le due scene e reimportato l'FBX in Blender 5.3.1. Controllati origine, dimensioni,
  UV, materiali, conteggi, immagini incorporate e continuità degli spigoli delle sette parti.
- Esaminate le sedici viste Cycles. Corretti l'affioramento delle costole attraverso il fondello,
  la profondità della sede esagonale sui perni e l'inquadratura della scala di fase.
- Aggiornati i collegamenti delle finiture in `Tools`. Per le ottanta istanze previste negli otto
  studi, l'obiettivo della geometria di riserva è di 16.800 triangoli per faro. La riduzione effettiva
  e la tenuta delle lamelle andranno controllate in occasione dell'importazione.
- Solo Blender in background. Restano invariati mappa, codice della sala e asset binari Unreal.
  Nessuna prova in gioco e nessuna pubblicazione del ramo.
