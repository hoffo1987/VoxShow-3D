# 064 Boiserie, finestra e tenda della sala di registrazione

Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa
Completare le tre mesh della parete con un'unica famiglia di finiture.
La nuvola acustica è il compito indipendente 065.

## Criteri
- [Brief e riferimenti reali](../docs/arte/pareti-studio.md).
- Mantenere quote, origini, collisioni, materiali della sala e corsa delle falde.
- Generatori riproducibili, FBX e soli render in Blender con dettagli ravvicinati.

## Domande
Nessuna.

## Consegna

Ramo locale `astra/064-pareti`. Tutti i file binari restano in `Saved/064`.
In `boiserie.blend` le 16 doghe si modificano singolarmente. In `finestra.blend`
i fotogrammi 1, 21 e 46 corrispondono alla tenda raccolta, parzialmente aperta e
distesa. La scena `stanza.blend` presenta le finiture con due isole del 065.
È un fondale fotografico parziale, privo dei mobili. Il vetro, il soffitto e
i tamponi di posa sono presenti soltanto nella scenografia. L'album
`galleria.blend` contiene 35 render Cycles, compresi i 14 della nuvola.

| Modello | Triangoli | Solidi chiusi | Materiali | Riserva prevista |
|---|---:|---:|---:|---:|
| SM_Listelli | 29.400 | 142 | 9 | 11.000 |
| SM_Finestra | 96.506 | 279 | 7 | 17.500 |
| SM_Piega | 60.668 | 442 | 7 | 12.500 |

### Rigenerare dalla radice con Blender in PATH

```powershell
foreach ($nome in 'Listelli','Finestra','Piega') {
    blender -b --factory-startup --python-exit-code 1 --python "Modelli/Stanze/SM_$nome.py" -- --esporta Saved/064/Modello
}
blender -b --factory-startup --python-exit-code 1 --python Modelli/pareti_blender.py -- hip listelli all
blender -b --factory-startup --python-exit-code 1 --python Modelli/pareti_blender.py -- hip vano all
blender -b --factory-startup --python-exit-code 1 --python Modelli/pareti_blender.py -- hip vano stanza
blender -b --factory-startup --python-exit-code 1 --python Modelli/pareti_blender.py -- album
```

Per la vista di insieme occorre la scena del 065. Se è in una
copia diversa, aggiungere il percorso completo di `nuvola.blend` dopo
`stanza` e quello di `galleria.blend` del 065 dopo `album`. Senza il 065
si possono rifare le prime due serie e raccogliere le rispettive venti viste.

## Verifiche e limiti

Rientro dei tre FBX in Blender. Verificati volumi, orientamento, continuità,
UV, ingombri, una collisione da 92 × 6,5 × 270 cm sulla boiserie e nessuna
UCX aggiunta agli altri due modelli. La finestra e la tenda hanno 21 mappe
incorporate, la boiserie 18. Controllate le quattro trasformazioni nelle 46
pose rispetto alle formule di VoxStudioWindow. Superate nove prove Python
dell'importatore simulato. La resa delle riserve resta da valutare alla
successiva importazione. Nessuna prova in gioco o modifica a binari di Unreal.
