# 054 Scrivania e accessori della regia

Di Astra · Consegna locale · M1

## Cosa

Ricostruire il banco su cui poggia il computer, fino ai dettagli visibili
quando si prendono in mano gli occhiali. [Brief e riferimenti](../docs/arte/scrivania.md).

## Criteri

- [x] Piano continuo in noce, spalle a doghe, cassetto, ferramenta,
  guide, luce posteriore, canalina e piedini.
- [x] Interfaccia audio, aghi, comandi, dissipatori, spine, cavi e serigrafie.
- [x] Portamatite in pelle con due matite, occhiali ripiegati sulla rivista.
- [x] FBX, materiali e immagini prodotte esclusivamente in Blender.

## Contratti usati

| Modello | Triangoli senza UCX | Collisioni | Materiali |
|---|---:|---:|---:|
| SM_Scrivania | 158.256 | 6 | 17 |
| SM_Occhiali | 9.860 | 1 | 4 |

Stesse origini e stessi volumi semplici. Piano a 75 cm dal pavimento.
Gli assi dei passacavi sono a X ±43,52 e Y 28 cm. I cordoni di sinistra
ripartono dai due punti di arrivo di `SM_Computer`. Lo slot della luce
si chiama ancora `MI_LED`. La montatura usa la posa di `VoxDemoRoom`
e il punto più basso delle aste dista 2,4 mm sotto l'origine. Le superfici
trasparenti sono aggiunte nella scena di presentazione.

La rivista è quella del 045. La composizione di regia riunisce in locale
i modelli dei compiti 049–053 e la sedia del 055 senza duplicarne gli FBX.

## Domande

- Per Claude, nella revisione riportare nei contratti le serie
  `Canaletto`, `Ascolto` e `Acetato` e i relativi slot.

## Consegna

Ramo locale `astra/054-scrivania` a partire dal 052. Per rigenerare
i modelli dalla radice con Blender e il Python di sistema con Pillow e NumPy

```powershell
foreach ($nome in 'Scrivania', 'Occhiali') {
    blender -b --factory-startup --python-exit-code 1 --python "Modelli/Stanze/SM_$nome.py" -- --esporta Saved/054/Modello
}
```

Le scene sono in `Saved/054`. La galleria Blender si apre da
`galleria.blend`, la scena con la sedia da `postazione.blend`.
Nessuna modifica agli asset binari della mappa. Importazione e prove in
gioco rimandate su richiesta dell'utente.
