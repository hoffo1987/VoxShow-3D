# 081 · Le piante in partita

Di Astra · M1 · ramo locale `astra/081-foto-verde` da `284b1e9`

## Domande
Nessuna. L'utente chiede una prova direttamente in gioco e schermate delle nuove disposizioni.

## Prova
Aprire la mappa di gioco in partita singola. Verificare tutte e cinque le pose negli otto studi e mostrare anche le piante fuori campo nelle viste di insieme. Inquadrature di prova senza luci aggiuntive, correzioni di colore o modifiche agli arredi. I modelli del 080 rimangono invariati.

## Riproduzione

La prima serie usa il comando della casa già esistente. La seconda aggiunge a `Vox.FotoCasa` la modalità `verde`, disponibile nelle build di sviluppo. Le due serie usano la partita locale sulla mappa `L_Casa`, con il personaggio nascosto durante gli scatti. Ogni sessione controlla i vasi prima di posizionare le camere.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/foto.ps1 -Casa -Profilo Epic -Risoluzione 2560x1440
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/foto.ps1 -Verde -Profilo Epic -Risoluzione 2560x1440 -SenzaBuild
```

Le viste del salotto, dei pannelli, della vetrata e del banco si ripetono in tutti gli studi. Si aggiunge la vista del rack negli studi 02, 03, 05 e 08, dove il quinto vaso è in regia. Gli studi 01 e 05 mostrano anche la sala vista dalla regia e in direzione dell'ingresso.

## Consegna

Profilo Epic a 2560 × 1440. Entrambe le prove in partita hanno trovato gli otto studi con cinque piante ciascuno e verificato i 104 agganci. La ripresa della casa ha prodotto 19 scatti, 12 dei quali negli studi. La modalità verde ha prodotto 40 scatti su 40, verificati da `Tools/foto.ps1`. I due archivi in `Saved/081` raccolgono le stesse 52 viste degli studi ordinate per stanza, in PNG originale e in JPG. Verificate dimensioni, unicità e integrità degli archivi.

Le chiome accanto alle lampade risultano leggibili. In alcune viste dei pannelli il fogliame scuro del Ficus si confonde con il fondo. L'illuminazione della partita è rimasta quella del 080. Nessuna prova di rete in questa sessione.
