# 024 Arredi della sala e della regia

Di: Astra · Stato: integrato in `main` · Tappa: M1

## Cosa

Rifinire divano, banco, mixer, rack, vetro, illuminazione e trattamento acustico alle distanze di lettura.

## Criteri

- [x] Impunture, pieghe e imbottitura riconoscibili da vicino.
- [x] Vena e pori del legno in scala. Guarnizioni continue e feltro in tensione.
- [x] Dettagli della regia e delle lampade senza occupare i passaggi.
- [x] Confronto di dieci viste nei due profili e controlli degli oggetti mobili.

## Contratti usati

Geometria in centimetri, stile del 014 e del 023, materiali locali. La mappa e i materiali condivisi restano invariati.

## Domande

Nessuna.

## Consegna

Ramo `astra/024-arredi`.

Prova locale a 1920 × 1080 dalla stessa posizione prima e dopo l'importazione degli arredi.

Otto modelli importati da Blender 5.3.1 in Unreal 5.9, 61 slot assegnati su 61,
Nanite attivo con la geometria di riserva completa per il profilo leggero.
Sui cuscini un filo ocra segue le curvature della fascia e affonda nella stoffa.
Le pieghe si raccolgono verso le impunture. Il divano ha 78.324 triangoli e
le stesse sette collisioni della versione precedente.

Le istanze locali del legno variano la posizione dei nodi e correggono la scala
dei pori sugli assorbitori allungati. Fra i listelli sporge il feltro. Il vetro
di regia da 14 mm riceve un profilo di gomma sulle due facce e un bordo colorato.
Nastro su tre canali del mixer, presa 13 distinta sul rack, due matite fissate
sul banco. Il cavo della piantana termina allo zoccolo. I faretti hanno due
lamelle antiriflesso. Minuteria e filo della lampada sono statici.

Confrontati i dieci punti di vista prima e dopo nei due profili a luce invariata
con `-Verifica -ControllaArredi`. La strelitzia copre parte dell'ultima vista del
rovere. La boiserie si vede anche a fianco del paralume. Nella resa leggera le
impunture rimangono riconoscibili e le ombre sotto il divano sono più nette.

Tempi reali alla vista 6, i5-14400F, RX 9060 XT, RAM 16 GB. Mediana / p95 in
millisecondi per 180 campioni a 1920 × 1080 con `-Verifica -SoloMicrofono`.
Confronto con il 023 sullo stesso PC, senza isolare il carico degli altri programmi.

| Profilo e versione | Gioco | Rendering | GPU | Intervallo |
|---|---:|---:|---:|---:|
| Alto 023 | 1,92 / 2,29 | 16,75 / 17,73 | 15,46 / 15,63 | 16,78 / 17,73 |
| Alto 024 | 1,93 / 2,56 | 16,91 / 18,39 | 15,63 / 16,05 | 16,88 / 18,58 |
| Leggero 023 | 2,09 / 3,26 | 9,80 / 11,03 | 8,78 / 9,24 | 9,82 / 11,04 |
| Leggero 024 | 1,57 / 1,85 | 10,01 / 10,60 | 9,04 / 9,20 | 10,00 / 10,65 |

Il giro completo ha superato i controlli in entrambi i profili, con 53 foto
per profilo, tenda reversibile, voce sintetica, foglie e 19 oggetti mobili.

Build Development di editor e gioco riuscite. Superati 27 test VoxShow e 64 controlli
della pianta. Restano le 14 righe «Condition failed» all'avvio dei test, già note nel 014.
