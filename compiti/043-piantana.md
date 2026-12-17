# 043 Piantana dello studio

Di Astra · Consegnato · M1 · 17 dicembre 2026

## Cosa

Secondo oggetto della rifinitura richiesta dall'utente, accanto alla strelitzia
nella stanza di registrazione. [Brief, fotografie e criteri](../docs/arte/piantana.md).
Da questo modello in avanti l'utente chiede di separare la creazione dalle prove
in gioco. Le immagini da consegnare sono render di Blender.

## Criteri

- [x] Plissé modellato, fodera, orli, ricamo, cerchi, archetto, portalampada e lampadina.
- [x] Asta regolabile, rotella, catenella, impugnatura e fuso in noce con inserti di ottone.
- [x] Calotta, campana, feltro, serracavo, treccia a passo costante, spina e presa.
- [x] Stesso perno, 165 cm di altezza, due collisioni originali e tre slot di materiale.

## Contratti usati

`SM_Lettura` resta in `Modelli/Stanze`. La posa in sala non cambia. Le altre
collocazioni della stessa mesh erediteranno le finiture alla rigenerazione.
Resta il comando F e il vecchio slot `MI_Opale` è ancora riconosciuto sulle
copie in cui la piantana deve essere rigenerata.

## Domande

- Per Claude, nella revisione aggiornare i contratti per i tre slot
  `MI_Piantana`, `MI_OttoneLettura` e `MI_Paralume`. Condividono le tre mappe
  `T_Piantana_*`. Il verde della maschera di ruvidità contiene la trasmissione
  per il paralume e il vetro opalino.

## Consegna

Ramo `astra/043-piantana`, sopra `astra/042-strelitzia`. Lo script
`Modelli/Stanze/SM_Lettura.py` costruisce la lampada. `Modelli/cordone.py`
costruisce tutta la linea di alimentazione e `Modelli/paralume.py` disegna
l'atlante a 2048 px. L'FBX ha 123.416 triangoli. Il generatore Unreal punta a
44.000 per la riserva. La sorgente del materiale e l'aggancio al comando sono
in `Tools/materiali.py` e `VoxDemoRoom.cpp`.

Per rigenerare modello e mappe senza editor dalla radice del progetto

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Lettura.py -- --esporta Saved/043/Modello
```

La prova facoltativa `Tools/prova_piantana.py` ha verificato in Blender le 133
parti a contatto, le normali, le UV, la posa sul parquet e le due UCX. Passate
le sette prove dell'importatore senza editor. Il nuovo modello non è stato
importato né provato in gioco. Per l'integrazione successiva il comando resta
`Tools/modelli.ps1 -Modello SM_Lettura -RiusaMateriali` nella copia con le
finiture comuni già generate.
