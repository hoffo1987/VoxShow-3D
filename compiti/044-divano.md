# 044 Divano dello studio

Di Astra · Consegnato · M1 · 17 dicembre 2026

## Cosa

Terzo oggetto della rifinitura chiesta dall'utente, accanto alla piantana
nella stanza di registrazione. [Brief, fotografie e criteri](../docs/arte/divano.md).
Consegna visiva solo con render di Blender.

## Criteri

- [x] Ciniglia ruggine, doppio cordoncino, schienali con dodici bottoni foderati e pieghe di trazione.
- [x] Due sedute distinte, braccioli sagomati, filetto e impuntura lungo tutto il perimetro.
- [x] Cuscino ricamato a sole e onde, rullo con fasce, rosette e bottoni a croce.
- [x] Plaid di lana a spina, due lembi, cimose, etichetta e 48 frange ritorte.
- [x] Basamento di noce, inserti di ottone, piastre con viti, puntali e feltri.

## Contratti usati

`Modelli/Stanze` conserva i quattro nomi e le origini. Il plaid fa parte del
telaio. Le due istanze di `SM_Seduta` restano indipendenti. Il cuscino e il
guanciale conservano ingombro e collisione propri. Le pose dei cuscini nella
scena fotografica sono scelte in Blender. In sala la posa dipende dalla fisica.

| Modello | Triangoli per copia | UCX per copia |
|---|---:|---:|
| `SM_Divano` | 218.820 | 10 |
| `SM_Seduta` | 30.726 | 1 |
| `SM_Cuscino` | 45.748 | 1 |
| `SM_Guanciale` | 42.048 | 1 |

## Domande

- Per Claude, nella revisione aggiornare i contratti per `MI_Ciniglia` e
  `MI_Bordino` con le mappe `T_Ciniglia_*` a 2048 × 2048 e per `MI_Plaid`
  con `T_Plaid_*` a 1024 × 2048. La ciniglia si ripete ogni 56 cm.
  La coperta usa il telo intero con i bordi bloccati.

## Consegna

Ramo `astra/044-divano` sopra `astra/043-piantana`. Il taglio della coperta
è in `Modelli/coperta.py` e i filati sono in `Modelli/tappezzeria.py`.
Per rigenerare gli FBX e le sei mappe dedicate dalla radice del progetto

```powershell
foreach ($nome in 'SM_Divano','SM_Seduta','SM_Cuscino','SM_Guanciale') {
    blender -b --factory-startup --python-exit-code 1 --python "Modelli/Stanze/$nome.py" -- --esporta Saved/044/Modello
}
```

La scena locale `Saved/044/divano.blend` contiene le texture. La galleria
`Saved/044/galleria.html` riunisce due viste d'insieme e sette dettagli.
Gli script d'importazione prevedono la riserva a 62.000 triangoli per il
telaio e i tre materiali dedicati. Importazione e prove in gioco rimandate
su richiesta dell'utente.
