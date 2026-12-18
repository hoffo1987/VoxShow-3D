# 056 Libreria della regia

Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa

Ricostruire la libreria della stanza, dal basamento al bordo dell'ultimo
ripiano, insieme ai copioni e alle custodie dei nastri.
[Brief e riferimenti reali](../docs/arte/archivio.md).

## Criteri

- [x] Noce canaletto con vena orientata, spalle modanate e ripiani con
  staffe, diffusori opalini e indici di livello.
- [x] Ante a doghe, cerniere, griglie, tiranti, zoccolo e piedini.
- [x] Diciotto volumi, due quaderni a spirale, dieci raccoglitori con
  foro passante, separatori e leva, due scatole e undici custodie.
- [x] Due copertine illustrate originali per *Il traghetto* e *La voce*.
- [x] Sei fermi in sughero nei tre punti di appoggio del modello 057.
- [x] Esportazione e presentazione del mobile e dei suoi contenuti in Blender.

## Contratti usati

| Modello | Triangoli senza UCX | Collisioni | Materiali |
|---|---:|---:|---:|
| SM_Archivio | 249.248 | 12 | 16 |

Ingombro complessivo di 138,13 × 42,56 × 192,50 cm con i tiranti.
L'origine rimane sul pavimento. Le quote dei quattro ripiani sono
44,5, 81,5, 118,5 e 155,5 cm. Le dodici collisioni semplici rimangono
quelle del modello precedente. La scena di presentazione separa i gruppi
di oggetti per consentire di osservarli anche da soli.

I libri, i raccoglitori, le custodie, le scatole, i quaderni e i fermi
rimangono nel singolo FBX del mobile. Le tre bobine mobili sono istanze
distinte di `SM_Bobina` del compito 057. In Blender si trovano a
Y −8,5 cm, alle ascisse 25, −39 e −20 cm, a 1 mm dai rispettivi ripiani.
Il cambio di segno su Y segue la convenzione di esportazione della scena.

## Domande

- Per Claude, nella revisione riportare nei contratti le serie
  `Catalogo`, `TelaArchivio` e `Sughero` e i relativi slot. Le altre
  finiture riusano `Officina` e `Canaletto`.

## Consegna

Ramo locale `astra/056-archivio`, a partire dal 054. Per rigenerare il
modello e le quindici mappe, dalla radice con Blender e il Python di
sistema con Pillow e NumPy

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Archivio.py -- --esporta Saved/056/Modello
```

Gli scatti Cycles si aprono in `Saved/056/galleria.blend`. La scena
con le tre bobine e le mappe incorporate si apre in
`Saved/056/archivio.blend`. Nessun asset binario della mappa modificato.
Importazione in Unreal e prove in gioco rimandate su richiesta dell'utente.

### Integrazione negli otto studi

Il 18 dicembre l’utente ha chiesto di usare gli arredi nuovi in tutta la casa.
Importazione, materiali e prove in Unreal sono nel [057 degli studi](057-otto-studi.md).
La [galleria](../docs/arte/modelli/index.html#arredi) mostra il modello in regia.
