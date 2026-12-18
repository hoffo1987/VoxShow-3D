# 059 Insegna ON AIR

Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa

La spia di registrazione dello studio. Il [brief dell'insegna](../docs/arte/onair.md)
raccoglie i riferimenti fotografici, le quote e i criteri di lettura.

## Criteri

- [x] Stessa scritta ON AIR e stesso ingombro di 49,90 × 8,15 × 16 cm.
- [x] Profilo sagomato della lente, due spie circolari e finestre laterali.
- [x] Lettere individuali in rilievo con zoccolo scuro e bordi raccordati.
- [x] Cornice in smalto, guarnizioni, perni e teste delle viti con taglio.
- [x] Piastra a parete con asole, tamponi, fermacavo, morsettiera e targa.
- [x] FBX e finiture, sette parti nella scena, galleria con tredici render Cycles.

## Scena per lo schermo

La scena accesa è pronta dalle 03:03:48. La revisione finale libera i rivetti e i
cappucci dei perni dalle sovrapposizioni con la cornice e distingue i due
morsetti del comando. Per un eventuale nuovo scatto ricaricare il gruppo
senza variazioni alla posizione.

Per comporre lo scatto del 058, caricare la radice `SM_OnAir` e i sei figli
dalla scena `Saved/059/onair.blend`, escludendo `Fondale`, luci e camera.
Il fronte guarda −Y. Le quote sono in metri con origine al centro del bordo
inferiore. Rispetto all'origine di `SM_Schermo`, con la larghezza del telo
in X e il pubblico a −Y, porre la radice a X 0, Y +0,06 e Z +2,04 m e scala 1,47.
Sono le pose della stanza, dove lo schermo ha scala 1,42. Se si lascia
lo schermo a scala uno, dividere la traslazione e la scala della spia per
1,42. Il materiale `MI_InOnda` contiene il nodo Valore `Registrazione` a
1 per la registrazione e 0 per il riposo. Mantenere i materiali
originali dell'insegna durante il collegamento.

## Contratti usati

`SM_OnAir` rimane una mesh statica senza collisione UCX. La radice è
all'origine e la faccia delle lettere è a Y −4,15 cm. I quattro tamponi
arrivano a Y +4 cm. Montaggio e accensione seguono `VoxDemoRoom.cpp`
sia sopra lo schermo sia presso la porta.

Il generatore restituisce 42.972 vertici, 84.944 triangoli e dieci slot.
L'obiettivo della riserva passa da 4.800 a 18.400 triangoli per conservare
i bordi delle lettere e le aperture ai lati. L'esito del ridimensionamento
resta da verificare alla futura importazione.

Il comando esistente della stanza sceglie il materiale dinamico per nome,
`MI_InOnda`. Le altre superfici usano `Officina`, `OpalinaSpia` e
`TargaSpia`. In Blender la scena incorpora nove mappe. Il fondale serve
solo per la presentazione e resta separato dal gruppo dell'insegna.

## Consegna

Ramo locale `astra/059-onair` sopra `72e7929`. Servono Blender, Python,
Pillow e NumPy. Per rigenerare il modello e le finiture dalla radice

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_OnAir.py -- --esporta Saved/059/Modello
```

Scena in `Saved/059/onair.blend`, galleria in `Saved/059/galleria.blend`
e `Saved/059/galleria.html`. I file prodotti in `Saved/059` restano nella
copia locale. L'utente ha chiesto soltanto le verifiche di Blender.
Importazione e verifica in gioco sono rinviate.

### Integrazione negli otto studi

Dopo la consegna Blender, per la richiesta dell’utente di usare i modelli
nuovi in tutta la casa, il [057 degli studi](057-otto-studi.md) include anche questo
modello. Importato il 18 dicembre con Nanite, dieci slot e 84.944 triangoli e 18.400 nella mesh di riserva.
La [galleria di gioco](../docs/arte/modelli/index.html#doppiaggio) mostra il risultato in Unreal.
