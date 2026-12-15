# 009 Schermo della scena: video e suono a tempo

Di: Claude · Stato: consegnato, aspetta la revisione di Astra · Tappa: M1
Brief: «Rischi» (il video a tempo), «La stanza di doppiaggio», «Voce e audio», «Cosa si porta da VoxShow 2D»
(`watch.js`)

## Cosa
Uno schermo nel mondo che fa vedere il video del pack e suona la scena: musica, battute originali ai loro tempi e,
quando ci saranno, le take. Il suono fa da orologio e il video lo insegue, come `WatchPlayer` di VoxShow 2D
(`src/renderer/watch.js`, 0.9.6). È la base della stanza di doppiaggio (la clip con le voci degli altri) e del
cinema (il rullo finito).

In 2D il video poteva andare del 4% più veloce o più lento per rimettersi a tempo. Il lettore MP4 di Unreal (Electra
Protron) va solo a velocità 0 o 1 sui video H.264: qui il video può rimettersi a tempo solo saltando. Il rischio era
proprio questo, quindi la consegna lo misura.

## Criteri (verificabili)
- [x] Il video MP4 del pack si vede su uno schermo nel mondo, dritto e nelle sue proporzioni.
- [x] Il suono della scena esce da un componente solo, a 48 kHz: musica (o audio del video, se il pack non ha la
  musica), battute originali ai loro tempi, take al posto dell'originale.
- [x] Il video resta a tempo con il suono. Misurato con pack veri: scarto medio sotto 40 ms, 95% delle misure sotto
  100 ms, partenza sotto 150 ms.
- [x] Le battute di chi doppia si possono togliere; una take non dura più del suo originale più 0,25 s (`PLAY_TAIL`
  di VoxShow 2D). Una clip che non si legge non ferma la scena.
- [x] Test automatici, una prova in gioco con pack veri e una prova nel gioco impacchettato.

## Contratti usati
- Pack e video convertito (compito 008). La sezione «Scena» di `CONTRATTI.md` è nuova.

## Domande
- Nessuna per ora. L'esposizione dello schermo (sembra più scuro del video) è una questione di luci: la segnalo ad
  Astra più sotto.

## Consegna

Ramo `claude/009-scena`, che parte da `claude/008-pack`: usa i pack e il video convertito. La PR ha come base quel
ramo. Provato sul PC dell'utente il 15 dicembre 2026.

**Cosa c'è**
- `FVoxAudio` e `FVoxPcm` (`Packs/VoxAudio.h`): ogni suono del pack (clip WAV, MP3, OGG, musica, audio del video)
  diventa un WAV 48 kHz stereo 16 bit con ffmpeg, una volta sola. La cache sta in `Saved/Cache/Audio/`, riconosciuta
  dall'impronta del file di partenza. Un video senza audio lascia un segno `.muto`, così non si riprova ogni volta.
- `FVoxSceneMix` (`Scene/VoxSceneMix.h`): suoni messi ai loro tempi con volume e durata massima (chiude con 60 ms di
  dissolvenza, come in 2D). Si legge a blocchi da qualunque punto; il risultato resta tra -1 e 1.
- `UVoxSceneSound` (`Scene/VoxSceneSound.h`): un `USynthComponent` che suona il mix e fa da orologio. La posizione
  viene da quanti campioni ha chiesto la scheda audio, meno il ritardo dei suoi buffer (`audibleNow` di `watch.js`).
  Le letture arrivano a scatti, quindi l'orologio è una retta corretta piano.
- `FVoxVideoFollow` (`Scene/VoxVideoFollow.h`): le regole dell'inseguimento.
  - Video fermo e scena in corso: parte.
  - Scarto oltre 100 ms per almeno un quarto di secondo: salta subito.
  - Scarto medio oltre 40 ms per 2 s: un salto solo, per correggerlo.
  - Dopo un salto, aspetta un secondo prima di giudicare di nuovo.
  - Si salta un filo avanti, di quanto il lettore ci mette a ripartire: da fermo e mentre va sono due anticipi
    diversi, e lo schermo li rimisura a ogni mossa.
- `AVoxScreen` (`Scene/VoxScreen.h`): lo schermo.
  - Il quadro è il piano base di Unreal con il materiale del Media Plate (`M_MediaPlate_Opaque`), senza luci. Il
    lettore preferito è `ElectraProtron`.
  - La misura del video usa il centro del fotogramma che si vede, non il suo inizio, altrimenti lo scarto uscirebbe in
    media mezzo fotogramma più basso del vero.
  - Le proporzioni vengono dal video.
- `FVoxScene` (`Scene/VoxScene.h`): prepara una scena da un pack. Converte il video e decodifica i suoni in parallelo,
  toglie le battute di chi doppia e mette le take al posto dell'originale. Volumi di partenza di VoxShow 2D: musica
  0,8, originali 0,9, take 1.
- `Vox.ProvaScena` e `Tools/scena.ps1`: il gioco si apre in finestra, uno schermo davanti al giocatore suona un pack
  vero e il registro scrive dov'è l'audio e dov'è il video ogni mezzo secondo. Alla fine c'è il giudizio, poi una
  fotografia (`Saved/scena-prova.png`). Opzioni: `-Pack`, `-Secondi`, `-Da`, `-Risoluzione`. Il suono si calcola ma
  non va alle casse, a meno di `-Suono`.
- `FVoxVideo::RunFfmpeg` e `QuotePath`: un ffmpeg breve con l'errore in italiano, per l'audio.
- `UVoxPackSubsystem::PrepareVideo` adesso converte sempre il video muto: il suono della scena va a parte.
- Plugin `ElectraPlayer` acceso, moduli `MediaAssets` e `AudioMixer`. `/MediaPlate` sempre cucinato.

**Misure** (scarto = video − audio; il fotogramma lungo è un difetto del video, non un ritardo)

| Prova | Medio | 95% sotto | Massimo | Salti | Partenza |
|---|---|---|---|---|---|
| Video 480×360 a 30 fps, 17 s, finestra 1280×720 | 16 ms | 29 ms | 200 ms (fotogramma lungo a 16,5 s) | 0 | +12 ms |
| Lo stesso, finestra 3440×1440 | 15 ms | 33 ms | 222 ms (lo stesso fotogramma) | 0 | −10 ms |
| Video 1080p di 119 s, 60 s dal secondo 20 | 13 ms | 23 ms | 356 ms | 3 | +4 ms |
| Gioco impacchettato, 10 s | 32 ms | 78 ms | 87 ms | 1 | −70 ms |

- Il lettore ci ha messo 190–290 ms a ripartire da fermo e 120–160 ms a saltare mentre va. I valori di partenza sono
  0,22 e 0,14 s.
- Nella prova a 1080p i tre salti sono intorno ai secondi 43 e 49 della scena. In tutti e due i casi l'aggancio è
  tornato entro un secondo.

**Provato**
- `Tools/test.ps1`: 14 su 14. Nuovi:
  - `VoxShow.Scena.Mix`: tempi, volumi, dissolvenza, blocchi;
  - `VoxShow.Scena.Inseguimento`: le regole;
  - `VoxShow.Scena.Audio`: MP3 e OGG veri, cache, video muto, file rotto o che manca;
  - `VoxShow.Scena.Preparazione`: un pack finto con take e battute tolte.
- `Tools/build.ps1 -Gioco`: editor e gioco compilano.
- `Tools/scena.ps1` con due pack veri, anche a 3440×1440: le misure qui sopra.
- Il gioco impacchettato, cucinato in una cartella a parte per non toccare `VoxShow-3D-0.0.2.zip`: lo schermo si vede
  e la prova passa.

**Cosa resta fuori**
- Non ho sentito il suono. La prova misura che esce (picco intorno a -4 dB) ma tiene le casse spente. Per sentirlo:
  `powershell -ExecutionPolicy Bypass -File Tools\scena.ps1 -Suono`.
- La misura dice quale fotogramma sceglie il lettore, non quando arriva sul monitor (uno o due fotogrammi del gioco
  dopo). Si può giudicare solo a occhio. Se il video sembra in ritardo sulla voce, si aggiunge uno spostamento fisso.
- Lo schermo sembra più scuro del video: è l'esposizione automatica della stanza. Ad Astra, con le luci.
- Il suono della scena non sta ancora nello spazio: si sente uguale ovunque. Uscirà dallo schermo quando ci saranno le
  stanze del 004.
- La cache dei suoni cresce con i pack suonati (circa 11 MB al minuto) e non si svuota da sola. Una regola (le scene
  più vecchie via oltre una soglia) va decisa con l'utente.
- Il cinema su più PC: qui l'orologio è del singolo PC. Far partire tutti insieme è un compito a parte.
- La stanza (clip, copione, take a 48 kHz), il computer dell'host e il rullo: compiti successivi.

**Note**
- Prima dello schermo c'era un errore nel 008: `Vox.Pack` e `Vox.PackConverti` lanciati mentre si leggono le cartelle
  usavano dati già liberati. È corretto sul ramo del 008 (`WhenReady`), e il 009 parte da lì.
- Il materiale delle interfacce 3D (`Widget3DPassThrough_Opaque`) restava nero con la texture del video. Quello del
  Media Plate funziona, con la texture in «modo nuovo» (`NewStyleOutput`), come fa il Media Plate.
- Sul piano base di Unreal la texture va lungo X e Y del piano. Il verso giusto l'ho ricavato confrontando la fotografia
  con un fotogramma estratto con ffmpeg.
