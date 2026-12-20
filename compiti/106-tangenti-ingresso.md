# 106 · Correzione delle basi tangenti del foyer

**Inventario numerato e totali prima della costruzione. Una voce alla volta, foto e brief prima di modellare. Sempre Blender MCP, anche per le varianti, qualità da primo piano per tutte le parti. Prove UE e in partita a foyer completo solo su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/106-tangenti-ingresso` da `aaa7879`

## Domande

Nessuna. L’utente autorizza la correzione in parallelo dei 13 casi del [105](105-collaudo-ingresso.md), poi i test UE, la partita e le nuove foto.

## Ripartizione

Restano validi i brief fotografici e le forme dei 21 modelli dell’[inventario](../docs/arte/inventario-ingresso.md). Correggere solo le basi tangenti generate all’importazione UE. Nessuna rimodellazione, nessun cambio di UV o di normali. Lavorare per singolo modello, con lo stesso metodo riproducibile di correzione all’importazione.

- Astra principale segue banco, tavolino, portone, battente, seminato, nuvola e plafoniera. Realizza il passaggio editor e il controllo in UE 5.9, gestisce i soli blocchi LFS necessari, esegue le prove e fotografa il risultato.
- La sottosessione di Astra segue i sei rilievi SM_Tramonto, SM_Accordo, SM_Partitura, SM_VoxShow, SM_Caffe e SM_Pellicola. Leggere AGENTS e i documenti iniziali in ordine. Realizzare la funzione geometrica di correzione riutilizzabile per questi e gli altri modelli, in `Source/VoxShow/Private/VoxEntranceBasis.h` (solo questo header, funzioni inline, niente UHT). Interfaccia esatta `namespace VoxEntranceBasis { inline bool Repair(const FVector3f& Normal, const FVector3f& Edge1, const FVector3f& Edge2, const FVector2f& DeltaUV1, const FVector2f& DeltaUV2, FVector3f& Tangent, float& Sign); }`. Restituire true solo se corretto. Normal valida, non va modificata. Lasciare intatte le basi Mikk valide e ortogonali. Rilevare anche il caso tangente collineare alla normale, segno assente o non finito. Per un angolo difettoso privilegiare derivata UV proiettata e orientata con V ove stabile, altrimenti bordo più lungo proiettato e infine asse sicuro. Preservare il segno valido quando V non è affidabile, evitare NaN e valori degeneri anche a scale piccole. Preparare una prova della funzione su casi rappresentativi senza avviare UE né compilare, in `Source/VoxShow/Private/VoxEntranceBasisTest.cpp` protetta da WITH_DEV_AUTOMATION_TESTS e WITH_EDITOR. Scrivere riscontro in `Saved/106/riscontro.md`, includendo per i sei modelli note sulle UV reali dai sorgenti e i conteggi del 105. L’integrazione in UE e l’ispezione Blender MCP degli FBX di tutti i modelli restano alla principale, nessun altro file o avvio di programmi, git, UE o Blender nella sottosessione. Coordinarsi esclusivamente tramite file.

## Metodo

Il riferimento è il [controllo 105](105-collaudo-ingresso.md). Su 13 delle 21 riserve trovava
291 tangenti e 323 binormali non valide. La soglia resta 0,0001.

1. In Blender tramite il server MCP collegato, esaminare per ogni voce una copia temporanea dei dati
   triangolati con lo stesso numero di triangoli della sorgente del 104. I 13 controlli hanno lasciato
   intatte le 201 scene aperte. Non sono emerse UV non finite. Su banco, marchio, portone e anta
   esistono anche triangoli di area UV nulla. Il solo conteggio di questi triangoli non individua
   tutti gli errori degli assi. Dati locali in `Saved/106/blender.json`.
2. [Il passaggio dell’editor](../Source/VoxShow/Private/VoxEntranceTangents.cpp) calcola MikkTSpace
   sulla copia dei dati di importazione e verifica ogni angolo con la normale originale.
   [La funzione di correzione](../Source/VoxShow/Private/VoxEntranceBasis.h) mantiene le basi valide.
   Dove manca la direzione o la tangente non è ortogonale, proietta la derivata U sul piano tangente.
   Se questa non è affidabile, usa la proiezione più lunga dei tre lati o, come ultima risorsa,
   un asse ortogonale alla normale. La direzione V, quando è utilizzabile, determina il verso
   della binormale. Questo conserva anche l’orientamento sulle parti specchiate.
3. Scrivere solo le tangenti e i segni sulle istanze di vertice. Conservare normali, UV, posizioni,
   indici e gruppi di materiali. Disattivare il ricalcolo successivo delle sole tangenti e ricostruire
   le mesh con Nanite, tangenti esplicite e riserva integrale. [L’importatore](../Tools/modelli.py)
   applica il passaggio anche alle ricostruzioni future delle 13 voci.
4. Prima di ogni salvataggio, confrontare con il 104 triangoli, minimi e massimi, collisioni e
   assegnazioni di materiali. Verificare anche la riserva con Geometry Script. Copie di sicurezza in
   `Saved/106/precedenti`, con blocchi Git LFS per i soli 13 pacchetti interessati.

Il numero di angoli corretti prima che Unreal unisca i vertici tiene conto anche dell’ortogonalità.
Il conteggio iniziale riguarda i vettori nulli o non finiti delle riserve già costruite.

## Correzioni prima del salvataggio

| Modello | Tangenti errate nel 105 | Binormali errate nel 105 | Angoli corretti alla costruzione |
|---|---:|---:|---:|
| `SM_BancoIngresso` | 34 | 34 | 1618 |
| `SM_TavoloLettura` | 2 | 2 | 2 |
| `SM_Tramonto` | 92 | 92 | 92 |
| `SM_Accordo` | 2 | 2 | 2 |
| `SM_Partitura` | 2 | 2 | 2 |
| `SM_VoxShow` | 5 | 5 | 53 |
| `SM_Caffe` | 41 | 41 | 43 |
| `SM_Pellicola` | 52 | 52 | 56 |
| `SM_Portone` | 9 | 33 | 4386 |
| `SM_AntaIngresso` | 19 | 27 | 3106 |
| `SM_Seminato` | 2 | 2 | 8 |
| `SM_NuvolaIngresso` | 3 | 3 | 3 |
| `SM_Plafone` | 28 | 28 | 28 |
| **Totale** | **291** | **323** | **9.399** |

## Rilettura in un processo UE separato

[Il controllo delle superfici](../Tools/prova_superfici_ingresso.py) ricarica tutti e 21 i pacchetti
e confronta i dati con il 104. Per i tredici modelli corretti legge anche i due assi tangenti degli
originali. Risultato in `Saved/106/superfici.json`.

| Livello | Normali | Tangenti | Binormali | Vettori non validi |
|---|---:|---:|---:|---:|
| Dati di importazione, normali delle 21 mesh e assi delle 13 corrette | 4.490.188 | 2.503.467 | 2.460.738 | 0 |
| Riserve delle 21 mesh | 4.864.357 | 4.864.357 | 4.864.357 | 0 |

Il totale dei triangoli resta di 4.163.972, gli slot sono 168. I dati dei 13 pacchetti differiscono
dalla prima versione dove atteso. Gli altri otto file conservano le impronte del 104.
I 13 blocchi LFS sono stati rilasciati. Gli esiti per singolo modello e le nuove impronte
rimangono in `Saved/106`.

## Test

- Compilazione `VoxShowEditor Development` riuscita con `Tools/build.ps1 -SenzaMappa -SenzaModelli -AzioniParallele 2`.
- Importatore, 20 prove superate su 20 con `python -B Tools/prova_modelli.py`.
- `Tools/test.ps1 -SenzaBuild` ha superato le prove della pianta e del bivio e 73 test automatici
  su 73 in 37 secondi. Nessun test saltato. Il nuovo [test delle basi](../Source/VoxShow/Private/VoxEntranceBasisTest.cpp)
  copre fra l’altro UV specchiate e collassate, valori non finiti, dettagli molto piccoli e conservazione delle basi valide.
  Nel rapporto `Saved/106/test-finale.txt` restano i due avvisi già presenti nel 105 sulle prove video.

- In partita singola su `L_Casa` con `Tools/foto.ps1 -Casa -Profilo Epic -SenzaBuild`, 19 scatti a 1920 × 1080. Nelle due viste del foyer, senza limite, 70,9 fps verso le ali e 48,2 fps verso il portone. Sono misure locali per inquadratura.
- `Tools/demo.ps1 -Verifica -Ingresso -Profilo Epic` ha completato il percorso fra portone, sala e bivio nei due sensi. La visita ha acquisito 48 immagini. Le due foto della partita e le 48 della visita sono raccolte in `Saved/106/Foyer/index.html`. La foto della partita evidenzia un problema di raccordo fra la fascia sopra l’arco e le cornici laterali. Lo affrontiamo nel 107.
