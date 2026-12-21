# 045 Tavolino dello studio

Di Astra · Consegnato in locale · M1 · 17 dicembre 2026

## Cosa

Quarto oggetto della rifinitura chiesta dall'utente, davanti al divano nella
stanza di registrazione. Comprende tutti e sei gli oggetti mobili sul piano.
[Brief, riferimenti fotografici e criteri](../docs/arte/tavolino.md).

## Criteri

- [x] Piano ovale a libro, intarsi, disco sotto la tazza, profilo tornito, viti, puntali e feltro.
- [x] Rivista illustrata e libro rilegato in tela con costa, quarte, tagli delle pagine e finiture diverse.
- [x] Tazza e piattino coordinati, anse e orli rifiniti, decorazioni sul fondo, piede e timbro.
- [x] Due istanze indipendenti di frollino con bordo a stampo e schegge di cioccolato.
- [x] Render in Blender del mobile e dei particolari, oltre all'insieme dei quattro modelli.

## Contratti usati

Origini, nomi, misure e numero di collisioni in `Modelli/Stanze`.
Il disco fa parte del tavolino. Le due copie del biscotto condividono la geometria.
La posa fotografica segue le coordinate relative dei sei oggetti con le altezze
di appoggio a riposo. Restano invariati posizionamento e fisica del gioco.

| Modello | Triangoli per copia | UCX per copia |
|---|---:|---:|
| `SM_Tavolino` | 85.034 | 5 |
| `SM_Rivista` | 12.644 | 1 |
| `SM_Libro` | 27.600 | 1 |
| `SM_Tazza` | 36.206 | 2 |
| `SM_Piattino` | 21.564 | 1 |
| `SM_Frollino` | 19.626 | 1 |

## Domande

- Per Claude, nella revisione aggiornare i contratti per le mappe `T_Radica_*`
  a 2048 × 2048, `T_Frolla_*` a 1024 × 2048 e le due serie di stampa
  `T_Rivista_*`, `T_Libro_*` a 4096 × 2048. Il verde di `T_Libro_Ruvido`
  contiene la maschera metallica della lamina. Gli slot e i colori di carta
  e smalti sono definiti in `Tools/materiali.py` nella funzione `tabletop`.

## Consegna

Ramo locale `astra/045-tavolino` sopra `astra/044-divano`.
I moduli `ebanisteria.py`, `ceramica.py`, `frolla.py`, `legatoria.py` ed
`edizioni.py` stanno in `Modelli`. Le stampe richiedono il Python di sistema
con NumPy e Pillow e i caratteri di Windows Arial, Georgia, Impact e Times New
Roman. Per esportare modelli e mappe dalla radice

```powershell
foreach ($nome in 'Tavolino','Libro','Rivista','Tazza','Piattino','Frollino') {
    blender -b --factory-startup --python-exit-code 1 --python "Modelli/Stanze/SM_$nome.py" -- --esporta Saved/045/Modello
}
```

La scena locale `Saved/045/tavolino.blend` contiene le dodici mappe del
tavolino e dei suoi oggetti. La galleria locale `Saved/045/galleria.html`
comprende anche la composizione con i modelli 042, 043 e 044.
Importazione e prove in gioco rimandate su indicazione dell'utente.
