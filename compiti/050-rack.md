# 050 Rack della stanza di registrazione

Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa

Nono oggetto della rifinitura, sotto le [cuffie del 049](049-cuffie.md).
Il [brief del rack](../docs/arte/rack.md) documenta riferimenti reali,
proporzioni e criteri per gli scatti ravvicinati.

## Criteri

- [x] Spalle in noce, maniglie con vaschetta e snodi, otto cantonali, ruote e freni.
- [x] Griglia a filo sul piano con 62 asole e quattro bocche laterali.
- [x] Tre file da 16 vie, sei ponti con manicotti, numeri e contrassegno della presa A13.
- [x] Due banchi da sei ingressi, 21 cursori, due processori stereo, alimentazione.
- [x] Quattro quadranti con lancette, graduazioni e tacche allineate ai comandi.
- [x] Quindici cavi posteriori, barre fermacavo, fascette e targa di officina.
- [x] Esportazione del modello, mappe e viste in Blender Cycles.

## Contratti usati

Come in [014](014-studio.md), [022](022-cuffie.md) e [024](024-arredi.md),
`SM_Rack` ha origine al pavimento, una collisione di 62 × 58 × 120 cm
e lo slot `MI_LED` dedicato al cambio di filtro. La faccia superiore
d'appoggio resta a 120,10 cm. A13 è in (12,6 / −23,235 / 113) cm in
Blender. Il cavo staccabile delle cuffie resta separato dal mobile.

La mesh di riferimento contiene 555.216 triangoli senza UCX e 16 slot.
Le mappe `Serigrafia`, `Quadrante` e `CalzaRack` si aggiungono alle due
finiture del leggio `Officina` e `NoceLeggio`. La riserva prevista dallo
script di importazione ha un obiettivo di 128.000 triangoli, da verificare
alla futura integrazione. Le curve dei ponti sono sviluppate in UV seguendo
la lunghezza dei cavi. Nella posa del 049 il ponte più vicino passa a circa
5 cm dalla guaina delle cuffie.

## Domande

- Per Claude, nella revisione riportare le tre nuove serie nei contratti.
  La presa e il filtro radio conservano i riferimenti precedenti.

## Consegna

Ramo locale `astra/050-rack` sopra `astra/049-cuffie`. Per rigenerare il
modello e le finiture dalla radice del progetto con Blender e il Python di
sistema dotato di Pillow e NumPy

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Rack.py -- --esporta Saved/050/Modello
```

La galleria locale è in `Saved/050/galleria.html`. Le scene di presentazione
sono `rack.blend` e `cuffie.blend` nella stessa cartella. I vetri degli
strumenti restano separati in Blender. Importazione e prove in Unreal
rimandate su richiesta dell'utente.
