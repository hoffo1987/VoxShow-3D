# 049 Cuffie della stanza di registrazione

Di Astra · Consegnato in locale · M1 · 17 dicembre 2026

## Cosa

Ottavo oggetto della rifinitura chiesta dall'utente, dopo il
[microfono](048-microfono.md). Il [brief con i riferimenti reali](../docs/arte/cuffie.md)
descrive le cuffie, il cavo nelle due pose e il supporto da tavolo.

## Criteri

- [x] Fascia cucita, due molle, cursori graduati, forcelle, perni e cavetti intrecciati.
- [x] Calotte di noce scavate, colonnine, trasduttori da 40 mm, morsettiere e griglie.
- [x] Cuscinetti con pieghe distinte, 352 punti di filo complessivi, tela acustica e sigle S e D.
- [x] Tasti e USB-C a sinistra, interruttore a slitta, spia e jack a destra.
- [x] Supporto indipendente con sella cucita, stelo, ghiera, base zavorrata e piedini.
- [x] Cavo con due connettori e rivestimento in tessuto, avvolto e collegato al rack in Blender.
- [x] Render in Blender con vista esplosa del padiglione destro e dettagli dei collegamenti.

## Contratti usati

Come in [022](022-cuffie.md), l'oggetto mobile conserva i tre volumi di
collisione, le sette istanze con suffisso `_Cuffie` e la posizione di riposo
sul rack. La massa da 320 g e il codice che gestisce l'apertura restano
invariati. Nella posa distesa l'asse della presa sul padiglione destro
passa per (7,36 / 10,29367 / 8,86374) cm nel riferimento locale di Unreal.

| Mesh esportata | Triangoli | UCX |
|---|---:|---:|
| `SM_Cuffie` | 318.030 | 3 |
| `SM_SupportoCuffie` | 65.494 | 3 |

Le mappe `Calotta`, `Nappa` e `ReteCuffie` alimentano tre varianti di
`M_VoxArchetto`. La quarta mantiene `Studio_Satinato`. Tutte ricevono
`Spread` e `LastSpread`. Il supporto riusa `Officina` e `NoceLeggio`.

`Modelli/cavo_cuffie.py` costruisce in Blender il cavo di diametro 3,6 mm,
con spina da 3,5 mm e adattatore stereo da 6,35 mm. L'algoritmo cerca il
raggio delle spire o la profondità dell'ansa in modo che lo sviluppo tra i
manicotti misuri 147,74 cm con tolleranza 0,001 cm. Il gioco continua a
generare il cavo con `FVoxHeadphoneCable`. Nessun cavo fisso negli FBX.

## Domande

- Per Claude, nella revisione riportare nei contratti le tre famiglie di
  mappe e il supporto separato `SM_SupportoCuffie`. Il supporto è un modello
  aggiuntivo. La posizione iniziale in gioco resta quella sul rack.

## Consegna

Ramo locale `astra/049-cuffie` sopra `astra/048-microfono`. Da PowerShell
nella radice del progetto si rigenerano i due modelli con le loro finiture.

```powershell
foreach ($nome in 'Cuffie','SupportoCuffie') {
    blender -b --factory-startup --python-exit-code 1 --python "Modelli/Stanze/SM_$nome.py" -- --esporta Saved/049/Modello
}
```

La galleria locale in `Saved/049/galleria.html` raccoglie 22 render Cycles.
In `Saved/049/cuffie.blend` le cuffie sono appese e il padiglione destro
è scomponibile. In `Saved/049/sulrack.blend` il cavo arriva al pannello del
rack esistente. Nessuna importazione o prova in Unreal, come chiesto dall'utente.
