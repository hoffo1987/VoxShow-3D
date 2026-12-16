# Contratti

Quello che codice e asset devono avere in comune: nomi, cartelle, classi base, formati dei dati.
Lo aggiorna Claude; Astra propone le modifiche in un compito. Definitivo per cartelle e moduli dal compito 001
(15 dicembre 2026); il resto si fissa con i compiti che lo usano.

- **Engine.** Unreal Engine 5.9 (`EngineAssociation` `"5.9"` nel `.uproject`), C++, solo Windows (DirectX 12, Lumen).
  Gli script trovano l'engine dal registro di Windows o dalla variabile `UE_ROOT`.
- **Prefissi di UE.** `A` per gli attori, `U` per gli oggetti, `F` per le strutture; nel codice del gioco dopo il
  prefisso viene `Vox` (`AVoxDoor`, `FVoxGodotConfig`). Per gli asset: `BP_`, `WBP_`, `M_`, `MI_`, `T_`, `SM_`, `SK_`,
  `ABP_`, `DT_`; i livelli `L_`.
- **Moduli.**
  - `VoxShow` (Runtime): il gioco. Registro `LogVoxShow`. Il codice sta in `Public/<Area>/` e `Private/<Area>/`, con
    un'area per argomento (per esempio `Packs/` per i pack di The Choicer Voicer).
  - `VoxShowTests` (Editor): solo i test automatici. I nomi dei test sono `VoxShow.<Area>.<Cosa>`; si lanciano tutti
    con il filtro `VoxShow`. Due test con lo stesso nome non danno errore: uno dei due sparisce.
  - Unreal compila i `.cpp` di un modulo a blocchi, uniti in un file solo. Per questo i nomi dentro i namespace
    anonimi e le costanti dei file devono essere unici in tutto il modulo (meglio con il nome del file davanti:
    `SceneProbeCommand`, non `ProbeCommand`). Chi include `windows.h` toglie le macro che si scontrano con Unreal
    (`#undef TRANSPARENT`). `Tools/build.ps1` compila sempre i blocchi completi.
- **Plugin accesi.** Python Script, Editor Scripting Utilities, Unreal MCP (`ModelContextProtocol`), Enhanced Input,
  Online Subsystem (con Utils, Null e Steam), Steam Sockets, Resonance Audio (spazializzatore e riverbero, decisione
  22), Electra Player (il video della scena, compito 009). Android File Server è spento.
- **Cartelle.**
  - `Source/VoxShow/`: il codice;
  - `Source/VoxShowTests/`: i test automatici; in `Source/VoxShowTests/Data/` i valori di riferimento, generati da
    VoxShow 2D con gli script `Tools/vettori_*.js` (non si scrivono a mano);
  - `Content/VoxShow/{Mappa,Stanze,Personaggi,Interfaccia,Audio,Materiali}`: gli asset;
  - `Config/`: le impostazioni del progetto (`Default*.ini`);
  - `Data/`: JSON e CSV;
  - `Modelli/`: gli script di Blender che costruiscono i modelli (voce «Modelli»);
  - `Tools/`: script Python dell'editor e script di build (PowerShell, e Node per quello che legge VoxShow 2D);
  - `docs/arte/`: concept e tavole di Astra;
  - `compiti/`: un file per compito (modello in `COLLABORAZIONE.md`).
  - Mai nel repository: `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`, `Content/Developers/`, la mappa
    generata, i modelli generati (`Content/VoxShow/Modelli/`). I dati veri presi dal PC dell'utente per i test (per
    esempio i pack installati) stanno in `Saved/TestData/`.
- **Token dell'interfaccia.** In `Data/ui-token.json`: colori per ruolo, sei misure di testo, spazi, raggi, durate.
  Astra li propone, il codice li legge, nessun valore scritto a mano nei widget (la regola dei token di VoxShow).
- **La pianta.** `Data/pianta.json` descrive la casa, in centimetri:
  - `wall` (spessore, altezza), `door` (larghezza, altezza);
  - `corridor`: lungo l'asse X da 0 (sala ristoro) a `length` (stanza del proiettore), centrato su y = 0, con le luci;
  - `rooms`: `id`, `name` (la targhetta), `kind`, `side` (`left` y negativa, `right` y positiva, `start`, `end`), `at`
    (x del centro dell'apertura sui lati, y sulle testate), `entrance` (`door` o `opening`), `width` facoltativa
    (dell'apertura), `room_width` e `depth` facoltative (della stanza, se diverse da quelle del suo tipo);
  - `kinds`: per ogni tipo di stanza `room_width` (lungo il muro del corridoio), `depth`, `reverb`, `light`;
  - `reverb` (nel corridoio e nei tipi): il nome del riverbero del luogo, letto da `UVoxVoiceSubsystem`;
  - `spawn`: dove si parte.
  `Tools/genera_mappa.py` costruisce da lì la mappa grezza `/Game/VoxShow/Mappa/L_Casa`, che è anche la mappa di
  partenza di editor e gioco: corridoio, stanze, un `AVoxDoor` per ogni apertura (con l'anta se `entrance` è `door`)
  e un `AVoxRoom` per ogni luogo, corridoio compreso. Ogni pezzo generato ha il tag `VoxGenerato` e a ogni giro si rifà. La mappa non si salva
  nel repository e non si tocca a mano: si cambia la pianta (o lo script) e si rigenera.
  - **Visita locale del 031.** In `-VoxDemo`, `DressVoxHouse` usa le origini di
    `AVoxRoom` e lascia in sede i passaggi. Solo per la prova sostituisce in memoria
    il pavimento della cabina da 600 × 700 cm con tre parti e la scala.
    Il piano della platea è 360 cm più in basso. L'attore transitorio con tag
    `VoxCinemaSchermo` guarda verso le poltrone con l'asse X e indica in scala X
    la larghezza utile del telo in metri (4,32). I volumi vocali e i passaggi del
    piano inferiore nella mappa condivisa restano al compito della prima serata.
- **Modelli** (decisioni 21 e 23). Astra genera i modelli e i materiali a partire dagli script.
  - **Lo script.** Ogni modello ha uno script Python di Blender in `Modelli/<Area>/<Nome>.py` (aree: `Stanze`,
    `Personaggi`); i pezzi in comune stanno in `Modelli/comune.py`.
    - Parte da una scena vuota e costruisce solo il suo modello.
    - Lanciato con `blender -b --python <script> -- --esporta <cartella>`, scrive `<cartella>/<Nome>.fbx`: un FBX per
      script.
    - Rilanciato, dà lo stesso modello: niente caso senza un seme fisso.
  - **Nomi.** Il nome dello script è il nome dell'asset in Unreal: `SM_` per gli oggetti, `SK_` per i personaggi
    (`SM_Porta`, `SK_Persona`).
  - **Misure.** In Blender si lavora in metri, le unità di base: 1 m in Blender diventa 100 cm in Unreal. Le misure
    vengono da `Data/pianta.json`: per esempio 110 × 220 cm, cioè 1,10 × 2,20 m, è il vano della porta, non l'anta.
  - **Orientamento e origine.**
    - Z verso l'alto; il davanti guarda verso −Y, cioè si vede nella vista «Front» di Blender.
    - L'origine sta a terra al centro, sul cardine per le ante e alla base del vano per le finestre.
  - **La porta** è fatta di due modelli, ognuno con il suo script.
    - `SM_Porta` è l'anta: 106 × 219 × 4 cm, cioè il vano meno 2 cm per lato e 1 cm in altezza, come l'anta
      provvisoria di `Tools/genera_mappa.py`. Sta 0,5 cm sopra il pavimento. L'origine è a terra sotto il cardine
      sinistro visto dal corridoio, sullo spigolo verso la stanza: l'anta gira intorno a Z senza spostarsi.
    - `SM_Telaio` è il telaio fisso, con l'origine a terra al centro del vano. Non si muove con l'anta.
  - **La finestra sul corridoio** (`AVoxStudioWindow`) monta il telaio con davanzale, cassonetto
    e tirante (`SM_Finestra`) e quattro istanze della stessa falda di lino (`SM_Piega`).
    `Tools/genera_mappa.py` ricava un vano di 262 × 122 cm sopra quota 117 cm negli studi di doppiaggio.
    L'origine è al centro della soglia del vano, a metà spessore del muro. Il tessuto guarda verso
    l'interno dello studio. Solo la lastra con `M_VoxVetro` blocca il passaggio, su entrambi i lati.
    La falda ha l'origine sul bordo inferiore. Il passo delle pieghe va da 7 a 29,5 cm.
    Solo la sala prove locale comanda il telo. Lo stato è indipendente per finestra e resta locale.
  - **Materiali.** `Tools/materiali.py` genera `M_VoxSuperficie`, `M_VoxTessuto` e le istanze `MI_*` in
    `Content/VoxShow/Materiali/`. Lo slot ha il nome dell'istanza. Su `SK_Persona` soltanto, `MI_Ocra`, `MI_Avorio`,
    `MI_Tela` e `MI_Risvolto` prendono l'istanza col suffisso `_03` e usano UV0, tinta sRGB e normale tangente
    DirectX. I due materiali di base abilitano `Used with Skeletal Mesh` e `Used with Morph Targets`.
    Gli arredi usano `M_VoxLegno` per `MI_Legno`, `MI_Noce` e `M_VoxPanno` per
    `MI_Petrolio`, `MI_Parete`, `MI_Ocra`, `MI_Tela`. `Modelli/finiture.py` e `Modelli/superfici.py`
    generano dieci serie `T_<nome>_Tinta` (sRGB), `_Rilievo` (normale DirectX) e `_Ruvido`
    (maschera lineare, 128 neutro). `RepeatUV` regola le ripetizioni, `OffsetUV` sceglie la porzione
    del legno. I materiali opachi degli arredi si salvano con `Used with Nanite`.
  - **Casa e piante.** `Tools/genera_mappa.py` usa le posizioni in cm per raccordare le finiture
    sulle pareti assiali (`MI_Fono`, modulo da 160 cm), sui soffitti (`MI_Cielo`, 120 cm),
    sui pavimenti (`MI_Parquet`, 320 cm) e nel corridoio (`MI_Passatoia`, 400 cm, centro su Y=0).
    In assenza dei modelli resta disponibile la mappa provvisoria. In `SM_Pianta`, UV0 segue le
    due pagine di ogni foglia e il profilo tornito del vaso. `Modelli/vaso.py` riceve i centri e
    i raggi dei piccioli a 32,5 cm dalla base per modellare il suolo intorno a ciascuno.
    Con il verso V di Unreal, UV1 è la coppia (getto, peso). Getto 0 fisso, 1–15 foglie,
    16 germoglio, 17–18 infiorescenze. UV2 conserva progressione verso la punta e distanza
    con segno dalla costa, da −1 a 1. Disattivare la generazione delle UV di illuminazione su
    `SM_Pianta` e mantenere l’accesso CPU. `FVoxFoliage` campiona una volta le superfici del LOD
    di riserva. `M_VoxLamina` legge `Leaf01`…`Leaf18` e `PrevLeaf01`…`PrevLeaf18` in cm mondo.
    Il peso e la torsione sono gli stessi nel materiale e nel controllo degli urti.
    Il vaso conserva la collisione rigida UCX. La risposta flessibile è locale a `-VoxDemo`.
  - **Antipop.** Il telaio opaco appartiene a `SM_Microfono`. Nella sala prove la stoffa è un
    disco di raggio 6,24 cm al centro locale (−29,1, 7,5, 86) negli assi di Unreal.
    `M_VoxAntipop` usa UV0 sul diametro. Il tessuto è visibile dai due lati e segue il telaio.
    La collisione del telaio vale anche per il tessuto.
  - **Braccio del microfono.** `SM_Morsetto`, `SM_Bilanciere`, `SM_Avambraccio` e
    `SM_Microfono` hanno in comune l'origine al piede del morsetto. Prima dello
    spostamento di (0,9, 2,5, 0) cm in Blender i tre perni sono in (30, 0, 46),
    (14, 0, 85) e (−25, 0, 72). In Unreal Y cambia segno. `FVoxBoom` conserva la posa
    iniziale e applica lo stesso moto alle mesh e alle collisioni. La capsula e il filtro
    seguono il polso. Il cavo è un tubo dinamico senza collisioni.
  - **Leggio.** I quattro modelli del leggio hanno origine nel piede, con imbardata
    di 90° nella sala. `SM_BaseLeggio` resta fermo. `SM_SteloLeggio` porta
    `SM_Leggio` e quest'ultimo porta `SM_Fogli`. A riposo il piano ruota di
    42° sull'asse locale X intorno a (0, 0, 113). Le quote locali rispetto al
    piano sono 5,63 cm per la facciata, 5,54 cm per la carta di scorta. Le scritte
    seguono ciascuna superficie a 1 mm lungo la normale. `FVoxLectern` usa le stesse
    coordinate di `Modelli/leggio.py` con Y invertita in Unreal.
  - **Divano.** `SM_Divano` comprende il telaio, i braccioli e gli schienali,
    con dieci volumi UCX. I due `SM_Seduta` figli hanno origine alla base
    in (±36, 10,5, 26) cm locali del telaio in Unreal. Un volume UCX per posto.
    La scala verticale del cuscino e la traslazione del suo volume UCX
    cinematico seguono la stessa quota superiore. L'altezza di
    riposo è 18 cm. Cuscino e guanciale mobili sono due corpi distinti.
  - **Cuffie.** `SM_Cuffie` conserva la massa di 320 g e tre collisioni rigide.
    La presa del padiglione è in (7,36 / 10,29367 / 8,86374) cm locali Unreal più
    lo scarto X della semiapertura. Le sette istanze `MI_<finitura>_Cuffie` leggono
    `Spread` e `LastSpread` in cm per la deformazione corrente e precedente.
    `FVoxHeadphoneCable` usa il corpo Chaos come riferimento. Il filo e i due
    connettori sono accessori visivi della demo. Nessuna modifica al percorso audio.
  - **Collisioni.** Per le forme su misura usare `UCX_<Nome>_<indice>`. Dopo Interchange contare scatole,
    convessi, sfere e capsule in `BodySetup.AggGeom`. Il conteggio semplice può dare zero anche con gli UCX.
    Per gli arredi con conteggi in `Tools/modelli.py` (`STUDIO_UCX`), la reimportazione rimuove i vecchi
    volumi in memoria e salva la mesh solo dopo aver verificato il nuovo conteggio.
  - **Oggetti della sala prove.** La mesh di un oggetto mobile è separata dal mobile di appoggio.
    L'origine è sul piano di posa. `FVoxDemoRoom` passa la posa iniziale, la massa in kg e il materiale
    ad `AVoxStudioProp`. Il corpo blocca il canale `ECC_PhysicsBody` usato anche dalla mira, ignora la
    capsula del giocatore e rimane simulato durante la presa. Stato e comandi restano locali a `-VoxDemo`.
    Per `SM_Cuscino` e `SM_Guanciale` conservare l’accesso CPU e il 100% del LOD di riserva.
    `UVoxCushionComponent` ne legge le sezioni e conserva UV0 per la trama. Tutti gli slot della
    fodera mobile usano `M_VoxFodera` con i propri colori. Per ogni vertice il buffer contiene il
    punto medio fra le ultime due pose locali. UV1 e UV3 contengono gli scarti XY attuale e precedente
    in centimetri mondo, UV2 i due scarti Z nello stesso ordine. `PreviousFrameSwitch` seleziona
    lo scarto nel materiale. La trasformazione del componente fornisce il moto rigido.
    A riposo e al riordino gli scarti si azzerano.
    L'asse dello spessore del quadrato è Y. Il cilindro si sviluppa lungo X. La rete si adatta agli
    ingombri locali. La mesh statica resta il nucleo con collisione UCX.
  - **Triangoli.** Primo obiettivo di 1.000 per oggetto piccolo, 5.000 per oggetto grande e 20.000 per personaggio.
    Il doppiatore 03 supera il limite con l'accordo dell'utente, da misurare con sette giocatori visibili.
  - **Personaggi.** `_bones_in_centimetres` applica la scala a ossa e mesh prima di scrivere l'FBX.
    La posa di riferimento di `SK_Persona` ha radice a scala 1 e bacino a 85 cm. Le 56 ossa differiscono da Manny.
    L'IK Retargeter riporta le clip in `Modelli/Personaggi/Animazioni/SK_Persona/`. Il fronte importato guarda +Y.
    `UVoxMouthComponent` pilota `BoccaAperta` dalle finestre di 10 ms del PCM originale sincronizzate con la
    riproduzione, oppure da `SetLevel` per dati esterni. `Hold` serve per le foto.
  - **In Unreal.** `Tools/modelli.ps1` esporta con Blender e importa con Interchange in `Content/VoxShow/Modelli/`.
    Controlla la versione di Blender, lo script, `Modelli/comune.py`, `Data/pianta.json`, `Tools/modelli.py` e
    `Tools/materiali.py` e `Modelli/finiture.py`. Per `SK_Persona` controlla anche `punti.py` e `tessuto.py`. Modelli, materiali e mappe
    generati restano locali. Un `.blend` fatto a mano entra in LFS solo se indispensabile e bloccato.
- **Le classi base.** La logica vive nelle classi C++; gli asset di Astra le estendono e aggiungono solo aspetto e suoni.
  Prime classi: `AVoxDoor`, `AVoxRoom`, `AVoxScreen`, `AVoxReel`, `AVoxProjector`.
  - `AVoxRoom` (compito 004): un luogo. `RoomId`, `DisplayName`, `Kind`, `Reverb` e `Size`; la scatola è centrata
    sull'attore. Non si vede e non urta.
  - `AVoxDoor` (compito 004): un passaggio tra `SpaceA` (il corridoio) e `SpaceB` (la stanza). `bHasLeaf` dice se
    c'è l'anta; lo stato (`EVoxDoorState`: aperta, chiusa, a chiave) è replicato e lo cambia solo l'host. L'X
    dell'attore guarda dentro la stanza; il cardine è a −Y. L'anta provvisoria è un cubo: `SM_Porta` e `SM_Telaio`
    di Astra la sostituiranno senza cambiare le regole.
- **Voce** (compito 004).
  - `UVoxVoiceSubsystem` (un sottosistema del mondo) tiene la voce di ogni altro giocatore nello spazio, il riverbero
    della stanza in cui si è e, sull'host, chi manda la voce a chi. Le regole di chi sente chi sono in
    `FVoxAcoustics` (C++ puro, con i test `VoxShow.Voce.Regole.*`).
  - `AVoxPlayerState` ha `bOnAir` (replicato): chi è ON AIR non sente nessuno. Si chiede con `RequestOnAir`, dal PC
    del giocatore: lì le voci tacciono subito, senza dissolvenza e senza aspettare l'host, e l'host smette subito di
    mandargliele. La take comincia solo quando `UVoxVoiceSubsystem::IsQuietForTake()` è vero (voci a zero da un
    decimo di secondo, sull'orologio dell'audio).
  - A chi bussa apre solo chi è nella stanza (`AVoxDoor::AnswerKnock` controlla luogo e lato); il colpo vale finché la
    porta non cambia stato.
  - Il VOIP del motore a 24 kHz (`VoiPSampleRate`), Resonance Audio per spazializzatore e riverbero
    (`Config/DefaultEngine.ini`). La scelta «premi per parlare» sta in `GameUserSettings.ini`, sezione
    `[VoxShow.Voce]`, chiave `PremiPerParlare`.
  - Tasti: E (porte, bussare, aprire a chi bussa), L (chiave, da dentro), T (parlare, se si è scelto «tieni premuto»).
  - Console: `Vox.Voce` (com'è la voce adesso), `Vox.InOnda [0|1]`, `Vox.Porta <stanza> aperta|chiusa|chiave` (solo
    host), `Vox.ProvaVoce` e `Vox.ProvaVoceRete` (le prove).
  - Le righe del registro cominciano con `voce:`, `voce-prova:`, `voce-rete:` e `porte:`; `Tools/voce.ps1` e
    `Tools/rete.ps1` le leggono: si cambiano insieme.
- **Rete** (compito 002).
  - Steam con l'App ID di prova 480 (`Config/DefaultEngine.ini`): in sviluppo il gioco non va pubblicato. L'App ID
    vero arriva con la tappa M4.
  - Una serata è una lobby privata di Steam: si entra solo su invito. L'host fa da server (listen server) e il
    traffico passa dal relay di Valve (Steam Sockets), quindi niente porte da aprire.
  - Al massimo 8 giocatori, host compreso (`FVoxNetRules::MaxPlayers`); al nono `AVoxGameSession` risponde con un
    messaggio in italiano.
  - Senza Steam aperto il motore ripiega sul sottosistema NULL e il gioco resta in «Doppia da solo».
  - Host e ospiti devono avere la stessa versione (`ProjectVersion` in `Config/DefaultGame.ini`): si alza a ogni
    pacchetto dato agli amici.
  - Le classi: `UVoxSessionSubsystem` (la serata: apre, invita, entra, esce), `AVoxGameMode`, `AVoxGameSession`,
    `AVoxPlayerController` (comandi e menu), `AVoxCharacter` (il giocatore in prima persona).
    - La capsula mantiene collisioni e movimento. `SK_Persona` guarda lungo +X dopo una rotazione di −90°
      e rimane nascosto insieme alla targhetta per il proprietario. Il nome proviene dal `PlayerState`.
    - `UVoxLocomotion` legge la velocità orizzontale replicata nello spazio locale del personaggio. Interpola
      fra `Fermo`, camminata e corsa (0, 155 e 350 cm/s) mantenendo la fase del passo. Ogni andatura ha una
      clip per direzione cardinale. Il movimento verticale usa `Salto`, `Caduta` e `Atterraggio`.
    - Per la bocca di ogni giocatore remoto, `AVoxCharacter` legge `GetAmplitudeOfRemoteTalker` con l'identità
      del `PlayerState`. Le variazioni del livello aspettano il ritardo VOIP prima di arrivare a `SetLevel`.
      L'uscita audio e il volume di `UVOIPTalker` rimangono a carico del sistema voce.
  - Per le prove: i comandi della console `Vox.Ospita`, `Vox.Invita`, `Vox.Entra [indirizzo]`, `Vox.Lascia` e
    `Vox.Stato`. Sulla riga di comando, `-VoxLan` (la serata in rete locale, senza Steam) e `-VoxMaxGiocatori=N`. Le
    righe del registro sulla rete cominciano con `rete:` e `Tools/rete.ps1` le legge: si cambiano insieme.
- **Pack** (compito 008).
  - `FVoxPacks` legge i dub pack di The Choicer Voicer con le regole di `packs.js` di VoxShow 2D. Le cartelle sono
    `%APPDATA%\VoxShow\game\packs_voice` (origine `voxshow`) e
    `%APPDATA%\YeahMaybe\ChoicerVoicer\game\packs_voice` (origine `originale`).
  - Un pack si riconosce dalla chiave `<origine>:<cartella relativa>`, con le barre in avanti, come in VoxShow 2D.
  - `UVoxPackSubsystem` (GameInstance) tiene l'elenco, letto all'avvio, e prepara i video. Chi ha bisogno dei pack
    appena aperto il gioco passa da `WhenReady`: parte subito o dopo la lettura.
  - `FVoxVideo` converte `dub_video.ogv` in MP4 H.264 fino a 1080p:
    - preset veryfast, CRF 18, `-g 48`, yuv420p, faststart, altezza arrotondata al pari;
    - una conversione alla volta per cartella di cache e ricetta: due pack con lo stesso video aspettano l'uno
      l'altro e il secondo lo trova in cache;
    - ffmpeg zitto per `StallSeconds` (90) si ferma, anche mentre legge la durata; `CancelAll` ferma tutto. Per i
      lavori brevi c'è `FVoxVideo::RunFfmpeg`, con lo stesso limite e la stessa cancellazione;
    - AAC 192k solo se chi chiama lo chiede (`bKeepAudio`). `UVoxPackSubsystem::PrepareVideo` lo chiede sempre muto
      (compito 009): il suono della scena suona a parte.
  - Cache dei video in `Saved/Cache/Video/`:
    - `<impronta BLAKE3>.mp4`;
    - `video_<chiave>.json` (`hash`, `size`, `duration`, `source`);
    - `impronte.json`.
  - ffmpeg si sceglie con `Vox.Ffmpeg` (in `GameUserSettings.ini`, sezione `VoxShow.Video`, chiave `Ffmpeg`) o con
    `-VoxFfmpeg=`; altrimenti si cerca da solo.
  - Le righe del registro cominciano con `pack:`, `video:` e `ffmpeg:`.
  - Comandi della console: `Vox.Pack`, `Vox.PackConverti <numero o chiave> [esci]`, `Vox.Ffmpeg [percorso | auto]`.
  - I valori di riferimento si generano con `Tools/vettori_packs.js`. I pack finti sono descritti a mano in
    `Source/VoxShowTests/Data/packs-finti.json`.
- **Scena** (compito 009).
  - I tempi della scena sono secondi del video del pack, come i `timestamps` delle clip. Prima dello zero la scena
    non è cominciata.
  - `FVoxScene::Prepare(FVoxSceneRequest)` prepara la scena in un thread suo e risponde sul thread del gioco:
    - la musica (`_backing_track`), o l'audio del video se il pack non ce l'ha;
    - le battute originali ai loro tempi, tolte quelle in `Muted` (chi doppia non sente le sue);
    - le take di `Takes` (id della clip → file) al posto dell'originale, lunghe al massimo l'originale più 0,25 s
      (se l'originale non si legge: fino alla battuta dopo del pack, con un avviso);
    - volumi di partenza di VoxShow 2D: musica 0,8, originali 0,9, take 1;
    - il video convertito, muto. Una clip che non si legge è un avviso, non un errore.
  - `FVoxAudio` porta ogni suono a WAV 48 kHz stereo 16 bit con ffmpeg. Cache in `Saved/Cache/Audio/`:
    `<impronta BLAKE3, 40 cifre>_48k16s.wav`, e `.muto` per i video senza audio.
  - `AVoxScreen` è lo schermo: `OpenVideo(mp4, quadro d'attacco)`, `SetMix`, `StartAt(secondo)`, `StopScene`.
    L'orologio è il suono (`GetScenePosition`, `FVoxSceneClock`: un blocco audio di una partenza vecchia non lo
    tocca); il video lo insegue saltando (`FVoxVideoFollow`, misure in `FVoxDriftMeter`). Lettore
    `ElectraProtron`, materiale `/MediaPlate/M_MediaPlate_Opaque` (sempre cucinato, `DefaultGame.ini`).
  - Il suono della scena per ora non sta nello spazio: si sente uguale ovunque.
  - Le righe del registro cominciano con `schermo:` e `scena-prova:`. Comando della console:
    `Vox.ProvaScena [numero o chiave] [secondi=20] [da=<s>] [muta] [esci]`; lo lancia `Tools/scena.ps1`.
