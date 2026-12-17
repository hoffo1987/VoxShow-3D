# 039 Integrazione degli ambienti

Astra · 17 dicembre 2026 · Ramo `astra/039-integrazione-ambienti` · [Integrazione #38](https://github.com/hoffo1987/VoxShow-3D/pull/38)

## Obiettivo

Riunire su `main` il lavoro di quattro rami, con un percorso continuo dalla porta
d'ingresso a entrambi i fondi delle ali. Prima dell'integrazione il ristoro era
visitabile in `L_Bivio`, il cinema da 280 posti e la cabina in `L_Casa`.

## Domande

Nessuna aperta per l'integrazione. Il passaggio della pianta della partita in rete
alle due ali resta una decisione distinta, come descritto nella decisione 25.

## Avvio

Con il livello già pronto aprire [Prova-Corridoi.cmd](../Prova-Corridoi.cmd).
Per la resa leggera usare `Prova-Corridoi.cmd -Leggera`.
Per partire accanto alla macchina da proiezione o direttamente in platea usare
`Prova-Corridoi.cmd -Cabina` o `Prova-Corridoi.cmd -Cinema`.
Il primo avvio può richiedere tempo per la preparazione delle geometrie Nanite e del film.

Su una nuova copia preparare prima la [base della casa, del cinema e della cabina](../README.md)
con editor e gioco compilati e con i rispettivi blocchi LFS.
A Unreal chiuso, con NumPy e Pillow nel Python di sistema e Blender disponibile,
eseguire `Tools\prepara_bivio.ps1`. Lo script gestisce i blocchi di livello, arredi,
materiali e texture delle ali. Per chi aveva già preparato tutti i modelli e le finiture
del 035, 036 e 037, basta ricompilare e aggiornare la sola mappa locale con
`Tools\prepara_bivio.ps1 -SoloLivello`.

## Consegna

- La base della partita è `e8273a3`. La pianta `Data/pianta.json`, le porte di rete
  e la mappa condivisa rimangono invariate.
- Il 035 ([#34](https://github.com/hoffo1987/VoxShow-3D/pull/34), `b959a3d`) e il 038
  ([#37](https://github.com/hoffo1987/VoxShow-3D/pull/37), `7d9a009`) forniscono la cabina,
  il cinema, il film e i profili di luce. Il centro della cabina determina lo spostamento
  della platea, delle poltrone e dello schermo.
- Il 036 ([#33](https://github.com/hoffo1987/VoxShow-3D/pull/33), `fb15a4c`) e il 037
  ([#36](https://github.com/hoffo1987/VoxShow-3D/pull/36), `01c8674`) forniscono
  ingresso, ali, nicchie e ristoro. La cinepresa a manovella è costruita da
  `Modelli/Ali/cinepresa_storica.py` nel fregio Notte. Il proiettore da 35 mm è in cabina.
- Dalla precedente prova locale di raccordo provengono il volume acustico della platea
  e il controllo della visita. Nella nuova pianta il centro della cabina al pavimento
  è a (4020, 460, 0) cm. Lo schermo è a (1300, 460, −448) cm. Il volume comprende
  le corsie laterali, la ribalta e la scala.
- Il bivio mantiene le luci dedicate della sala ristoro, della cabina e dello studio 01.
  I sette studi aggiuntivi usano quattordici pannelli. La pianta lineare conserva i propri
  conteggi. La preparazione del film copre anche la visita che parte dal foyer.
- Nella copia di sviluppo sono stati aggiunti, con verifica delle impronte e blocchi LFS,
  68 modelli, 41 materiali, 123 texture e la mappa. Il livello è stato rigenerato dopo
  l'aggiornamento dell'acustica. I file generati restano locali.

## Verifiche

- Editor e gioco Development compilati con `Tools\build.ps1 -Gioco -AzioniParallele 3 -SenzaMappa -SenzaModelli`.
- Superati 64 controlli della pianta, 21 del bivio e 5 dell'importatore. Il controllo
  del livello in Unreal ha riportato zero errori e zero avvisi.
- `Tools\demo.ps1 -Verifica -Bivio -ControllaCasa` e la variante `-Leggera`
  hanno completato entrambe la visita. Per ciascuna resa sono state controllate
  102 immagini a 1920 × 1080. I registri riportano dodici varchi nei due sensi,
  otto ingressi con prova di chiave e riapertura, seduta laterale, film a schermo
  intero e ritorno alla stessa inquadratura, ribalta e risalita al foyer.
- `Tools\demo.ps1 -Verifica -Bivio -Cinema` ha verificato seduta, attraversamento
  della platea, luci, passaggio al film, pausa, ripresa e guida.
- `Tools\demo.ps1 -Verifica -Bivio -Cabina` ha verificato strumenti, ritorno video,
  allineamento delle bobine, avvio e arresto del proiettore. I controlli dedicati di cinema
  e cabina hanno prodotto 48 immagini ciascuno.
- `Tools\test.ps1 -SenzaBuild` ha superato 51 test su 51. I due avvisi delle prove
  video e i 14 «Condition failed» durante l'avvio dell'editor sono già descritti nel 034.
- Le visite sono locali, senza audio e senza Steam. La prova in rete su due PC resta separata.
