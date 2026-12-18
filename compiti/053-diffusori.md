# 053 Diffusori della regia

Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa

I due monitor ai lati del computer, nello studio del [banco 051](051-banco.md).
Il [brief](../docs/arte/diffusori.md) raccoglie i riferimenti fotografici, le sezioni
degli altoparlanti e i criteri delle viste ravvicinate.

## Criteri

- [x] Cassa in noce con filetti incassati, quattro isolatori e insegne della regia.
- [x] Woofer in lino, parapolvere, sospensione, cestello a otto bracci, magnete,
  centratore, avvolgimento e terminali.
- [x] Guida ovale, cupola invertita e protezione bombata con 62 fili intrecciati.
- [x] Condotto anteriore a bocca svasata, regolazione fine e lente della spia.
- [x] Dissipatore, controlli posteriori, XLR, jack, RCA, alimentazione e cavi.
- [x] Modello FBX, finiture e scene con texture incorporate. Venti viste in Blender Cycles.

## Contratti usati

`SM_Diffusore` rimane un solo modello con fronte verso −Y e origine al centro
degli appoggi sul piano. Il mobile completo occupa 18 × 17,9 × 31 cm.
Resta il volume UCX di 18 × 18 × 31 cm. Le due istanze in `VoxDemoRoom`
mantengono la quota di 75 cm, la distanza di 102 cm fra i centri e gli angoli
opposti di 9°. Il comando `EVoxControl::Monitors` e lo slot `MI_LED` rimangono
invariati. I cavi terminano nei passacavi dello zoccolo, entro la sagoma del
diffusore. Nella scena della coppia un esemplare è girato per mostrare il retro.

Il modello di riferimento ha 190.240 triangoli senza UCX e 14 slot.
La mesh di riserva ha un obiettivo di 94.000 triangoli, da verificare alla
futura integrazione. Le serie `LinoDiffusore` e `PiastraDiffusore` si aggiungono
alle superfici `Officina`, `NoceLeggio` e `CalzaRack`.

## Consegna

Ramo locale `astra/053-diffusori` sopra `ab301a1`. Per rigenerare il modello
e le mappe dalla radice del progetto con Blender e il Python di sistema
dotato di Pillow e NumPy

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Diffusore.py -- --esporta Saved/053/Modello
```

In `Saved/053` si trovano `diffusore.blend`, `coppia.blend`, `galleria.blend`
con i venti render incorporati e `galleria.html`. I generatori e le istruzioni
rimangono nel repository. L'importazione e la verifica in gioco sono rinviate
su richiesta dell'utente.
