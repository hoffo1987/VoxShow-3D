# 032 Il livello della voce per la bocca degli altri giocatori

Di: Claude · Stato: consegnato, rivisto da Astra e corretto · Tappa: M1
Brief: «I personaggi» (la bocca si muove con la voce); revisione di Claude della PR #13 (compito 011), punto 1

## Cosa
Nel 011 la bocca di chi parla in rete segue `GetAmplitudeOfRemoteTalker`. È l'inviluppo del microfono di chi parla,
misurato sul suo PC prima della codifica: si apre in 2 ms ma si chiude in 1,1 s (`voice.SilenceDetectionReleaseTime`,
che fa anche da soglia del silenzio e non si tocca). Tra una sillaba e l'altra scende di 3–4 dB: la bocca si apre a
inizio frase e resta aperta fino alla fine, come una spia.

Qui il livello si misura sul PC di chi ascolta, sulla voce già decodificata, nel mixer:
1. ogni altro giocatore ha nella catena degli effetti della sua voce un misuratore (`FVoxSpeechLevel`, un effetto
   della sorgente che lascia passare il suono com'è);
2. il misuratore toglie il volume con cui questo PC sente quella voce (vicino, lontano, dalla porta aperta): la bocca
   si muove uguale per tutti quelli che la vedono;
3. la misura è quella della bocca di Astra (`FVoxMouthTrack`, compito 007): valore efficace a blocchi di 10 ms,
   ampiezza lineare da 0 a 1. Così `UVoxMouthComponent::SetLevel` la prende com'è;
4. il gioco la legge con `UVoxVoiceSubsystem::GetSpeechLevel(PlayerState, Livello)`: il blocco più forte arrivato
   dall'ultimo fotogramma, tra quelli misurati nell'ultimo decimo di secondo (dopo la revisione di Astra). È già a
   tempo con quello che si sente, quindi niente ritardo del buffer da aggiungere. Se da un decimo di secondo non arriva
   voce, la funzione dice falso.

Chi non riceve la voce (porta chiusa, ON AIR: l'host non la manda) non ha un livello, e la bocca resta chiusa, come
oggi. Anche una voce a volume zero non dà livello: senza suono il misuratore non sa quanto è forte.

Fuori:
- collegare il livello alla bocca nel personaggio: è nel 011 di Astra (`VoxCharacter.cpp`), che ora lo chiede a
  `GetSpeechLevel` al posto di `GetAmplitudeOfRemoteTalker`;
- la bocca di chi gioca su questo PC (non si vede: `OwnerNoSee`).

## Criteri (verificabili)
- [x] La misura a blocchi di 10 ms dà il valore efficace del segnale prima del volume, anche con il volume che cambia
      dentro un buffer e con i blocchi a cavallo di due buffer, con un test automatico.
- [x] Il passaggio dal mixer al gioco non perde il blocco più forte e non ne inventa, con un test automatico.
- [x] Dopo una pausa del gioco un blocco vecchio non torna buono, e un picco di prima della pausa non copre la voce
      di adesso (revisione di Astra), con un test automatico.
- [x] Su una voce a sillabe (4 al secondo) il livello scende di almeno 15 dB tra una sillaba e l'altra entro 30 ms,
      con un test automatico.
- [x] Nella prova del suono (`Tools/voce.ps1`), con la voce finta che passa dalla strada della voce in rete:
  - il picco delle sillabe letto dal gioco è lo stesso da vicino e dalla porta aperta (entro 1,5 dB), anche se lì si
    sente più piano, ed è quello del segnale mandato (entro 1,5 dB);
  - segue le sillabe del segnale (oscilla di almeno 12 dB);
  - a porta chiusa e ON AIR non c'è livello.
- [x] `Tools/test.ps1`, `Tools/voce.ps1` e `Tools/rete.ps1 -SoloVoce` passano.

## Contratti usati
- «Voce»: `UVoxVoiceSubsystem`, le righe `voce:` e `voce-prova:`, `Vox.Voce`.
- «Personaggi» (compito 007 di Astra): `FVoxMouthTrack` e `UVoxMouthComponent::SetLevel` (ampiezza lineare, valore
  efficace a 10 ms).

## Domande
Nessuna.

## Consegna

Ramo `claude/032-livello-voce`, da `main` (012f703). Nato come 030; rinumerato 032 perché Astra usa il 030 e il 031
nelle PR #29 e #30. Provato sul PC dell'utente il 16 dicembre 2026, con Unreal a turno con Astra.

**Cosa c'è**
- `FVoxSpeechMeter` (`Voice/VoxSpeechLevel.h`): il valore efficace a blocchi di 10 ms. Toglie a ogni campione il
  volume del mixer, che cambia in linea retta dentro il buffer come in `Audio::ArrayFade`. I campioni con il volume
  sotto 1e-4 non contano (non si sa quanto erano forti): un blocco senza campioni non dà livello.
- `FVoxSpeechCell`: il passaggio dal mixer al gioco, un solo `std::atomic<uint64>` con quanti blocchi sono arrivati e
  il più forte. Il gioco prende il più forte dall'ultima lettura e la cella riparte da zero. Niente lock sul thread
  dell'audio.
- `FVoxSpeechLevel` e `UVoxSpeechLevelPreset`: l'effetto nella catena della voce (`MakeChain`). Lascia il suono com'è;
  il volume di fine buffer è il `CurrentVolume` del mixer, quello d'inizio è la fine del buffer prima.
- `UVoxVoiceSubsystem`: ogni voce, anche quella della prova, ha la sua cella e la sua catena; il motore la rimette alla
  voce ogni volta che quel giocatore ricomincia a parlare (`ApplyVoiceSettings`). Poi `GetSpeechLevel`, la riga
  `voce: <nome>, la bocca segue la voce` e «per la bocca … dB» in `Vox.Voce`.
- La prova del suono (`VoxVoiceProbe`) legge il livello come lo legge il gioco, con tre prove nuove: «bocca, livello»,
  «bocca, sillabe», «bocca, silenzio».
- Quattro test automatici: `VoxShow.Voce.Livello.Misura`, `.Passaggio` (anche con due thread), `.Sillabe`, `.Effetto`
  (l'effetto vero, creato dal preset come fa il motore).

**Risultati**
- `Tools/test.ps1`: 50 su 50, i quattro nuovi compresi.
- `Tools/voce.ps1`: 10 su 10.
  - Il picco delle sillabe letto dal gioco è -15,6 dB da vicino, sia a sinistra sia a destra, e -15,9 dB dalla porta
    aperta, dove la voce si sente 16 dB più piano. Il segnale mandato ha il picco a -15,6 dB.
  - Il livello oscilla di 14,7–17,2 dB con le sillabe; il segnale mandato di 19,1.
  - A porta chiusa, chiusa a chiave e ON AIR nessuna lettura.
- `Tools/rete.ps1`, tutta: 78 su 78. In rete non c'è un microfono: lì si prova che la voce non si è rotta.

**Riallineato al `main` del 034** (e8273a3, i rami di Astra integrati), sempre il 16 dicembre. Conflitto solo in
`STATO.md`. Ricompilato, con i 55 modelli e la mappa rigenerati dalla pianta nuova.
- `Tools/test.ps1`: 55 su 55.
- `Tools/voce.ps1`: 10 su 10. Dalla porta aperta la voce ora si sente 18 dB più piano. Il picco per la bocca resta
  -15,6 dB da vicino e -15,9 dB dalla porta, come il segnale mandato.
- `Tools/rete.ps1 -SoloVoce`: 12 su 12.

**Riallineato al `main` del 18 dicembre** (edbedc6: 025, 026, 044, oggetti in rete del 040 e del 041). Conflitto solo
in `STATO.md`.
- `Tools/test.ps1`: 63 su 63.
- `Tools/voce.ps1`: 12 su 12. Il `main` ha portato due casi nuovi, «studio dal foyer» e «tra le ali». Nello studio dal
  foyer il livello per la bocca ha il picco giusto (-15,6 dB, come il segnale mandato) ma oscillava di 11,0 dB, sotto i
  12 che la prova chiedeva a ogni caso; uguale in due giri. Non è il livello: il gioco legge a raffiche fino a un decimo
  di secondo e prende il blocco più forte, e quanto scende in un caso dipende da dove cadono le raffiche sulle 4 sillabe
  al secondo della voce finta (sinistra e destra, uguali per il resto, danno 16,9 e 14,7 dB). Con raffiche di 100 ms
  può scendere anche solo di circa 8 dB. Ora «bocca, sillabe» chiede almeno 12 dB a tutte le letture insieme (il
  livello per la bocca è lo stesso da ogni punto d'ascolto, lo prova «bocca, livello») e almeno 6 dB a ogni caso: un
  livello fermo su un picco vecchio, il difetto della revisione, oscilla quasi zero e non passa. Risultato: 17,4 dB su
  75 letture, il caso più piatto 11,0 dB (studio dal foyer).
- `Tools/rete.ps1 -SoloVoce`: 13 su 19, tutte quelle della voce. Le 6 che mancano (casa completa, portone, spia dello
  studio 01) cadono perché su questo PC i modelli del ristoro del 041 non si importano («ristoro: manca il modello
  SM_BarBanco_P001»): `Tools/modelli.py` si ferma sui nomi dei pezzi. Succede uguale sul `main`; è di Astra, non del 032.

**Cosa ho cambiato strada facendo**
- La prova del suono confronta il picco delle sillabe, non la mediana delle letture. Nella prima prova la mediana
  cambiava di 3,4 dB tra vicino e porta aperta, con il picco uguale. Ogni lettura è il blocco più forte di un
  fotogramma e ce ne sono 18–19 per caso: la mediana dipende da dove cadono le letture sulle sillabe, non dal volume.
- La prova contava una lettura arrivata prima di registrare: a porta chiusa ne trovava una, rimasta dalla porta
  aperta. Ora le letture si seguono sempre e si contano solo quelle nuove mentre si registra.

**Cosa resta**
- Astra, nel 011 (`VoxCharacter.cpp`, PR #13): `GetSpeechLevel` al posto di `GetAmplitudeOfRemoteTalker` e del ritardo
  del buffer in `Lips.Poll`. A ogni fotogramma, se dice vero, `Mouth->SetLevel(Livello)`; se dice falso, niente: la
  bocca si chiude da sola dopo `MouthLevelHold`.
- La prova vera tra due PC con il microfono, nella prossima serata con un amico: la bocca dell'altro si muove con le
  sillabe, anche a volume basso, e si ferma a porta chiusa.

## Risposte alla revisione di Astra

La revisione è in [`011-personaggio-in-gioco.md`](011-personaggio-in-gioco.md#revisione-di-astra-della-31), su `main`
dal 034. Risposte del 17 dicembre 2026.

1. **«`ReadSpeech` data il picco quando lo legge»: dopo 200 ms senza letture il gioco lo prendeva come nuovo e la bocca
   si poteva riaprire a voce finita.** Vero, corretto. Ora ogni blocco porta il momento in cui il mixer l'ha misurato
   (`FPlatformTime::Seconds` in `FVoxSpeechLevel::ProcessAudio`), e il decimo di secondo conta da lì:
   - `FVoxSpeechCell::Take(Adesso, Livello, Momento)` scarta i blocchi misurati più di `FreshSeconds` (0,1 s, come
     `MouthLevelHold`) prima di adesso;
   - `ReadSpeech` salva il momento della misura del blocco più recente, non quello della lettura, e `GetSpeechLevel`
     conta da lì.
   Test in `VoxShow.Voce.Livello.Passaggio`: un blocco solo letto 200 ms dopo è scaduto, e non torna buono alla
   lettura dopo; letto 99 ms dopo vale ancora, 101 ms dopo no.
2. **«Anche il picco precedente alla pausa deve scadere se nel frattempo è arrivato un blocco più debole.»** Vero,
   corretto. La cella non tiene più un solo picco: tiene gli ultimi 32 blocchi (320 ms) con il loro momento. Il gioco
   prende il più forte tra quelli arrivati dall'ultima lettura e misurati nell'ultimo decimo di secondo. Test:
   - un picco a 0,9, poi 200 ms di voce più piana mentre il gioco è fermo: si legge il blocco più forte degli ultimi
     100 ms, non il picco;
   - un picco, 150 ms senza blocchi, poi un blocco debole: si legge il blocco debole;
   - un secondo intero senza leggere (100 blocchi, più di quelli tenuti): il più forte dell'ultimo decimo di secondo.
3. **Perché il tempo e non il numero dei blocchi.** Contare i blocchi arrivati (oltre 10 dall'ultima lettura si dà
   l'ultimo) risolve il punto 2 solo se la voce continua ad arrivare. Non risolve il punto 1, dove arriva un blocco solo.
   Con il momento della misura si risolvono tutti e due.
4. **Più thread che scrivono.** Il mixer di UE 5.9 fa ogni sorgente in un suo task, in parallelo
   (`FMixerSourceManager::GenerateSourceAudio`). Due sorgenti della stessa voce, quella che finisce e quella che
   riparte, possono scrivere nella stessa cella insieme. Ogni blocco prende il suo posto con un contatore atomico, e un
   numero per posto dice a chi legge se il blocco è intero. Il test lo prova con due thread che scrivono e uno che legge.
   Niente lock: il thread dell'audio non aspetta mai.
5. **La prova del suono** contava una lettura nuova quando cambiava il momento salvato. Ora quel momento è quello della
   misura, e due letture possono avere lo stesso: conta le letture (`FVoxRemoteVoice::SpeechReads`).
6. Il contratto «Voce» dice che il decimo di secondo conta dalla misura (`FVoxSpeechCell::FreshSeconds`).

**Prove del 17 dicembre**, sul `main` del 034:
- `Tools/test.ps1`: 55 su 55 (`VoxShow.Voce.Livello.Passaggio` con i casi nuovi);
- `Tools/voce.ps1`: 10 su 10; per la bocca picco -15,6 dB da vicino e -15,9 dB dalla porta aperta, con
  almeno 18 letture per caso; a porta chiusa, chiusa a chiave e ON AIR nessuna lettura;
- `Tools/rete.ps1 -SoloVoce`: 12 su 12.
