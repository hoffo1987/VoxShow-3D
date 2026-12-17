# Contratti

Quello che codice e asset devono avere in comune: nomi, cartelle, classi base, formati dei dati.
Lo aggiorna Claude; Astra propone le modifiche in un compito. Definitivo per cartelle e moduli dal compito 001
(15 dicembre 2026); il resto si fissa con i compiti che lo usano.

- **Engine.** Unreal Engine 5.9 (`EngineAssociation` `"5.9"` nel `.uproject`), C++, solo Windows (DirectX 12, Lumen).
  Gli script trovano l'engine dal registro di Windows o dalla variabile `UE_ROOT`.
  `Config/DefaultEngine.ini` include `PCD3D_SM6` per DirectX 12 e `r.Nanite.ProjectEnabled=True`.
  Il profilo leggero della sala usa le mesh di riserva senza Nanite.
- **Prefissi di UE.** `A` per gli attori, `U` per gli oggetti, `F` per le strutture; nel codice del gioco dopo il
  prefisso viene `Vox` (`AVoxDoor`, `FVoxGodotConfig`). Per gli asset: `BP_`, `WBP_`, `M_`, `MI_`, `T_`, `SM_`, `SK_`,
  `ABP_`, `DT_`; i livelli `L_`.
- **Moduli.**
  - `VoxShow` (Runtime): il gioco. Registro `LogVoxShow`. Il codice sta in `Public/<Area>/` e `Private/<Area>/`, con
    un'area per argomento (per esempio `Packs/` per i pack di The Choicer Voicer).
    Nel modulo di gioco `PhysicsCore` gestisce i contatti, `ProceduralMeshComponent` le superfici
    deformabili e i cavi, `AnimationCore` la cinematica inversa del 03 e `AudioCaptureCore` la take.
  - `VoxShowTests` (Editor): solo i test automatici. I nomi dei test sono `VoxShow.<Area>.<Cosa>`; si lanciano tutti
    con il filtro `VoxShow`. Due test con lo stesso nome non danno errore: uno dei due sparisce.
  - Unreal compila i `.cpp` di un modulo a blocchi, uniti in un file solo. Per questo i nomi dentro i namespace
    anonimi e le costanti dei file devono essere unici in tutto il modulo (meglio con il nome del file davanti:
    `SceneProbeCommand`, non `ProbeCommand`). Chi include `windows.h` toglie le macro che si scontrano con Unreal
    (`#undef TRANSPARENT`). `Tools/build.ps1` compila sempre i blocchi completi.
- **Plugin accesi.** Python Script, Editor Scripting Utilities, Unreal MCP (`ModelContextProtocol`), Enhanced Input,
  Online Subsystem (con Utils, Null e Steam), Steam Sockets, Resonance Audio (spazializzatore e riverbero, decisione
  22), Electra Player (il video della scena, compito 009), Audio Capture e Procedural Mesh Component.
  Android File Server è spento.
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
  Nel gioco li dà `FVoxUiTokens::Get()` (`UI/VoxUiTokens.h`); se il file manca o non si legge usa
  `FVoxUiTokens::Defaults()`, una copia degli stessi valori che il test `VoxShow.Computer.Token` tiene uguale al file.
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
    `Content/VoxShow/Materiali/`. Di norma lo slot ha il nome dell'istanza. Su `SK_Persona`, `MI_Ocra`, `MI_Avorio`,
    `MI_Tela` e `MI_Risvolto` prendono l'istanza col suffisso `_03` e usano UV0, tinta sRGB e normale tangente
    DirectX. Le cuffie usano il suffisso `_Cuffie`. I materiali del personaggio abilitano
    `Used with Skeletal Mesh` e `Used with Morph Targets`.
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
    `SetLines(TConstArrayView<FText>)` stampa subito. `BeginTurn(TConstArrayView<FText>)` cambia il
    testo a metà giro. Ogni pagina può usare fino a una riga per posizione montata con `AddLine`.
    La selezione delle battute e la sequenza delle pagine competono al chiamante.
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
    A riposo il componente disattiva il World Position Offset dopo l'ultima coppia di zeri.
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
    Gli statici della prova ravvicinata del 014 hanno limiti per modello. `Tools/modelli.py`
    usa il conteggio Blender senza UCX per calcolare la percentuale di riserva. Dopo l'importazione
    `Saved/Modelli/esito.json` riporta `triangoli_fonte`, `obiettivo_riserva` e `triangoli`.
  - **Personaggi.** `_bones_in_centimetres` applica la scala a ossa e mesh prima di scrivere l'FBX.
    La posa di riferimento di `SK_Persona` ha radice a scala 1 e bacino a 85 cm. Le 56 ossa differiscono da Manny.
    L'IK Retargeter riporta le clip in `Modelli/Personaggi/Animazioni/SK_Persona/`. Il fronte importato guarda +Y.
    `UVoxMouthComponent` pilota `BoccaAperta` dalle finestre di 10 ms del PCM originale sincronizzate con la
    riproduzione, oppure da `SetLevel` per dati esterni. In pausa l'orologio si ferma.
    A riproduzione terminata la posizione torna a zero e la bocca si richiude. `Hold` serve per le foto.
  - **In Unreal.** `Tools/modelli.ps1` esporta con Blender e importa con Interchange in `Content/VoxShow/Modelli/`.
    Controlla la versione di Blender, lo script, `Modelli/comune.py`, `Data/pianta.json`, `Tools/modelli.py` e
    `Tools/materiali.py`. Per `SK_Persona` controlla anche `punti.py` e `tessuto.py`. Le mappe di
    `finiture.py` e `superfici.py` vengono generate separatamente prima della coda degli FBX. Modelli, materiali e mappe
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
    decimo di secondo, sull'orologio dell'audio); se non lo diventa, niente take (vedi «Take»).
  - La bocca degli altri giocatori (compito 032): `UVoxVoiceSubsystem::GetSpeechLevel(PlayerState, Livello)` dice
    quanto forte parla adesso un altro giocatore. È il valore efficace della sua voce già decodificata, a blocchi di
    10 ms come `FVoxMouthTrack`, in ampiezza lineare, senza il volume con cui la sente questo PC: si passa così com'è a
    `UVoxMouthComponent::SetLevel` a ogni fotogramma, senza ritardo del buffer. È il blocco più forte tra quelli
    arrivati dall'ultimo fotogramma e misurati nell'ultimo decimo di secondo: il tempo conta da quando il mixer misura
    il blocco, non da quando il gioco lo legge, così dopo una pausa del gioco un blocco vecchio non torna buono
    (`FVoxSpeechCell::FreshSeconds`). Falso se da un decimo di secondo non arriva voce (anche porta chiusa, ON AIR,
    volume a zero). Lo misura `FVoxSpeechLevel`, un effetto nella catena
    della voce (`FVoiceSettings::SourceEffectChain`): chi cambia la catena della voce lo lascia per primo. Prende il posto
    di `GetAmplitudeOfRemoteTalker`, che si chiude in 1,1 s: `AVoxCharacter` lo usa finché Astra non lo collega nel 011
    (vedi «Personaggi»). La prima volta che passa i -50 dB il registro scrive `voce: <nome>, la bocca segue la voce
    (… dB)`; `Vox.Voce` aggiunge «per la bocca … dB» a chi ne ha uno.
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
      In assenza di `SK_Persona` il segnaposto usa cilindro e visiera senza collisioni, nascosti al proprietario.
    - `UVoxLocomotion` ricava localmente la posa del 03 dal movimento replicato della capsula.
      La recitazione segue 24 pose al secondo e gli appoggi si aggiornano a ogni valutazione.
      Le dodici clip di riferimento servono alle foto e ai controlli degli asset (decisione 24).
    - Per la bocca di ogni giocatore remoto, `AVoxCharacter` legge `GetAmplitudeOfRemoteTalker` con l'identità
      del `PlayerState`. Le variazioni del livello aspettano il ritardo VOIP prima di arrivare a `SetLevel`.
      L'uscita audio e il volume di `UVOIPTalker` rimangono a carico del sistema voce.
  - Per le prove: i comandi della console `Vox.Ospita`, `Vox.Invita`, `Vox.Entra [indirizzo]`, `Vox.Lascia` e
    `Vox.Stato`. Sulla riga di comando, `-VoxLan` (la serata in rete locale, senza Steam) e `-VoxMaxGiocatori=N`. Le
    righe di rete cominciano con `rete:` e quelle del corpo remoto con `personaggio:`.
    Aggiornare `Tools/rete.ps1` insieme alle righe che legge.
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
  - Una terza cartella, origine `serata`: le scene arrivate dall'host (compito 016), in `FVoxPacks::ReceivedDir()`
    (`Saved/Serata/Scene`, o `-VoxSceneDir=`), una cartella per impronta di scena. Lì un pack può avere
    `dub_video.mp4` già convertito al posto di `dub_video.ogv` (`bVideoReady`, non si riconverte:
    `FVoxVideo::Ready` ne legge solo misura, impronta e durata) e il suono del video a parte, `dub_video.m4a`
    (`VideoSoundPath`), che la scena suona come musica se il pack non ne ha.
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
    `<impronta BLAKE3, 40 cifre>_48k16s.wav`, e `.muto` per i video senza audio. Un WAV già a 48 kHz e 16 bit, mono
    (le take) o stereo, si legge così com'è, senza ffmpeg e senza cache (compito 010).
  - `AVoxScreen` è lo schermo: `OpenVideo(mp4, quadro d'attacco)`, `SetMix`, `StartAt(secondo)`, `StopScene`.
    L'orologio è il suono (`GetScenePosition`, `FVoxSceneClock`: un blocco audio di una partenza vecchia non lo
    tocca); il video lo insegue saltando (`FVoxVideoFollow`, misure in `FVoxDriftMeter`). Lettore
    `ElectraProtron`, materiale `/MediaPlate/M_MediaPlate_Opaque` (sempre cucinato, `DefaultGame.ini`).
  - Il suono della scena per ora non sta nello spazio: si sente uguale ovunque.
  - Le righe del registro cominciano con `schermo:` e `scena-prova:`. Comando della console:
    `Vox.ProvaScena [numero o chiave] [secondi=20] [da=<s>] [muta] [esci]`; lo lancia `Tools/scena.ps1`.
- **Take** (compito 010).
  - Una take è un WAV PCM mono, 16 bit, 48 kHz (`FVoxTake::SaveWav`). Comincia dove comincia la battuta: si mette
    nella scena con `FVoxSceneRequest::Takes` (id della clip → file) al tempo della clip, come in VoxShow 2D.
  - Si registra fuori dalla chat vocale (decisione 22): `FVoxMic`, il microfono di sistema dal plugin AudioCapture
    (WASAPI), mono, alla frequenza della scheda; la take passa a 48 kHz dopo.
  - `FVoxTakeRecording::Start` fa la registrazione come `recStart`/`recStop` di VoxShow 2D:
    - chi gioca su questo PC va ON AIR (`AVoxPlayerState::RequestOnAir`) e si aspetta
      `UVoxVoiceSubsystem::IsQuietForTake`, al massimo 2 s: se una voce suona ancora, niente scena e niente
      microfono, ON AIR si spegne e `OnDone` porta l'errore «Nella stanza si sentono ancora delle voci…: riprova tra
      poco.»;
    - la scena riparte sullo schermo un secondo prima della battuta (`FVoxTake::PreRoll`, meno se la battuta è
      all'inizio), con la battuta di chi doppia muta (`FVoxSceneRequest::Muted`);
    - si registra fino alla fine dell'originale più 0,5 s (8 s dopo la battuta se l'originale non si legge), mai più
      di 60 s in tutto; `Stop` ferma prima, `Cancel` lascia perdere;
    - il tempo del microfono si porta su quello della scena con l'orologio dello schermo (il punto che si sente);
    - alla fine ON AIR si spegne e la take si rifinisce in un altro thread; `OnDone` arriva sul thread del gioco,
      sempre e una volta sola: con la take, o con l'errore da far leggere (stanza che non tace, microfono che non
      parte, scena chiusa, «Take annullata.»). Un risultato che arriva dopo `Cancel` si scarta; dopo la chiamata
      `OnDone` si lascia andare (chi lo passa può tenere la registrazione senza fare un giro).
  - Le prove col microfono finto scrivono in `Saved/Prove/Take`; `Saved/Take` è solo per le take vere.
  - `FVoxTake::Finish` rifinisce come `finalizeTake` e `recStop` di VoxShow 2D (0.9.6), con gli stessi numeri:
    - il pre-roll si azzera fino a 0,35 s prima della battuta;
    - si tolgono i silenzi (finestre da 10 ms, soglia adattiva, 60 ms prima e 150 ms dopo la voce), dissolvenze di
      8 ms;
    - il picco va a 0,89 (-1 dBFS), alzando al massimo 3 volte, misurato sulla take che resta (una coda tagliata non
      conta); `RawPeak`, il picco di tutta la voce registrata, resta per gli avvisi;
    - l'attacco della voce va dove attacca l'originale. La correzione arriva al massimo a 0,75 s. Il ritardo si
      misura dal più vicino tra attacco e nucleo dell'originale (`refStarts`);
    - la take non supera l'originale più 0,25 s (`FVoxScene::PlayTail`), con 60 ms di dissolvenza;
    - «Troppo forte: abbassa il guadagno.» sopra 0,98 di picco, «Troppo basso: alza il guadagno.» sotto 0,07.
  - `FVoxVoiceAnalysis` è il rilevatore dell'attacco di `analysis.js` (16 kHz, fotogrammi da 10 ms: `voiceStart`,
    `voiceOnset`). Dà gli stessi tempi del 2D: se cambia di là, cambia di qui, e i valori in `TakeTests.cpp` si
    rigenerano con `test/onset-check.mjs`.
  - Le righe del registro cominciano con `take:` e `take-prova:`. Comando della console:
    `Vox.Take [numero o chiave] [battuta=<numero o id>] [finto=<ritardo in s>] [ascolta] [muta] [esci]`; lo lancia
    `Tools/take.ps1`, che mette la take in `Saved/Take/<pack>/<battuta>.wav`.
- **Take in rete** (compito 012).
  - Le regole dei pezzi sono quelle di VoxShow 2D 0.8.39 (`takeupload.js`, `takePiece`), in `Net/VoxPieces.h`, senza
    rete:
    - `FVoxPieceSender` manda: al massimo 64 KB in viaggio senza conferma; una conferma che non arriva entro 5 s più
      la misura del pezzo a 16 KB/s fa chiedere a che punto si è; dopo 4 minuti l'invio è fallito. Dopo una caduta
      della linea la prima cosa è la domanda (un pezzo vuoto), e finché non ha risposta (o non scade) non parte
      nessun byte; poi si riprende dai byte che l'host ha di fila;
    - `FVoxPieceInbox` è chi riceve: file da `MinBytes` a `MaxBytes` (per le take 44 byte – 30 MB), pezzi fino a
      64 KB, al massimo 4 invii aperti per
      giocatore, un invio fermo da 15 minuti si dimentica. Le conferme degli invii finiti stanno a parte (le ultime
      64 per giocatore) e non tolgono il posto a quelli aperti. Un pezzo ripetuto non fa danni; a file completo la
      risposta (`FVoxPieceReply`: byte di fila, fatto, rifiuto, errore, impronta, misura) è sempre la stessa.
  - `AVoxFileLink` è la via: un attore per giocatore, che riceve solo il suo PC, creato da `AVoxGameMode::PostLogin`.
    Porta l'id della serata (`GetEvening`, un GUID dell'host, replicato una volta all'inizio); senza id la via non
    si apre. I pezzi viaggiano lì e non sul PlayerController: `ServerTakePiece(Upload, Clip, Size, Seq, Offset,
    Data)` e `ClientTakeReply(Upload, Seq, Reply)`.
  - `UVoxTakeMail` (sottosistema della GameInstance) è chi usa tutto questo:
    - sul PC di chi doppia, `Send(battuta, WAV)` e `OnSent`. Una take nuova della stessa battuta prende il posto di
      quella ancora in viaggio. Una take va solo alla serata in cui parte (`GetSendEvening`: quella della via, o
      l'ultima se la via è appena caduta): se la linea cade aspetta, e quando si rientra in quella serata riprende;
      in un'altra serata, anche allo stesso indirizzo, non manda un byte. Senza nessuna serata alle spalle fallisce
      subito;
    - sulla linea passa `FVoxLine` (`Net/VoxLine.h`, compito 016): al massimo metà di `CurrentNetSpeed`, mai tanto da
      saturare la connessione (con la connessione satura il motore butta i pacchetti della voce), e la velocità di
      `FVoxLineRate`, che si regola sul ritardo delle conferme come LEDBAT (RFC 6817): sale finché la coda resta
      sotto i 60 ms, scende di un quarto quando la supera. Un pezzo va da 512 byte a 16 KB, secondo la velocità e lo
      spazio che la connessione ha in quel giro. Il motore lascia correre una connessione fino a 1 MB/s
      (`DefaultEngine.ini`; di base erano 100 KB/s);
    - sull'host, `Policy` decide chi può mandare cosa (vuoto: va bene; per ora tutto), e `FVoxTake::CheckWav` che sia
      un WAV vero (RIFF/WAVE con le misure giuste, PCM a 16 bit, mono o stereo, 8–192 kHz, almeno 10 ms di campioni
      tutti presenti): se no «WAV non valido (motivo)», e non si salva niente. Una take arrivata va in
      `Saved/Serata/Take/<impronta BLAKE3, 40 cifre>.wav` e in `AVoxPlayerState::GetTakes()` (`FVoxTakeArrived`:
      battuta, impronta, byte; una per battuta), replicato a tutti; poi `OnArrived`. L'host se le ricorda per
      `PlayerKey` (l'id unico del giocatore) e le rimette nello stato di chi rientra. Una serata nuova le dimentica e
      ha un id nuovo (`NewEvening`, chiamato da `AVoxGameMode::InitGame`, prima che entri chiunque: anche il
      giocatore dell'host). `SimulateLinkLost` è solo per le prove.
  - Le righe del registro cominciano con `take-rete:` e `take-rete-prova:`. Comando della console:
    `Vox.ProvaTakeRete [host] [esci]`; lo lancia `Tools/rete.ps1 -SoloTake`.
- **Serata** (compito 015).
  - Le regole sono quelle della sala di VoxShow 2D 0.9.6 (`server.js`: `selectPack`, `claim`, `startDubbing`, `done`,
    `maybeAllDone`, `toLobby`), con una differenza: si doppia tutti insieme e non a turni. Stanno in `FVoxEvening`
    (`Game/VoxEvening.h`), senza rete, e le tiene l'host (`AVoxGameMode`). Ogni richiesta risponde vuoto se va bene,
    altrimenti il perché in italiano.
  - Le fasi (`EVoxEveningPhase`): **Attesa** (scena e cast), **Doppiaggio** (ognuno le sue battute), **Montaggio**
    (si aspettano le take in viaggio, al massimo 90 s, e chi è uscito, 60 s), **Rullo** (l'host ha tutte le take che
    arriveranno).
  - La scena è `FVoxEveningScene::FromPack`. La sua impronta viene da battute, tempi al millesimo e personaggi, non da
    titolo o cartella; ogni PC dice se ce l'ha (`HoLaScena`). Al via ogni battuta va a chi ha il primo dei suoi
    personaggi (`FVoxEveningView::Assign`, `LinesOf`); chi entra durante il doppiaggio guarda.
  - Lo stato che vedono tutti è `FVoxEveningView`, replicato da `AVoxGameState::GetEvening()`: fase, scena, giocatori
    (chiave `UVoxTakeMail::PlayerKey`, se c'è, se ha la scena, battute, take arrivate, finito), cast, battute, rullo
    (battuta → impronta della take, vuota se resta l'originale), fine del timer, giro, `Rev`.
  - Le richieste vanno all'host con `AVoxPlayerController::ServerEvening(EVoxEveningAsk, A, B, N)`; un errore torna con
    `ClientEveningNotice`. Sul PC di chi gioca le manda `UVoxEveningClient` (`Ask`, `RequestDone`, `GetMyLines`,
    `FindScenePack`), che dice anche all'host se la scena c'è e manda «ho finito» solo quando le take di questo PC
    sono tutte all'host. L'interfaccia del computer della stanza userà queste funzioni.
  - Le take: la `Policy` di `UVoxTakeMail` è `FVoxEvening::TakeRefusal` («il doppiaggio non è cominciato», «questa
    battuta non è tua», «il doppiaggio è terminato»). Un giro nuovo dimentica le take (`UVoxTakeMail::ForgetTakes`),
    ma la serata resta la stessa.
  - Le righe del registro cominciano con `serata:` (sull'host) e `serata: qui:` (su ogni PC). Comandi della console:
    `Vox.Serata`, `Vox.Scena`, `Vox.Prendo`, `Vox.Lascio`, `Vox.Assegna`, `Vox.Via [minuti]`, `Vox.Finito [no]`,
    `Vox.Chiudi`, `Vox.InAttesa`. La prova è `Vox.ProvaSerata [host] [esci]` con `-VoxPacks=<cartella>`; la lancia
    `Tools/rete.ps1 -SoloSerata`.
- **Scena agli ospiti** (compito 016).
  - Come in VoxShow 2D 0.9.6 (`server.js`: i file della scena per impronta; `localpack.js`: quello che c'è già non si
    scarica), ma sulla connessione del gioco: `UVoxSceneMail` (GameInstance), sulla via di ogni giocatore
    (`AVoxFileLink`), con i pezzi del 012 nell'altra direzione.
  - L'host: quando la serata ha una scena nuova (`AVoxGameMode::PushEvening`), `HostScene(pack)` la prepara subito:
    l'elenco dei file del pack con misura e impronta BLAKE3 (`FVoxSceneManifest`, `FVoxSceneFile`; senza
    `dub_video.ogv` e i file di sistema, al massimo 400), il video già convertito e muto come `dub_video.mp4` (lo stesso
    MP4 della scena dell'host) e, se il pack non ha la musica, il suono del video come `dub_video.m4a` (AAC 192k, in
    `Saved/Cache/Audio/`). Lo stesso file va a tutti da una copia sola, mappata dal disco (`FVoxPieceBytes::Open`); a
    ogni ospite al massimo 4 file insieme, alla velocità della sua linea (`FVoxLine`). Chi esce si aspetta 15 minuti:
    se rientra, i file a metà riprendono da dove erano, ma solo dopo che ha detto cosa gli manca ancora.
  - L'ospite: `UVoxEveningClient` chiama `Want(impronta, titolo)` quando la scena scelta non c'è su questo PC (solo in
    rete e a pack letti), e dice all'host a che punto è (`HoLaScena` con N da 0 a 100,
    `FVoxEveningPlayer::SceneLoad`, -1 se non arriva). `UVoxSceneMail` chiede l'elenco (finché l'host la prepara, a
    che punto è), controlla ogni nome e misura, e cerca quello che c'è già: i file arrivati prima, quelli uguali per
    nome, misura e impronta nei pack di questo PC (prima quelli con lo stesso titolo), e lo stesso video di partenza
    (`SourceHash`, `SourceSize`), che allora converte da sé. Il resto lo chiede all'host. Ogni file arrivato si
    controlla con la sua impronta e si scrive in un altro thread, in `FVoxPacks::ArrivingDir()/<impronta>/`; se non
    torna si richiede (al massimo 3 volte). A scena completa la cartella passa in `ReceivedDir()/<impronta>/`, i pack
    si rileggono e la serata la trova: stessa impronta. Uscire e giocare da soli non la ferma; la ferma solo l'host
    che toglie la scena o ne sceglie un'altra.
  - RPC sulla via: `ServerSceneAsk(Print)`, `ClientSceneManifest(Manifest)`, `ServerSceneWant(Print, Names)` (vuoto:
    niente più), `ClientScenePiece(Upload, "<impronta>/<file>", Size, Seq, Offset, Data)`,
    `ServerSceneReply(Upload, Seq, Reply)`. I file sull'ospite vanno da 1 byte a 1 GB; un nome che arriva da un altro
    PC non ha cartelle né caratteri strani (`UVoxSceneMail::IsSafeName`).
  - Le righe del registro cominciano con `scena-rete:` e `scena-rete-prova:`. La prova è
    `Vox.ProvaScenaRete host` o `Vox.ProvaScenaRete cade|gia|simile [esci]`, con `-VoxPacks=` e `-VoxSceneDir=`; la
    lancia `Tools/rete.ps1 -SoloScena`.
- **Rullo e cinema** (compito 021).
  - Come il «Guarda» di VoxShow 2D 0.9.6 (`watch.js`: il suono fa da orologio, il video lo segue, tre bip prima dello
    zero; `server.js`: `enterWatchPrep`, `watchReady`, `startWatch`, `replay`; `net.js`: l'orologio del server): il
    montaggio non fa un file, ogni PC suona video e take a tempo e tutti partono allo stesso istante dell'host.
  - Le take restano anche su chi le registra: `UVoxTakeMail::Send` ne tiene una copia in `TakeDir()` con il nome
    della sua impronta (`TakeHash`: le prime 40 cifre del BLAKE3, come sull'host; `TakeFile(impronta)`).
    `-VoxTakeDir=` cambia la cartella (le prove con due istanze sullo stesso PC).
  - La fase nuova **Proiezione** viene dopo il Rullo. Il rullo ha un'impronta (`FVoxEveningView::ReelPrint`, 24
    cifre, da giro, scena e coppie battuta → take). Ogni PC dice all'host quanto è pronto (`HoIlRullo`, A = impronta
    del rullo, N da 0 a 100, `FVoxEveningPlayer::ReelLoad`, -1 se non si sa). L'host monta il rullo (`Proietta`): si
    parte quando ogni PC presente è a 100, o dopo `ShowWaitSeconds` (60 s) senza chi non lo è, che entra in corsa.
    `FVoxEveningView::ShowStart` è l'istante dello zero sull'orologio dell'host (`FPlatformTime::Seconds` dell'host,
    3,5 s dopo la partenza: i bip), 0 se non va; `ShowPlay` cambia a ogni partenza e a ogni stop; `bShowWaiting`
    mentre si aspetta. `Rivedi` riparte da capo, ma non mentre la prima partenza aspetta; `Ferma` ferma; `InAttesa`
    dimentica rullo e proiezione.
    `FVoxEvening::ShowClock` sostituisce l'orologio nei test.
  - L'orologio dell'host: `UVoxHostClock` (GameInstance) manda un ping al secondo sulla via (`ServerClockPing(Sent)`,
    `ClientClockPong(Sent, Host)`, non affidabili). `FVoxClockSync` tiene gli ultimi 30 ping e prende il più veloce (a
    pari velocità il più recente): lo scarto si sposta al massimo di 15 ms a ping, salvo il primo e i salti oltre
    mezzo secondo. `ToLocal(istante dell'host)` dà l'istante su questo PC; sull'host, o da soli, è lo stesso.
    Un ospite appena entrato non lo sa finché non torna il primo ping (`IsSynced`).
  - Le take del rullo passano dalla via della scena (016): l'host le offre con `UVoxSceneMail::HostReel(impronta del
    rullo, impronte delle take)` (lo chiama `AVoxGameMode::PushEvening`), i file sono `<impronta>.wav` presi da
    `TakeDir()`; un ospite le chiede con `WantReel` (quelle che non ha in `TakeDir()`, controllate con l'impronta in
    un altro thread) e `ServerSceneWant(impronta del rullo, nomi)`, senza elenco. Ogni take arrivata si controlla
    con il suo nome e si scrive in `TakeDir()`; se non torna si richiede. `NotNeededReel` ferma tutto.
    `GetReelProgress`, `GetReelState`, `GetReelFromHost`. Se il rullo arriva prima del collegamento dei file, un
    ospite aspetta il collegamento (host o ospite lo dice la partita, non la via).
  - Ogni take si scrive con `UVoxTakeMail::StoreTake(byte, impronta)`: prima in un file a parte, poi al suo posto,
    sostituendo un file con lo stesso nome ma altri byte; vale solo se alla fine nel file c'è proprio quella take
    (`IsTakeStored`). Lo usano l'host quando arriva, la copia di chi la manda e l'ospite quando arriva il rullo.
  - La scena del cinema, e quella che un PC dice di avere, è quella dell'host così com'è
    (`UVoxEveningClient::FindScenePack`): sull'host il pack scelto (`Scene.Key`); su un ospite un pack di qui uguale
    all'elenco dell'host file per file (`UVoxSceneMail::SameAsHost`: gli stessi file usati con misura e impronta e lo
    stesso video), se no quella messa insieme dall'host (016, chiave `FVoxPacks::ReceivedKey(impronta)`). Un ospite
    chiede quindi l'elenco anche quando ha un pack con le stesse battute (`Want`). Se l'host non lo può fare
    (`GetFetchHostError`), l'ospite usa il pack di qui e lo scrive nel registro.
  - Il cinema su ogni PC è `UVoxCinema` (sottosistema del mondo): segue la serata da solo, prende le take, prepara la
    scena con le take al posto degli originali (`FVoxScene::Prepare`, con i tre bip a -3, -2, -1 s: 1 kHz, 0,1 s),
    dice a che punto è (`GetReelLoad`: le take fino a 90, 100 a scena pronta) e fa partire lo schermo con
    `AVoxScreen::StartAtTime(istante locale dello zero)`: il suono si aggancia all'orologio al primo blocco che la
    scheda audio chiede (`FVoxSceneClock::RestartAt`), il video lo segue come nella stanza. Ogni secondo, se la scena
    è più di 80 ms lontana dall'orologio dell'host, riparte al punto giusto. Lo schermo va su un attore con il tag
    `VoxCinemaSchermo` (larghezza = scala X in metri), se no sulla parete in fondo alla stanza `projector`, se no
    davanti a chi gioca. Il video si apre a ogni partenza se lo schermo non l'ha aperto senza errori
    (`AVoxScreen::HasVideo`).
  - Righe del registro: `orologio:`, `cinema:`, `scena-rete:` (il rullo), `cinema-prova:`. Comandi: `Vox.Proietta`,
    `Vox.Rivedi`, `Vox.Ferma`. La prova è `Vox.ProvaCinema host` o `Vox.ProvaCinema [esci]`, con `-VoxPacks=` e
    `-VoxTakeDir=` e il suono acceso (muto con `au.LinearGainScalarForFinalOutut 0`); la lancia
    `Tools/rete.ps1 -SoloCinema`.
- **Doppiaggio nella stanza** (compito 025).
  - Come il doppiaggio di VoxShow 2D 0.9.6 (`dubbing.js`: `recStart`, `recStop`, `playOriginal`, `playMine`, `goNext`,
    `goPrev`, `dropTake`; i tasti R, O, P, Invio, frecce, Backspace), ma nella stanza: ognuno ha la sua stanza di
    doppiaggio, con uno schermo, un'asta col microfono e un cartello.
  - La stanza: `FVoxEveningPlayer::Room` (id della stanza, vuoto se nessuna) e `FVoxEveningView::RoomOwner(stanza)`
    (chi ce l'ha ed è presente). La chiede `EVoxEveningAsk::Stanza` (A = id, vuoto per lasciarla) e la decide l'host
    con `FVoxEvening::TakeRoom`: una stanza a testa; la stanza di chi c'è non si prende («la stanza … è di …»); chi è
    uscito la tiene finché un altro non la prende. L'host accetta solo le `AVoxRoom` con `Kind` `dubbing`. Chi entra
    in una stanza libera la prende da sé (`UVoxDubbing`, al massimo una richiesta ogni 2 s); la targhetta della porta
    dice l'etichetta e sotto il nome, accorciato oltre 14 lettere (`AVoxDoor::ShowPlate`, «Stanza 2\nNome»); le porte
    della casa non hanno l'etichetta (il numero è sulla targa di Astra) e la targhetta dice solo il nome.
  - La postazione è `AVoxDubStation` (`Scene/VoxDubStation.h`), con `RoomId`: lo schermo (`GetScreenTransform`, largo
    `ScreenWidth`), la capsula del microfono (`GetCapsule`), il posto di chi doppia (`GetDubberSpot`), la
    distanza da cui il microfono si usa (`MicReach`, 150 cm, `IsAtMic`) e il cartello (`SetSign`). Il cartello è un
    `FVoxDubSign` in quattro parti: `Title` (battuta e personaggio), `Body` (la frase e il tempo), `State` (lo stato
    della take nel colore `StateColor`, con gli avvisi) e `Keys` (solo i tasti che servono adesso); la
    postazione lo dispone su un pannello scuro, un modello vero lo può mostrare come vuole. Il gioco mette una
    postazione in ogni stanza di doppiaggio che non ne ha una nella mappa:
    - negli studi della casa di Astra (024) usa i suoi oggetti (`FindStudioParts`, `FitStudio`): l'unico
      `SM_Schermo` e l'unico `SM_Microfono` dentro il volume della stanza. Il video va sul telo (240 × 135 cm nel
      modello, col centro a 70 cm dall'origine e la faccia 3,57 cm davanti, per la scala del componente;
      `ScreenWidth`, `ScreenMaxHeight` e `AVoxScreen::SetMaxHeight`). La capsula è quella di `FVoxBoom::VoiceTarget`
      (nello spazio della testata del microfono, a (−29,1; −2,5; 86)); chi doppia sta 40 cm dietro la capsula,
      rivolto allo schermo. Il cartello è una striscia appoggiata a terra sotto il telo, inclinata di 22° verso la
      parete e larga quanto il telo: titolo e frase a sinistra, stato e tasti a destra. L'asta semplice non si vede.
      Se Astra cambia il telo o la testata del microfono, vanno cambiate anche queste misure;
    - altrove, in una mappa senza arredi, una postazione semplice contro la parete lontana dalla porta (`PlaceIn`),
      con l'asta di forme semplici e il cartello accanto al quadro.

    Con `-VoxDemo` il gioco non ne mette.
  - Il registratore è `FVoxDubDesk` (`Game/VoxDubDesk.h`), senza mondo: le battute di questo PC in ordine, quella
    corrente, lo stato della take di ognuna (`EVoxDubTake`: nessuna, registro, elaboro, da inviare, invio, inviata,
    invio fallito), «ho finito». Una take rifatta che non si fa lascia quella di prima; Backspace scarta solo una take
    nuova (torna quella all'host, se c'era); le frecce e Invio aspettano la fine della take; Invio manda la take da
    inviare o fallita e va avanti, all'ultima battuta dice «ho finito»; tornare indietro o registrare lo ritira.
  - Il doppiaggio su ogni PC è `UVoxDubbing` (sottosistema del mondo): in Doppiaggio, e in Montaggio finché non si ha
    finito, prepara la scena della stanza con `FVoxScene::PrepareNow` senza le battute di questo PC (gli originali
    li legge a parte, per O), accende lo schermo sulla postazione della sua stanza e mostra ogni battuta da
    `FVoxScene::PreRoll` prima. R registra con `FVoxTakeRecording` dal microfono (o da `FakeVoice`) solo a meno di
    `MicReach` dalla capsula; O e P suonano la scena con l'originale o la take, fino a `FVoxScene::PlayTail` dopo la
    battuta; Invio manda con `UVoxTakeMail::Send`. Lo stato dell'invio viene da `UVoxTakeMail` (con l'impronta), e una
    take già all'host da prima (`AVoxPlayerState::FindTake`) conta come inviata. «Ho finito» va all'host con
    `UVoxEveningClient::RequestDone` (che aspetta le take in viaggio), il ritiro con `RequestNotDone`. In Montaggio la
    registrazione si ferma e le take da inviare partono da sole.
  - I tasti (`AVoxPlayerController`, azioni `Registra`, `Originale`, `TuaTake`, `Invia`, `BattutaPrima`,
    `BattutaDopo`, `Scarta`) valgono solo nella propria stanza, a menu chiuso.
  - Righe del registro: `stanza:` e `stanza-prova:`. Comandi: `Vox.Stanza <id>|lascio`,
    `Vox.Doppia registra|originale|mia|invio|indietro|avanti|scarta`. La prova è `Vox.ProvaStanza host` o
    `Vox.ProvaStanza [esci]`, con `-VoxPacks=` e `-VoxTakeDir=` e il suono acceso ma muto; la lancia
    `Tools/rete.ps1 -SoloStanza`. `Vox.ProvaStanza foto [esci]` fa cinque foto della stanza in `Saved/Foto/Stanza`
    (al microfono, dall'ingresso, la porta, mentre registra, con la take pronta); la lancia `Tools/foto.ps1 -Stanza`.
- **Il computer della stanza** (compito 026).
  - Ogni stanza di doppiaggio con un solo `SM_Computer` dentro il volume ha un `AVoxComputer` (`Scene/VoxComputer.h`).
    Lo mette ogni PC per sé, con le postazioni (`AVoxComputer::Furnish`, da `UVoxDubbing::MakeStations`): non si
    replica, mostra lo stato della serata di quel PC e manda le richieste con `UVoxEveningClient`.
  - Lo schermo è un `UWidgetComponent` di 1600 × 900 pixel sul vetro del modello: 60 × 33,75 cm, centro a
    (0; 3,1; 31) nel modello in Unreal, rivolto verso +Y, 0,5 cm davanti al vetro (copre le scritte che ci disegna
    `VoxDemoRoom` nello studio 1, a 0,275 cm). Senza un socket `Schermo` nel modello il computer usa questi numeri; se
    Astra sposta il vetro, vanno cambiati in `VoxComputer.cpp`.
  - I colori dello schermo sono quelli dei token: la vista del computer ha l'esposizione manuale a 1, senza curva del
    tonemapper, bagliore, vignettatura e grana (misurato sulle foto: sfondo `#101C20`, ambra `#F9A22B` per `#F0A43A`).
  - Si usa con E guardandolo da meno di 220 cm, solo dalla stanza giusta: la propria, o una libera (la prima cosa che
    offre è prenderla). La vista va sullo schermo in 0,35 s, alla distanza che lo fa entrare tutto nella finestra
    (anche 21:9), il proprio corpo si nasconde, il mouse clicca sullo schermo e la rotella scorre gli elenchi. E, Esc o
    un passo riportano a camminare. Mentre lo si usa `AVoxPlayerController::IsMenuOpen()` è vero: non si guarda
    intorno, non si salta, i tasti del doppiaggio e la presa degli oggetti non valgono.
  - La pagina la scrive `VoxComputer::MakePage` (`Scene/VoxComputerPage.h`) senza mondo né widget, così i test la
    controllano tutta. Dice la fase e il timer, chi c'è e a che punto è, e offre pulsanti con un `Id` fisso: in attesa
    `scena:<pack>` (solo l'host), `personaggio:<nome>` per aprire un personaggio e `dai:<nome>:<giocatore>` per darlo
    (vuoto per toglierlo, solo l'host), `prendo:<nome>` e `lascio:<nome>` (gli altri), `timer:<minuti>` (0, 5, 10,
    15, 20, 30) e `via`; nel doppiaggio `finito`, `nonfinito` e `chiudi` (l'host); al rullo `proietta` e `inattesa`; al
    cinema `ferma`, `rivedi`, `inattesa`; in una stanza libera `stanza`. Un solo pulsante ambra (`bPrimary`) per
    pagina. Il via spento dice perché (manca la scena, chi non ce l'ha con la percentuale, nessun personaggio).
  - Il disegno è `SVoxComputerScreen` (Slate) con i token: intestazione con la fase e il timer, i giocatori, due
    colonne (scene e personaggi, o le proprie battute e gli altri), sotto il timer, una nota e i pulsanti.
  - Righe del registro: `computer:` (ogni clic: «clic su «etichetta» (id)») e `computer-prova:`. La prova è
    `Vox.ProvaComputer host` e `Vox.ProvaComputer [esci]` con `-VoxPacks=`; ogni scelta passa dallo schermo
    (`AVoxComputer::Click`: il puntatore va sul pulsante, preme e rilascia). I pulsanti scattano quando si preme
    (`EButtonClickMethod::MouseDown`): con il puntatore del mondo Slate perde il «sopra il pulsante» prima del
    rilascio. La lancia `Tools/rete.ps1 -SoloComputer`, con due finestre piccole (lo schermo si disegna solo con la
    scheda video) e un pack di prova con un video vero di 12 s.
    `Vox.ProvaComputer foto [esci]` fa quattro foto in `Saved/Foto/Computer`; la lancia `Tools/foto.ps1 -Computer`.
