# 105 · Collaudo del foyer e fotografie in Unreal

**Inventario numerato e totali prima della costruzione. Una voce alla volta, foto e brief prima di modellare. Sempre Blender MCP, anche per le varianti, qualità da primo piano per tutte le parti. Prove UE e in partita a foyer completo solo su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/105-collaudo-ingresso` da `d0f02bb`

## Domande

Nessuna. L’utente autorizza il collaudo dopo il [104](104-integrazione-ingresso.md) e chiede le fotografie in engine.

## Obiettivi

Eseguire la suite VoxShow, leggere in Unreal la geometria salvata, verificare l’ingresso e fotografare il risultato nel gioco con il suo profilo grafico. Non modificare la mappa, gli asset o le scene Blender.

## Riscontro in parallelo per la sottosessione di Astra

Leggere AGENTS e i documenti iniziali in ordine. Solo lettura di sorgenti e script. Individuare le coperture e le lacune delle prove per ingresso, portone, luci e montaggio fra Tools/demo.ps1 -Verifica -Ingresso e Tools/foto.ps1 -Casa, inclusi eventuali vincoli che possono bloccare le foto delle versioni nuove o la prova in L_Casa. Proporre la soluzione minima se serve. Scrivere il solo riscontro in `Saved/105/riscontro.md`. Nessun altro file o comando di scrittura, git, UE, avvio di programmi, test o modellazione.

## Prove eseguite

- `Tools/build.ps1 -SenzaMappa -SenzaModelli -AzioniParallele 2` ha compilato il modulo dell’editor.
  `Tools/test.ps1 -SenzaBuild` ha eseguito le prove della pianta e del bivio e la suite VoxShow.
  Il primo giro ha superato 72 test su 72. I due avvisi dei test video riguardano la chiusura
  durante una conversione e la riapertura di un filmato di prova. I messaggi di avvio
  `Condition failed` del 104 precedono la suite. Il rapporto distingue gli esiti delle singole prove.
- `Tools/foto.ps1 -Casa -Profilo Epic -SenzaBuild` ha acquisito 19 immagini nell’effettiva partita
  singola su `L_Casa`, con controllo degli otto studi e dei 104 agganci. Le due viste del foyer
  sono in `Saved/Foto/Partita`. Su Radeon RX 9060 XT a 1920 × 1080 verso il bivio si misurano
  70,6 fps medi su 70 intervalli, mediana 14,21 ms e p95 14,93 ms. Verso il portone da vicino
  si scende a 48,4 fps medi su 60 intervalli, mediana 20,76 ms e p95 21,29 ms.
  Le misure sono riferite a due inquadrature fisse, con Blender aperto, su questo PC.
- `Tools/demo.ps1 -Verifica -Ingresso -Profilo Epic` percorre il foyer in `L_Bivio`, con limite
  a 60 fps. Il primo giro ha superato il percorso in entrambi i sensi. Il controllo finale del registro
  ha rilevato che il materiale condiviso `M_VoxFodera` dei cuscini degli studi non dichiarava
  l’uso Nanite. Aggiunto il flag in [materiali.py](../Tools/materiali.py) e sul solo pacchetto
  interessato, con copia di sicurezza, blocco e successivo sblocco LFS. Nessuna modifica alle 21 mesh.
  [VoxWingCheck.cpp](../Source/VoxShow/Private/Character/VoxWingCheck.cpp) aggiunge solo alla prova
  dell’ingresso una vista d’insieme dalla soglia e due angoli per ciascuna plafoniera.

## Controllo delle superfici salvate

[prova_superfici_ingresso.py](../Tools/prova_superfici_ingresso.py) gira in lettura con
`UnrealEditor-Cmd` e `-ExecutePythonScript`, `-nullrhi` e `-unattended`. Usa il controllo
per angolo del cinema. Risultati locali in `Saved/105/superfici.json`. Le 21 mesh hanno mantenuto
gli ingombri, i triangoli, i materiali e le collisioni del 104. Confermati i cinque asset del ficus
e le impostazioni di compressione e spazio colore delle tre texture.

Le 4.490.188 normali di sorgente e le 4.863.806 normali di riserva non presentano valori non validi.
**Il controllo separato delle tangenti resta aperto.** Con tolleranza 0,0001, su 4.863.806 valori per asse
nelle riserve si contano 291 tangenti e 323 binormali non valide. La misura riguarda i dati delle
mesh di riserva. Da sola non dimostra difetti visibili nelle immagini Nanite.

| Modello | Tangenti | Binormali |
|---|---:|---:|
| `SM_BancoIngresso` | 34 | 34 |
| `SM_TavoloLettura` | 2 | 2 |
| `SM_Tramonto` | 92 | 92 |
| `SM_Accordo` | 2 | 2 |
| `SM_Partitura` | 2 | 2 |
| `SM_VoxShow` | 5 | 5 |
| `SM_Caffe` | 41 | 41 |
| `SM_Pellicola` | 52 | 52 |
| `SM_Portone` | 9 | 33 |
| `SM_AntaIngresso` | 19 | 27 |
| `SM_Seminato` | 2 | 2 |
| `SM_NuvolaIngresso` | 3 | 3 |
| `SM_Plafone` | 28 | 28 |

Il confronto in memoria fra MikkTSpace e il calcolo alternativo su caffè, portone e banco
ha aumentato gli errori in tutti e tre i casi disattivando MikkTSpace. Le impostazioni originali
sono rimaste intatte. Per un intervento sui dati di origine occorre localizzare le facce interessate
e controllare le coordinate UV in Blender MCP, quindi ripetere l’esportazione e il controllo in UE.

## Risultato della visita dopo la correzione

Il secondo passaggio ha superato i controlli grafici e funzionali. Il registro conferma Nanite, Lumen,
riflessi e risoluzione al 100%, senza sostituzione del materiale della fodera. Il personaggio ha aperto
entrambe le ante, ha attraversato la soglia, è rientrato con richiusura e ha percorso il bivio in entrambi
i sensi. Le due foto radenti mostrano i bordi superiori delle plafoniere aderenti al soffitto.
Per le misure dei singoli appoggi vale il [103](103-plafone.md).

Le 48 immagini della visita e le due del foyer in partita sono raccolte in `Saved/105/Foyer/index.html`
e `Saved/105/VoxShow-foyer-UE.zip`. Tutti i PNG sono originali a 1920 × 1080 con profilo Epic.
Le 21 impronte SHA-256 dei pacchetti delle mesh coincidono con il 104 dopo le prove.
L’importatore ha superato anche i 20 test di `python -B Tools/prova_modelli.py`.

La ripetizione della suite sulla compilazione finale ha superato 72 prove su 72 in 42 s.
Il rapporto è in `Saved/105/test-finale.txt`. L’unica eccezione al piano iniziale di sola lettura
dei pacchetti è il flag di compatibilità della fodera richiesto dal controllo grafico.
