# 019 Braccio regolabile del microfono

Di: Astra · Stato: integrato in `main` · Tappa: M1

## Cosa

Regolare la posizione del microfono in prima persona. Sostenere il peso con due
bielle articolate e una base fissa. Il flessibile dell'antipop si muove insieme
alla capsula. Il cavo audio passa nelle guide dietro i bracci.

## Criteri

- [x] F sulle bielle regola il braccio senza avviare la voce.
- [x] Altezza ed estensione rispettano i fermi. La base e la lunghezza dei bracci restano fisse.
- [x] Le collisioni seguono i pezzi. Il cavo conserva la sua lunghezza e passa nelle guide.
- [x] Dopo il rilascio, F sulla testata spostata permette ancora la prova di voce.
- [x] Backspace riporta il gruppo in posizione e annulla la presa.
- [x] Prova registrata nei due profili e test automatici.

## Contratti usati

Modelli 006, generazione 007, stanza 014, microfono e tulle del 018.
Regolazione limitata alla sala prove locale.

## Domande

Nessuna.

## Consegna

### Integrazione con `main`

Il test `VoxShow.Studio.Braccio` controlla la posa di riposo e 357 combinazioni
di quota ed estensione, comprese le estremità. Verifica lunghezza delle bielle e
del cavo con tolleranza di 0,01 cm sul percorso da 133,33 cm.
`VoxShow.Studio.LeggioEBraccio` prova anche i quattro finecorsa attraverso
i componenti che si muovono in gioco. Per il 025 usare `FVoxBoom::VoiceTarget()`.

### Prova sul ramo di sviluppo

Ramo `astra/019-braccio-microfono`, sopra la [PR 22](https://github.com/hoffo1987/VoxShow-3D/pull/22).

Il morsetto e il montante restano fermi sul piatto dell'asta. La rotazione del primo braccio
porta il gomito alla quota che consente all'avambraccio di raggiungere il polso. Il calcolo
usa l'intersezione di due circonferenze nel piano verticale. Rimane il gomito alto.
La posizione raggiunge il bersaglio con smorzamento critico. Il vincolo del polso mantiene la
capsula verticale. Ho raccordato anche la chiusura del cestello sopra le ultime file di filo.

La guaina ha tre anse. Il calcolo della freccia di ciascuna usa la lunghezza effettiva
della linea spezzata fra le guide. La superficie del filo segue le sezioni ortogonali
alla traiettoria. La lunghezza è vincolata. La guaina non urta gli oggetti in volo.

Il controllo geometrico a passi di 5 mm su tutte le combinazioni di estensione
e altezza ha coperto 1.353 pose. Il gomito rimane a 148,43–156,32 cm dal suolo.
La freccia dell'ansa più vicina al gomito varia fra 2,18 e 4,57 cm.

La mesh della testata ha 87.392 triangoli, il bilanciere 11.632, l'avambraccio
10.088 e il morsetto 7.164. Importati rispettivamente 4, 6, 5 e 6 volumi UCX.
Le due prove con `-FilmBraccio` registrano 126 fotogrammi a 30 fps a 1920 × 1080,
più le foto del comando di voce e del riordino per ciascun profilo. Le sonde
attraversano le collisioni delle bielle e della capsula in ogni posa.
I due fermi portano il centro della capsula a 164,5 e 144,5 cm dal pavimento.
La lunghezza del cavo rimane a 133,33 cm con tolleranza 0,01 cm.
F e il tasto destro bloccano la regolazione. F sulla testata avvia la voce
anche sul fermo basso. Backspace riporta i perni alle quote iniziali.

Sulla stessa vista 6 del 018 a 1920 × 1080 e sulla stessa macchina, le mediane dei
180 campioni prima della ripresa sono 2,16 ms sul thread di gioco, 16,26 sul rendering
e 15,07 sulla GPU. Nel profilo leggero sono 1,81 / 9,52 / 8,62 ms. La misura riguarda
la sala a braccio fermo. L'uscita a 30 fps del filmato è a passo fisso.

Build Development di editor e gioco riuscite. Superati 27 test VoxShow e 64 controlli
della pianta. Restano le 14 righe «Condition failed» all'avvio dei test, già note nel 014.
