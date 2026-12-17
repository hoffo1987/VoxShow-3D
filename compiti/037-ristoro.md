# 037 · Sala ristoro

Astra, su richiesta dell'utente del 17 dicembre. Ramo `astra/037-ristoro` in continuità con il 036.
Integrato con il cinema e le luci nel [039](039-integrazione-ambienti.md).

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
- L'ultima revisione del bar comprende undici bottiglie, di cui due sifoni, con dosatori e chiusure diverse,
  quattro miscele, biscottiere e stoviglie. Nel distributore ci sono 25 bottiglie e sul
  vassoio altre due con i bicchieri e la frutta. Le etichette sono ritagli di carta curvata
  con coordinate UV proprie e due fogli tipografici dedicati. Per il vetro delle bottiglie
  un materiale opaco compatibile con Nanite simula il riflesso sul bordo.
- La macchina a tre gruppi ha manometri, leve e portafiltri. Completano il servizio macinino,
  chicchi tostati, spremiagrumi, agrumi, tazzine, cantucci, cornetti sfogliati e maritozzi.
  Le crostatine sono guarnite singolarmente. La torta ha una fetta già tagliata.
- La parete delle strelitzie ha tre archi a ventaglio. Le nervature delle foglie seguono
  il picciolo e la lamina. Sette campane opaline sovrastano il divano, la poltrona con
  poggiapiedi e la seduta con plaid. Sul tavolino ci sono una colazione per due, un quaderno
  e un registratore. Il mobile dello stereo ospita il ricevitore, la radio a scala analogica,
  il giradischi e le cuffie.
  Anche il calcio balilla ha nuove porte, impugnature, giocatori e segnapunti.
- Colori, scala della trama e proprietà delle superfici sono in `VoxLoungeFinishes.inl`.
  La stessa tabella vale per Unreal e per la raccolta Blender. Le 24 finiture del 037
  hanno 72 mappe generate da `Tools/finiture_ristoro.py`. Breccia e listoni usano 2048 × 2048 pixel.
  Le altre superfici, compresi i due fogli delle etichette, usano 1024 × 1024 pixel.
  I materiali di ingresso e corridoi restano invariati.
- La spia 01 del televisore usa lo stesso materiale dinamico del segnale di registrazione dello studio 01.
  I canali 02–08 rimangono a riposo nella prova locale. Nessun dato di presenza simulato.
  L'orologio, il calcio balilla, i dischi e il servizio del bar sono scenografia. Non è stato aggiunto audio.
- `VoxLounge.cpp` monta i modelli, assegna le finiture e colloca luci e volumi di collisione.
  `VoxWingCheck.cpp` verifica il passaggio parallelo di due capsule oltre la soglia e
  le diramazioni per bibite, banco, salotto e gioco.

### Riproduzione

Si parte dalla prova del 036 con i relativi materiali, modelli e mappa pronti. Sono necessari NumPy e Pillow nel Python di sistema
e i caratteri di Windows Arial, Georgia e Franklin Gothic Medium. In PowerShell, con il PC libero,
`prepara_bivio.ps1` blocca, importa e sblocca i soli binari selezionati.

```powershell
.\Tools\prepara_bivio.ps1 -SoloFinitureRistoro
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
Lo script scrive `Saved/Ristoro-VoxShow-037-04.blend` e si ferma se il file esiste già.
La conversione delle coordinate dal gioco a Blender inverte Y. La scala di lavoro è in metri.

### Verifiche del 17 dicembre

- Modelli controllati con Blender MCP. Scena di lavoro salvata e riaperta con 19 mesh uniche,
  1.349.656 triangoli, 72 mappe incorporate e 20 camere. Verificate chiusura, orientamento e
  coordinate UV delle doghe di rovere. Il totale dei triangoli esportati coincide con il
  totale del file di lavoro. Controllato lo spazio per la coppetta dei chicchi tra mobile e macinino.
- Importazione Nanite con blocchi LFS dei modelli e delle finiture del ristoro, poi sblocco.
  Nessuna modifica al livello o ai materiali condivisi. Build di editor e gioco Development riuscita.
- Superati i 21 controlli di `prova_bivio.py` e i 51 test di `test.ps1 -SenzaBuild`.
  Due avvisi nei casi di conversione interrotta e video mancante. Restano nel registro i 14
  «Condition failed» durante l'avvio dell'editor già documentati nel 034.
- Cinquantaquattro viste del ristoro a 1920 × 1080 in entrambe le configurazioni, oltre alle due viste iniziali.
  Nella resa leggera senza Lumen e Nanite si conservano le ombre delle due luci principali.
  Nella sessione leggera la porta 8000 era occupata e il server MCP non è partito. Le foto e i controlli
  di percorso sono riusciti. Il server è tornato disponibile nelle due esecuzioni successive.
  Prove sul PC di sviluppo. Multiplayer e prestazioni su altre macchine restano da verificare.
- Ripresa di 864 fotogrammi a 24 fotogrammi al secondo, da diciotto punti di vista.
  La versione per telefono si trova in `Saved/Foto/Telefono/Ristoro-037-04.mp4` e quella a piena
  risoluzione in `Saved/Ristoro-037-04.mp4`. Immagini e file Blender rimangono sul PC.
