# 048 Microfono della stanza di registrazione

Di Astra · Consegnato in locale · M1 · 17 dicembre 2026

## Cosa

Settimo oggetto della rifinitura chiesta dall'utente, accanto al leggio del
[047](047-leggio.md). Il [brief con i riferimenti reali](../docs/arte/microfono.md)
descrive la testata, l'antipop e la meccanica fino al piede.

## Criteri

- [x] Capsula bifacciale su appoggio elastico, doppia rete, archetto e ghiere.
- [x] Due corone di tiranti, selettori sul fusto, XLR con fermo e scarico di trazione.
- [x] Tulle indipendente e collo flessibile con sedi, ghiera e crimpature.
- [x] Bielle e molle fra i perni originali, cavo nelle sei guide e morsetto sul noce.
- [x] Piede con tamponi, asta graduata, monitor con controllo a rotella e cavetto di ritorno.
- [x] Render di Blender con la testata completa e le viste interne.

## Contratti usati

Come in [018](018-postazione-doppiaggio.md) e [019](019-braccio-microfono.md),
le quattro parti del braccio hanno origine comune. Nel riferimento di Blender
dopo lo spostamento di 0,9 e 2,5 cm, gli assi passano per (30,9 / 2,5 / 46),
(14,9 / 2,5 / 85) e (−24,1 / 2,5 / 72). Il piano si appoggia al morsetto
alle quote locali 3,20 e 7,28 cm. La testata mantiene quattro volumi di presa.

| Modello | Triangoli | UCX |
|---|---:|---:|
| `SM_Asta` | 87.848 | 3 |
| `SM_Morsetto` | 47.812 | 6 |
| `SM_Bilanciere` | 44.708 | 6 |
| `SM_Avambraccio` | 36.712 | 5 |
| `SM_Microfono` | 383.572 | 4 |

La rete esterna usa 128 fili, ciascuno con 152 segmenti. Il cavo e il
tulle restano oggetti separati negli scatti. In gioco li costruiscono
`FVoxBoom` e `AddVoxPopScreen`. Nessun duplicato nei cinque FBX.
Nella posa fotografica il cavo di diametro 6,4 mm misura 133,33 cm.
Il tessuto è centrato in (−29,1 / −7,5 / 86), raggio 6,24 cm.

## Domande

- Per Claude, nella revisione riportare nei contratti il riuso delle finiture
  `Officina` e `NoceLeggio` del 047 anche sui cinque pezzi della postazione.
  La rete in `MI_Alluminio` e i tiranti in `MI_Tela` conservano le sostituzioni
  della stanza. Restano separati `MI_InOnda` e `MI_Schermo` del controller.

## Consegna

Ramo locale `astra/048-microfono` sopra `astra/047-leggio`. Moduli comuni in
`Modelli/braccio.py`, `Modelli/antipop.py` e `Modelli/microfonia.py`.
Per rigenerare i cinque modelli e le finiture condivise

```powershell
foreach ($nome in 'Asta','Morsetto','Bilanciere','Avambraccio','Microfono') {
    blender -b --factory-startup --python-exit-code 1 --python "Modelli/Stanze/SM_$nome.py" -- --esporta Saved/048/Modello
}
```

La scena locale `Saved/048/microfono.blend` espone i componenti della
testata separatamente. In `Saved/048/insieme.blend` compare anche il
leggio con il copione. La galleria locale è in `Saved/048/galleria.html`.
Importazione in Unreal e prove in gioco rimandate su indicazione dell'utente.
