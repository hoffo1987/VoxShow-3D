# 008 Pack di The Choicer Voicer: lettura e video convertito

Di: Claude · Stato: rivisto da Astra, corretto · Tappa: M1
Brief: «Pack e contenuti», «Cosa si porta da VoxShow 2D» (parser dei pack)

## Cosa
Il gioco trova da solo i dub pack già installati e li legge come VoxShow 2D: titolo, autori, clip, battute con i loro
tempi, personaggi, video, musica di sottofondo. Il video del pack (`dub_video.ogv`, Theora, che UE5 non riproduce)
si converte una volta sola in MP4 H.264 con ffmpeg e resta in cache, riconosciuto dall'impronta del contenuto.

Si porta in C++ `src/main/packs.js` di VoxShow 2D (0.9.6, `9be5e2b`), con le stesse regole e gli stessi casi limite,
e la parte di `src/main/media.js` che converte il video. Il lettore dei file di Godot c'è già (`FVoxGodotConfig`,
compito 003).

## Criteri (verificabili)
- [x] I pack del gioco originale (`%APPDATA%\YeahMaybe\ChoicerVoicer\game\packs_voice`) e quelli di VoxShow 2D
  (`%APPDATA%\VoxShow\game\packs_voice`) si leggono come in VoxShow 2D. Il confronto è con i valori di riferimento
  generati dal codice JS (`Tools/vettori_packs.js`): su pack finti, nel repository, e sui pack veri del PC.
- [x] Un video OGV diventa un MP4 H.264 fino a 1080p, senza audio se il pack ha la musica di sottofondo. La seconda
  volta arriva dalla cache, senza rifare la conversione.
- [x] ffmpeg si trova da solo nei posti in cui finisce davvero (accanto al gioco, winget, `C:\ffmpeg`, PATH...), come
  in VoxShow 2D; se manca, il messaggio dice come installarlo.
- [x] La conversione dice a che punto è, si ferma se ffmpeg resta bloccato, e su Windows 11 usa tutti i core (niente
  risparmio energetico su ffmpeg).
- [x] Comandi della console per le prove: l'elenco dei pack e la conversione di uno.

## Contratti usati
- `Source/VoxShowTests/Data/` (valori di riferimento generati da VoxShow 2D), `Saved/TestData/` (dati veri del PC).

## Domande
- Per l'utente, più avanti: ffmpeg va installato con il gioco (proposta 14, una build LGPL). Finché non si decide, il
  gioco usa quello che trova sul PC.

## Consegna

Ramo `claude/008-pack`, che parte da `main` (`28e5801`): non dipende dal 004. Provato sul PC dell'utente il
15 dicembre 2026.

**Cosa c'è**
- `FVoxPacks` (`Packs/VoxPacks.h`): `packs.js` di VoxShow 2D portato regola per regola.
  - `DefaultRoots()`: le cartelle dei pack di VoxShow 2D (origine `voxshow`) e del gioco originale (`originale`).
  - `LoadDubPack()`: una cartella con `dub_video.ogv` diventa un `FVoxDubPack`, con titolo, autori, sottotitolo,
    readme, icona, video, musica di sottofondo, clip (audio, immagine, testo, tempi, personaggi) e personaggi in ordine
    di prima battuta. Valgono anche i file vecchi (`_author.txt`, `_subtitle.txt`, `_icon.*`) e i tempi scritti in
    modo strano, convertiti come fa `Number()` in JavaScript.
  - `Scan()`: cerca fino a tre cartelle sotto quella di partenza e ordina per titolo come `localeCompare` in italiano
    (senza maiuscole e accenti). Le cartelle di uno stesso livello si leggono in parallelo.
  - La chiave di un pack è `<origine>:<cartella relativa>`, come in VoxShow 2D.
- `FVoxVideo` (`Packs/VoxVideo.h`): il video del pack per Unreal, cioè `transcodeVideo` di `media.js` con il profilo
  «host».
  - MP4 H.264 fino a 1080p (veryfast, CRF 18, un fotogramma chiave ogni 48 per saltare subito alle battute). Audio
    AAC solo se il pack non ha la musica di sottofondo.
  - La cache sta in `Saved/Cache/Video/`: `<impronta>.mp4` più `video_<chiave>.json`. La chiave viene dall'impronta
    BLAKE3 del video di partenza, quindi un pack riscritto o spostato non si riconverte. Le impronte già calcolate
    restano in `impronte.json` (percorso, dimensione, data).
  - Mentre converte dice a che punto è. Ferma ffmpeg se tace per 90 s (non conta il PC in sospensione).
  - Su Windows 11 toglie a ffmpeg il risparmio energetico (EcoQoS), che lo terrebbe sui core lenti.
  - In sottofondo (la scena dopo, mentre si gioca) gira a priorità bassa; se poi serve subito, torna normale.
  - Due richieste della stessa conversione sono lo stesso lavoro. I pezzi lasciati da un gioco chiuso a metà si
    tolgono dopo sei ore. Quando il gioco si chiude, ffmpeg si ferma.
  - ffmpeg si cerca come in VoxShow 2D: accanto al gioco, winget, `C:\ffmpeg`, Program Files, chocolatey, scoop, le
    cartelle «ffmpeg» in Download, Desktop e `C:\`, il PATH. Se manca, il messaggio dice di installarlo
    (`winget install ffmpeg`) o di sceglierlo con `Vox.Ffmpeg`.
- `UVoxPackSubsystem`: legge i pack all'avvio in un thread suo. Nel registro scrive
  `pack: 73 dub pack (3826 clip) in 0.62 s`. `PrepareVideo(pack)` dà il video pronto.
- Comandi della console:
  - `Vox.Pack`: l'elenco numerato dei pack, e dove sta ffmpeg;
  - `Vox.PackConverti <numero o chiave> [esci]`: con `esci` il gioco si chiude alla fine, per le prove da script;
  - `Vox.Ffmpeg [percorso | auto]`: sceglie ffmpeg, e la scelta resta in `GameUserSettings.ini`. Sulla riga di comando
    si sceglie con `-VoxFfmpeg=<percorso>`.
  - I comandi aspettano da soli la fine della lettura delle cartelle.
- Test nuovi:
  - `VoxShow.Pack.Scansione.Finti`: 7 pack finti con i casi limite, in `Source/VoxShowTests/Data/packs-finti.json`.
    Il test li scrive su disco e confronta il risultato con `packs-casi.json`, generato da VoxShow 2D.
  - `VoxShow.Pack.Scansione.Veri`: i pack veri del PC, se c'è `Saved/TestData/packs-reali.json`.
  - `VoxShow.Pack.Scansione.Numeri`: `Number()` di JavaScript.
  - `VoxShow.Pack.Video.Conversione`: la conversione vera, con un video Theora fatto al momento da ffmpeg.
- `Tools/vettori_packs.js [cartella di VoxShow 2D] [--pack-reali]`: rigenera i valori di riferimento.

**Verificato**
- `build.ps1 -Gioco`: `build: OK, VoxShowEditor e VoxShow Development`. `test.ps1`: `test: OK, 10 su 10`.
- Pack finti: 7 su 7 uguali a VoxShow 2D (`9be5e2b`), compresi gli avvisi.
- Pack veri del PC: 73 su 73 uguali, con 3826 clip, tempi, personaggi e ordine. La lettura dura 0,46 s quando il disco
  li ha già letti. La prima volta dopo una build arrivava a 14 s, prima della lettura in parallelo. Dopo non l'ho
  rimisurata a freddo.
- Video di prova, 2 s di Theora a 1600×1200:
  - diventa 1440×1080 H.264 senza audio in 0,3 s, con l'avanzamento fino a 1;
  - con l'audio dà un file a parte, AAC;
  - la seconda volta viene dalla cache, anche copiato in un'altra cartella con un'altra data;
  - gli errori sono in italiano: ffmpeg che manca, video rotto (senza pezzi lasciati), video che non c'è.
- Nel gioco (`UnrealEditor -game -nullrhi -nosteam`):
  - `Vox.Pack` elenca i 73 pack;
  - `Vox.PackConverti 9 esci` converte un video di 119 s in 11,2 s (10,6 volte il tempo reale), 1920×1080 H.264 di
    42 MB, con l'avanzamento dal 10 al 90%;
  - poi il gioco esce con 0.

**Cosa resta fuori**
- Far vedere l'MP4 in Unreal e far sentire le clip a tempo: compito 009.
- Il blocco di 90 s non ha una prova automatica, perché servirebbe un ffmpeg finto che si ferma. È la stessa logica di
  VoxShow 2D.
- ffmpeg dentro il gioco: proposta 14, la decide l'utente. Finché non c'è, il gioco usa quello che trova sul PC.
- Mandare il video agli ospiti che non hanno il pack: compito 016 (l'011 è andato al personaggio, decisione 23; il 013 è la sala prove di Astra, il 014 il suo studio).

**Note**
- Le impronte sono BLAKE3, non SHA-256 come in VoxShow 2D. La cache dei video quindi non si condivide con il gioco
  2D, che ha la sua.
- `packs-finti.json` è l'unico file di `Source/VoxShowTests/Data/` scritto a mano: descrive i pack finti, file per
  file. `packs-casi.json` si genera.
- Dopo la consegna: `Vox.Pack` e `Vox.PackConverti` lanciati mentre si leggono le cartelle usavano dati già liberati
  (chi aspettava si toglieva dalla lista degli avvisi mentre girava). Ora aspettano con `WhenReady`, che fa partire
  il comando dopo la lettura; provato lanciandoli tutti e due all'avvio del gioco.
- Dopo la revisione di Astra:
  - **Due copie dello stesso video convertite insieme** (due pack, cache vuota) lanciavano due ffmpeg sullo stesso
    pezzo. Ora la conversione si fa una volta per cartella di cache e ricetta, e chi aspetta rilegge l'indice.
    Provato con due `ConvertAsync` insieme: lo stesso MP4, uno dei due dalla cache, nessun pezzo lasciato.
  - **La lettura della durata non aveva limite**: un ffmpeg piantato lì bloccava la conversione e `CancelAll`. Ora
    passa dallo stesso controllo della conversione (90 s, `StallSeconds`) e si ferma con `CancelAll`. Provato con un
    ffmpeg finto (`.cmd`) che non risponde: si ferma al limite (2 s nella prova) e, chiudendo il gioco, subito.
  - **Altezza dispari** (es. 640×359): libx264 la rifiutava. Ora si arrotonda al pari (`ceil(min(1080,ih)/2)*2`):
    provato, esce 642×360. Il nome nella cache non cambia: i video già convertiti restano buoni.
  - `test.ps1` 10 su 10. Il riferimento dei pack veri (`Saved/TestData/packs-reali.json`) va rifatto quando si
    aggiungono pack: `node Tools/vettori_packs.js <cartella di VoxShow 2D> --pack-reali` (oggi 74).
- Nel rapporto dei test può comparire l'avviso `LogHttp … generate_204`: è un controllo di rete dell'editor che scade
  mentre un test tiene fermo il thread principale. Non viene dal nostro codice.
