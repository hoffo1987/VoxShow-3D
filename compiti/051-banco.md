# 051 Banco della stanza di registrazione

Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa

Decimo oggetto della rifinitura, dopo il [rack](050-rack.md).
Il [brief del banco](../docs/arte/banco.md) riunisce i riferimenti reali e i criteri
per il mobile, la superficie di lavoro e il cablaggio.

## Criteri

- [x] Guance in noce con filetto, due montanti traforati, trave e piedi regolabili.
- [x] Rullo in pelle con 328 punti di cucitura e barra con sedici finestre.
- [x] Sedici canali con quattro manopole ciascuno, due pulsanti, dodici segmenti,
  scala e presa concava. Nomi delle piste e numerazione riscontrabile sul retro.
- [x] Ascolto con tre manopole, due VU, due prese e i quattro tasti di trasporto.
- [x] Due cursori mobili del mix esportati come un solo modello riutilizzabile.
- [x] Sedici ingressi microfonici, cinquanta jack, due XLR di uscita,
  due DB25, otto rami diretti e alimentazione con rientro nel fondo.
- [x] FBX, finiture e presentazione in Blender Cycles.

## Contratti usati

`SM_Banco` mantiene l'origine al suolo, i tre volumi UCX, i centri dei segmenti
frontali e l'inclinazione di 10°. Le guide a 37,70 e 47,66 cm dal centro
ricevono due copie di `SM_Cursore`. La corsa di 18,85 cm inizia a −27,725 cm
sul piano locale. La presa resta separata dal banco. Il cablaggio sporge
sul retro fino a 45,262 cm dall'origine, oltre il volume della scocca.

Il banco conta 495.076 triangoli senza UCX e 18 slot. Ogni cursore aggiunge
1.828 triangoli e riusa tre finiture. Per la futura importazione l'obiettivo della
mesh di riserva del banco è di 125.000 triangoli. Le nuove serie `Canali` e
`Ingressi` affiancano `Officina`, `NoceLeggio`, `PelleLeggio`, `Quadrante` e
`CalzaRack`. Lo slot `MI_PelleBanco` scurisce la pelle del leggio.

## Consegna

Ramo locale `astra/051-banco` sopra `astra/050-rack`. Dalla radice del
progetto, con Blender e il Python di sistema dotato di Pillow e NumPy

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Banco.py -- --esporta Saved/051/Modello
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Cursore.py -- --esporta Saved/051/Modello
```

La scena locale è in `Saved/051/banco.blend` e la galleria in
`Saved/051/galleria.html`. I vetri antiriflesso dei due VU restano nella
scena di presentazione. Su richiesta dell'utente, importazione e verifica
in Unreal sono rinviate.
