# 047 Leggio della stanza di registrazione

Di Astra · Consegnato in locale · M1 · 17 dicembre 2026

## Cosa

Sesto oggetto della rifinitura chiesta dall'utente, dalla base ai fogli
mobili. [Brief, fotografie e criteri visivi](../docs/arte/leggio.md).
Prosegue il [020](020-leggio.md) mantenendo le interfacce del copione.

## Criteri

- [x] Piede con quattro tamponi, calotta, serraggio laterale e scala sul tubo.
- [x] Perno e freno, due boccole mobili e piastre fissate al noce.
- [x] Appoggio in cuoio cucito, battuta, luce, segnariga e matita HB.
- [x] Due fogli mobili, due cartelle, dieci copie di scorta, linguette e pinze a molla.
- [x] Render di Blender con le battute delle due scene, senza fissarle nella mappa di gioco.

## Contratti usati

Origini comuni nel piede, perno a 113 cm, inclinazione iniziale 42°.
Asse delle pagine a 12,4 e 6,18 cm nel riferimento inclinato. Fronte a
5,63 cm e riserva a 5,54 cm nell'area di stampa. Restano invariati
`FVoxLectern`, la stanza e i volumi di collisione.

| Modello | Triangoli | UCX |
|---|---:|---:|
| `SM_BaseLeggio` | 62.158 | 4 |
| `SM_SteloLeggio` | 41.616 | 2 |
| `SM_Leggio` | 97.200 | 7 |
| `SM_Fogli` | 35.660 | 2 |

## Domande

- Per Claude, nella revisione aggiornare i contratti per le serie
  `T_Officina_*` e `T_PelleLeggio_*` da 1024 × 1024, `T_NoceLeggio_*` da
  2048 × 1536 e `T_Copione_*` da 4096 × 3072. Le due facciate usano
  rispettivamente la metà sinistra e destra della stessa mappa.
  Gli slot con i valori di partenza sono in `Tools/materiali.py`,
  funzione `lectern`. Il diffusore mantiene `MI_Opale`.

## Consegna

Ramo locale `astra/047-leggio` sopra `astra/046-tappeto`. I moduli comuni
sono in `Modelli/leggio.py`, `fascicolo.py`, `banco_ottico.py` e
`stampa_copione.py`. La stampa usa Python con Pillow, NumPy e i caratteri
di Windows Arial, Consolas e Segoe Print. Per esportare modelli e finiture

```powershell
foreach ($nome in 'BaseLeggio','SteloLeggio','Leggio','Fogli') {
    blender -b --factory-startup --python-exit-code 1 --python "Modelli/Stanze/SM_$nome.py" -- --esporta Saved/047/Modello
}
```

La scena locale `Saved/047/leggio.blend` contiene i perni
`Inclinazione` e `Voltapagina` e le due stampe di esempio. Le viste sono
in `Saved/047/galleria.html`. La composizione dei sei arredi è in
`Saved/047/insieme.blend`. Questa posa riguarda solo le fotografie, senza
cambiare il piazzamento della stanza. Importazione e prove in gioco
rimandate su indicazione dell'utente.
