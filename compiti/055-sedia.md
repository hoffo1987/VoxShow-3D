# 055 Sedia della regia

Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa

La sedia girevole davanti alla scrivania. Il [brief della sedia](../docs/arte/sedia.md)
raccoglie i riferimenti fotografici e i criteri per le viste ravvicinate.

## Criteri

- [x] Pelle petrolio con trama continua, sedile sagomato, bordino e tre impunture.
- [x] Schienale avvolgente, quattro riprese con doppia cucitura e undici doghe in noce.
- [x] Ponte lombare con viteria, perni e placca in smalto. Braccioli rivestiti,
  guscio di legno curvato, filetti in ottone e snodo a vite incassata.
- [x] Piastra inferiore, volantino della tensione, leva pneumatica e colonna.
- [x] Cinque razze e cinque forcelle con dieci battistrada a contatto col suolo.
- [x] FBX, finiture, scena Blender e venti render Cycles incorporati nella galleria.

## Contratti usati

`SM_Sedia` resta un unico modello con fronte verso −Y e origine al suolo al
centro della base. Seduta a circa 48 cm e cuscino dello schienale a 90,6 cm.
Il cordoncino superiore aggiunge circa 1,6 mm. L'ingombro misurato è
64,60 × 66,44 × 90,76 cm. I due volumi UCX misurano 50 × 49 × 48 cm
e 48 × 9 × 42 cm, centrati rispettivamente in (0, 0, 24) e (0, 21, 69) cm.
La posa in `VoxDemoRoom` e il comando `EVoxControl::Chair` restano invariati.

Il modello comprende 1.897 punti di cucitura, di cui 797 sul sedile, 700 sullo
schienale e 400 sui braccioli. In totale 527.550 triangoli senza UCX e dieci slot. L'obiettivo della riserva è di
116.000 triangoli, da verificare alla futura importazione. La serie
`PelleSedia` serve pelle, bordo e filo. Le restanti parti riusano
`Officina` e `NoceLeggio`.

## Consegna

Ramo locale `astra/055-sedia` sopra `9b4eb22`. Per rigenerare il modello
e le finiture dalla radice del progetto con Blender

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Sedia.py -- --esporta Saved/055/Modello
```

La scena `Saved/055/sedia.blend` ha sette mesh nel gruppo con radice
`SM_Sedia`. I sette oggetti sono all'origine, senza correzioni di posa.
La galleria è in `Saved/055/galleria.blend` e `Saved/055/galleria.html`.
Importazione e verifica in gioco sono rinviate su richiesta dell'utente.
