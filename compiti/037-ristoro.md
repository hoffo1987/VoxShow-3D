# 037 · Sala ristoro

Astra, su richiesta dell'utente del 17 dicembre. Ramo `astra/037-ristoro` in continuità con il 036.

## Obiettivo

Rifare la sala in fondo all'ala sinistra con arredi originali e materiali coerenti con lo studio e le ali.
Conservare il varco e l'acustica. Lavorare sulla prova locale `L_Bivio`, lasciando separati ingresso,
corridoi, studi e cinema.

## Domande

Nessuna aperta.

## Consegna

La prova locale usa il centro di `ristoro` in `L_Bivio`. Stessa soglia da 280 cm e stesso volume
acustico. Dal corridoio si vedono la penisola sulla sinistra, il salotto sulla destra e la TV sul fondo.
La pianta condivisa `L_Casa` conserva la versione precedente.

- In `Modelli/Ristoro` ci sono 19 modelli statici, ciascuno montato una sola volta.
  La fascia curva di graniglia, rovere e pietra segue lo stesso taglio sui due lati.
  Il tappeto ha campiture di lana separate. Dietro al divano c'è una quinta luminosa con piante.
- Il bar ha una macchina a tre gruppi, scorte, servizio, alzata per i dolci, banco curvo e due sgabelli.
  Al lato c'è il distributore di bibite. Sull'altro lato si trovano calcio balilla, divano ad arco,
  due sedute diverse, pouf e tavolino.
- La spia 01 del televisore usa lo stesso materiale dinamico del segnale di registrazione dello studio 01.
  I canali 02–08 rimangono a riposo nella prova locale. Nessun dato di presenza simulato.
  Il calcio balilla, i dischi e il servizio del bar sono scenografia. Non è stato aggiunto audio.
- `VoxLounge.cpp` monta i modelli, assegna le finiture e colloca luci e volumi di collisione.
  `VoxWingCheck.cpp` verifica il passaggio parallelo di due capsule oltre la soglia e
  le diramazioni per bibite, banco, salotto e gioco.

### Riproduzione

Si parte dalla prova del 036 con i relativi materiali, modelli e mappa pronti. In PowerShell, con il PC libero,
`prepara_bivio.ps1` blocca, importa e sblocca i soli binari selezionati.

```powershell
$pezzi = Get-ChildItem Modelli/Ristoro -Filter 'SM_*.py' | ForEach-Object BaseName
.\Tools\prepara_bivio.ps1 -SoloArredi -Modello $pezzi
.\Tools\build.ps1 -Gioco -AzioniParallele 3 -SenzaMappa -SenzaModelli
.\Tools\demo.ps1 -Verifica -Ristoro
.\Tools\demo.ps1 -Verifica -Ristoro -Leggera
.\Tools\demo.ps1 -Verifica -FilmRistoro
.\Tools\film_ali.ps1 -Ristoro
```

Per visitare la stanza usare `Tools/demo.ps1 -Bivio` e percorrere l'ala sinistra.
Per assemblare il file di lavoro, avviare Blender in un processo separato con `-b --factory-startup --python Modelli/Ristoro/raccolta.py`.
Lo script scrive `Saved/Ristoro-VoxShow-037-02.blend` e si ferma se il file esiste già.
La conversione delle coordinate dal gioco a Blender inverte Y. La scala di lavoro è in metri.

### Verifiche del 17 dicembre

- Modelli controllati con Blender MCP. Scena di lavoro salvata e riaperta con 19 mesh uniche,
  759.074 triangoli, 36 mappe incorporate e 12 camere. Verificate chiusura, orientamento e
  coordinate UV delle doghe di rovere.
- Importazione Nanite con blocchi LFS dei soli modelli interessati, poi sblocco.
  Nessuna modifica al livello o ai materiali condivisi. Build di editor e gioco Development riuscita.
- Superati i 19 controlli di `prova_bivio.py` e i 51 test di `test.ps1 -SenzaBuild`.
  Due avvisi nei casi di conversione interrotta e video mancante. Restano nel registro i 14
  «Condition failed» durante l'avvio dell'editor già documentati nel 034.
- Venti viste del ristoro a 1920 × 1080 in entrambe le configurazioni, oltre alle due viste iniziali.
  Nella resa leggera senza Lumen e Nanite il soffitto rimane più scuro e le ombre di contatto sono più deboli.
  Prove sul PC di sviluppo. Multiplayer e prestazioni su altre macchine restano da verificare.
- Ripresa di 624 fotogrammi a 24 fotogrammi al secondo, da tredici punti di vista.
  La versione per telefono si trova in `Saved/Foto/Telefono/Ristoro-037.mp4` e quella a piena
  risoluzione in `Saved/Ristoro-037.mp4`. Immagini e file Blender rimangono sul PC.
