# 010 La take: registrare una battuta a 48 kHz

Di: Claude · Stato: consegnato · Tappa: M1
Brief: «La serata», punto 5; «La stanza di doppiaggio» (ON AIR, analisi dell'attacco); «Voce e audio» («Un microfono,
due flussi»); decisione 22 (il VOIP arriva a 24 kHz, la take passa da un'altra strada)

## Cosa
Chi doppia registra la sua battuta nella stanza, come in VoxShow 2D (`src/renderer/app.js`, `recStart` e `recStop`;
`mic.js`; `analysis.js`, 0.9.6):
1. va ON AIR e aspetta che la sua stanza sia in silenzio (`UVoxVoiceSubsystem::IsQuietForTake`, compito 004);
2. la scena riparte un secondo prima della battuta (pre-roll) sullo schermo della stanza, senza la sua voce originale
   (le battute di chi doppia sono mute, compito 009);
3. il microfono registra a 48 kHz, fuori dalla chat vocale;
4. la registrazione si ferma da sola alla fine dell'originale più mezzo secondo (`REC_TAIL`), o prima, quando lo
   dice chi doppia;
5. la take si rifinisce come in 2D:
   - il pre-roll fino a 0,35 s prima della battuta si azzera (clic del tasto, respiri);
   - si tolgono i silenzi a inizio e fine, con le dissolvenze di 8 ms;
   - l'attacco della voce va dove attacca l'originale: stesso rilevatore (`voiceStart`), correzione fino a 0,75 s;
   - la take non supera la fine dell'originale più 0,25 s;
   - il picco si porta verso -1 dBFS, senza alzare più di 3 volte;
   - «Troppo forte» o «Troppo basso» se il microfono satura o è troppo piano;
6. la take si salva in WAV a 48 kHz e si può rifare: quella nuova prende il posto della vecchia.

Mandare la take all'host, i filtri voce, la riduzione del rumore e la loudness restano fuori (compito del rullo e M2).
Anche i comandi nella stanza (il leggio, il computer) vengono con il compito della stanza: qui c'è un comando di
console.

## Criteri (verificabili)
- [x] Il rilevatore dell'attacco in C++ dà gli stessi tempi di `analysis.js` sui cinque segnali di
  `test/onset-check.mjs` di VoxShow 2D (al fotogramma da 10 ms).
- [x] La rifinitura, su voci sintetiche: un silenzio non dà una take; una voce in ritardo di 0,3 s finisce sull'attacco
  dell'originale; una voce in ritardo di 1 s si sposta di 0,75 s; la take non supera l'originale più 0,25 s.
- [x] Nel gioco, con un microfono finto che ridice la battuta originale in ritardo, la take finisce entro 20 ms
  dall'attacco dell'originale, è un WAV a 48 kHz e il ritardo misurato è quello vero (±30 ms). Con ON AIR acceso
  durante la registrazione e spento dopo.
- [ ] Con il microfono vero, il comando registra una battuta da un pack vero e la take si riascolta nella scena.
- [x] Test automatici, `Tools/take.ps1` per la prova nel gioco.

## Contratti usati
- Pack (008), scena e schermo (009), ON AIR e silenzio per la take (004). Nuova voce «Take» in `CONTRATTI.md`.

## Domande
- Nessuna per ora.

## Consegna

Ramo `claude/010-take`, da `main`. Provato sul PC dell'utente il 16 dicembre 2026, con Unreal a turno con Astra.

**Cosa c'è**
- Il codice viene da VoxShow 2D (0.9.6), riga per riga dove si poteva, con gli stessi numeri:
  - `FVoxVoiceAnalysis` (`Take/VoxVoiceOnset.h`): `analyze`, `voiceOnset` e `voiceStart` di `analysis.js`, cioè volume e
    intonazione a fotogrammi da 10 ms (16 kHz), l'ancora intonata e la camminata all'indietro verso l'attacco vero.
    Manca la parte che serviva solo al punteggio (FFT, mel, MFCC). Anche `resampleLinear`;
  - `FVoxTake` (`Take/VoxTake.h`): `finalizeTake`, `trimSilence`, `fadeEdge` ed `encodeWav` di `mic.js`, più la
    parte di `recStop` di `app.js` che mette la take sull'originale (`refStarts`, ritardo, correzione fino a 0,75 s,
    taglio all'originale più 0,25 s, avvisi sul volume).
- `FVoxMic` (`Take/VoxMic.h`): il microfono di sistema dal plugin AudioCapture (WASAPI), mono, fuori dalla chat vocale.
  Stima quando è stato preso il primo campione dai blocchi che arrivano. C'è anche il microfono finto per le prove.
- `FVoxTakeRecording` (`Take/VoxTakeRecording.h`): la registrazione nel gioco, come `recStart` e `recStop`:
  - ON AIR e attesa di `IsQuietForTake` (al massimo 2 s);
  - la scena riparte sullo schermo un secondo prima della battuta;
  - si ferma da sola a fine originale più 0,5 s (o con `Stop`);
  - il tempo del microfono va su quello della scena con l'orologio dello schermo;
  - la rifinitura si fa in un altro thread.
  Il compito 012 del 004 («ON AIR legato alla registrazione») è dentro qui: il numero 012 torna libero.
- `FVoxPcm::LoadWav` legge anche i WAV mono (le take) e `FVoxAudio::Load` legge un WAV già a 48 kHz e 16 bit senza
  ffmpeg: la take entra nella scena (`FVoxSceneRequest::Takes`) senza passare dalla cache.
- `Vox.Take` e `Tools/take.ps1`: registra una battuta di un pack vero davanti a uno schermo, salva la take in
  `Saved/Take/<pack>/<battuta>.wav` e la riascolta nella scena. Di solito il microfono è finto: ridice la battuta
  originale con `-Ritardo` secondi di ritardo, messa dove la direbbe chi sente la scena (sull'orologio dello schermo),
  con un fondo a -60 dB e il clic del tasto nel pre-roll. Con `-Vero` registra il microfono vero e scrive in alto la
  battuta da dire.
- La sezione «Take» di `CONTRATTI.md`. Plugin `AudioCapture` scritto nel progetto (era già acceso da solo), modulo
  `AudioCaptureCore`.
- Nel compito 008, il video agli ospiti senza il pack diventa il compito 016 (l'011 è il personaggio di Astra, il 013 la sua sala prove, il 014 il suo studio).

**Misure**
- `VoxShow.Take.Attacco`: sui sei casi di `test/onset-check.mjs` i tempi sono quelli di VoxShow 2D al millisecondo
  (inizio, ancora, fotogrammi, fotogrammi intonati, intonazione tipica). I valori di riferimento li ho presi facendo
  girare `analysis.js` sugli stessi segnali.
- `VoxShow.Take.Rifinitura`, originale sintetico con l'attacco a 0,286 s:

| Caso | Ritardo misurato | Spostata di | Attacco della take | Dove deve stare |
|---|---|---|---|---|
| In ritardo di 0,3 s | +300 ms | +300 ms | 0,286 s | 0,286 s |
| In anticipo di 0,2 s | −200 ms | −200 ms | 0,286 s | 0,286 s |
| In ritardo di 1 s | +1000 ms | +750 ms | 0,536 s | 0,536 s |
| A tempo, microfono a 44,1 kHz | 0 ms | 0 ms | 0,286 s | 0,286 s |

  Inoltre: il clic del pre-roll sparisce, il picco va a 0,89, gli avvisi «Troppo basso» e «Troppo forte», il silenzio
  non dà una take, il WAV si rilegge uguale.
- `Tools/take.ps1` con un pack vero (battuta a 1,43 s, originale di 2,45 s), microfono finto, scena muta:

| Ritardo finto | Ritardo misurato | Spostata di | Attacco: scarto | Take |
|---|---|---|---|---|
| +0,3 s | +298 ms | +298 ms | 0 ms | 2,58 s |
| −0,2 s | −200 ms | −200 ms | −10 ms | 2,60 s |
| +1,0 s | +999 ms | +750 ms | −9 ms | 2,12 s |

  Il pre-roll misurato sull'orologio è 1,05–1,08 s: il secondo di pre-roll più il ritardo della scena (43 ms) e il
  tempo che l'audio ci mette a partire. ON AIR acceso durante, spento dopo; il silenzio è arrivato in 0,10 s. Nel
  riascolto la scena suona con la take al posto dell'originale.

**Provato**
- `Tools/test.ps1`: 26 su 26. Nuovi `VoxShow.Take.Attacco` e `VoxShow.Take.Rifinitura`.
- `Tools/build.ps1 -Gioco`: editor e gioco compilano (107 s).
- `Tools/take.ps1` con i tre ritardi qui sopra, e di nuovo +0,3 s dopo le ultime correzioni: ritardo +305 ms,
  scarto −10 ms.

**Cosa resta fuori**
- Il microfono vero non l'ho provato: non posso parlare. Serve l'utente, con le cuffie:
  `powershell -ExecutionPolicy Bypass -File Tools\take.ps1 -Vero`. Va guardato:
  - che la take si senta pulita nel riascolto;
  - che il ritardo misurato sia credibile. Il ritardo del microfono stesso non si conta: con WASAPI sono pochi
    millisecondi, e la take va comunque sull'attacco dell'originale.
- Non l'ho provata nel gioco impacchettato: va fatta insieme a quella con il microfono vero, prima di dare lo zip
  (il plugin AudioCapture è acceso nel progetto, quindi viene cucinato).
- Si usa il microfono predefinito di Windows. La scelta del microfono e il guadagno (come in 2D) vengono con le
  impostazioni.
- Fuori per scelta: filtri voce, riduzione del rumore, punteggio di aderenza (`compare`), invio all'host (il compito
  dei file nella serata), comandi nella stanza (il compito della stanza).
- Nel riascolto il picco tocca 0 dB: musica a 0,8 e take a 0,89 si sommano e il mix taglia a 1. VoxShow 2D abbassa
  la musica sotto le take (`loudness.js`, 0.8.23). Va portato con il rullo e il cinema.

**Dopo la revisione di Astra (61bb43e)**
- **La prova finta scriveva sulle take vere.** Col microfono finto la take va in `Saved/Prove/Take/<pack>/`, mai in
  `Saved/Take`, che resta per le take vere (`-Vero`). `take.ps1` prende l'impronta di ogni file in `Saved/Take` prima
  e dopo le due prove, compresi i casi che falliscono apposta, e la prova fallisce se uno cambia o ne compare uno
  nuovo: «le take vere in Saved\Take non sono cambiate (1 file)».
- **Senza silenzio si registrava lo stesso.** Ora, se dopo 2 s nella stanza suona ancora una voce, niente scena e
  niente microfono: ON AIR si spegne e `OnDone` porta «Nella stanza si sentono ancora delle voci dopo 2.0 s: riprova
  tra poco.». Le sezioni Voce e Take di `CONTRATTI.md` dicono la stessa cosa. Per provarlo `FVoxTakeRecordingSetup`
  ha `IsQuiet` (chi dice se la stanza tace; di solito `IsQuietForTake`).
- **Una sola fine.** `FVoxTakeRecording` finisce sempre in `Conclude`, una volta sola: spegne quello che è acceso
  (microfono, scena, ON AIR), chiama `OnDone` e lo lascia andare, così il giro prova → registrazione → `OnDone` → prova
  si rompe. Anche `Cancel`, la scena che sparisce e il microfono che non parte rispondono, con il loro errore. Un
  risultato della rifinitura che arriva dopo `Cancel` si scarta. Se chi la tiene la lascia andare a metà, il
  distruttore spegne microfono, scena e ON AIR (senza risposta).
- **Il colpo nella coda tagliata abbassava la voce.** Il guadagno si conta sulla take che resta dopo il taglio
  all'originale più 0,25 s. `RawPeak` resta il picco di tutta la voce registrata, per gli avvisi. Nuovo caso in
  `VoxShow.Take.Rifinitura`: voce a -9 dB e un colpo da 0,95 dopo il taglio; picco grezzo 0,95, alzata 2,51 volte,
  picco della take 0,89 (prima si alzava di 0,94 e la voce restava a -9 dB).
- I casi d'errore col microfono finto, in una seconda volta di `take.ps1` (`Vox.Take casi`, o `-SenzaCasi` per
  saltarli). Ognuno deve dare una risposta sola, nessuna take, ON AIR spento, microfono e scena fermi:
  - la stanza che non tace: «Nella stanza si sentono ancora delle voci…», e la scena e il microfono non sono partiti;
  - il microfono che non parte: «Il microfono non parte: controlla che sia collegato e riprova.»;
  - annullata mentre si rifinisce (dopo `Stop`): «Take annullata.», e il risultato della rifinitura non arriva;
  - lo schermo che sparisce mentre si registra: «La scena si è chiusa: niente take.».
  Dopo la risposta la prova aspetta altri 1,5 s: una seconda risposta in ritardo la boccerebbe.
- Provato: `test.ps1 -Filtro VoxShow.Take` 2 su 2; `take.ps1` con un pack vero (`<pack>`, battuta a 1,43 s), ritardo
  finto +0,3 s: misurato +306 ms, scarto dell'attacco −10 ms, riascolto con la take; poi i quattro casi, tutti a
  posto; le take vere intatte.
