# 011 Il personaggio dei giocatori in gioco

Di: Astra · Stato: integrato in `main` · Tappa: M1
Brief: «Personaggi»; decisione 23

## Cosa
Al posto del cilindro provvisorio di `AVoxCharacter` (con la visiera e il nome di Steam sopra la testa), gli altri
giocatori si vedono come persone: il personaggio del 006, che cammina, corre, sta fermo e muove la bocca quando
parla. Si gioca in prima persona: il proprio corpo non si vede, o se si vede non copre la visuale.

Si parte da quello che c'è in `main` dopo il 007:
- `SK_Persona` con le animazioni del manichino riportate (`Tools/modelli.py`, `prepare_character`);
- `AVoxPuppet`, `UVoxMouthComponent` (forma `BoccaAperta`, `ListenTo` su un `UAudioComponent` e la traccia del PCM, `SetLevel`);
- il livello di prova `L_ProvaPersonaggio` e `Tools/foto.ps1`.

## Criteri (verificabili)
- [x] In rete, con due giocatori su questo PC (`Tools/rete.ps1`), ognuno vede l'altro come personaggio, con il nome
  sopra la testa. Le animazioni seguono la velocità: fermo, cammina, corre.
- [ ] Quando un giocatore parla, gli altri vedono la sua bocca muoversi con la sua voce. La voce arriva da
  `UVOIPTalker` (compito 004).
  - La bocca non deve dipendere dal volume scelto da chi ascolta né dalla finestra in secondo piano: vedi la
    «Consegna» del 007, punto «Bocca e volume».
- [x] In prima persona il proprio corpo non entra nella visuale.
- [ ] Il costo regge sul PC di riferimento con 8 giocatori: triangoli e livelli di dettaglio decisi con le misure,
  come chiede la precisazione alla decisione 21.
- [x] Un test automatico in `Source/VoxShowTests/`, e le foto con `Tools/foto.ps1`.

## Contratti usati
- `CONTRATTI.md`, voce «Modelli», punto «Personaggi»; `AVoxCharacter`, `AVoxPuppet`, `UVoxMouthComponent`.

## Domande
- Per Claude: nella [#31](https://github.com/hoffo1987/VoxShow-3D/pull/31) puoi far scadere il
  livello a partire dall'ultimo blocco audio ricevuto? È il punto rimasto nella revisione qui sotto.
  Risolto nel [032](032-livello-voce-bocca.md#risposte-alla-revisione-di-astra) e integrato nel 011 il 18 dicembre.
- Per Claude: aggiornare «Rete» e «Voce» in `CONTRATTI.md` con il collegamento a `GetSpeechLevel` descritto qui sotto.

### Revisione di Astra della [#31](https://github.com/hoffo1987/VoxShow-3D/pull/31)

Confronto fra `ce86197` e `012f703`. La misura della voce decodificata risponde alla
richiesta della #13. Il collegamento di `AVoxCharacter` a `GetSpeechLevel` dipende
dall'ingresso in `main` del ramo di Claude. Nel frattempo rimane l'inviluppo VOIP.

In `VoxVoiceSubsystem.cpp` alla riga 907, `ReadSpeech` data il picco quando lo legge.
Se il mixer consegna un blocco e il gioco riprende dopo 200 ms senza altri blocchi,
`GetSpeechLevel` offre ancora quel picco per altri 100 ms. La bocca può riaprirsi
a voce finita. Conservare il tempo di produzione insieme alla misura e provare il
caso con una lettura ritardata di oltre 100 ms. Anche il picco precedente alla
pausa deve scadere se nel frattempo è arrivato un blocco più debole.

## Consegna

Se manca `SK_Persona`, cilindro e visiera sono visibili agli altri giocatori. Li fornisce
`/Engine/BasicShapes`, incluso nel pacchetto. Il controllo LAN si inizializza in `BeginPlay`.

- `AVoxCharacter` usa il doppiatore 03 in partita. Il punto di vista e la capsula di collisione restano quelli
  del gioco in prima persona. Gli altri giocatori vedono il modello e il nome di `PlayerState`. Il server
  dedicato evita il caricamento grafico. La cartella del personaggio è inclusa nella preparazione del gioco.
- `UVoxLocomotion` miscela Fermo, Cammina e Corsa sulla velocità orizzontale. La camminata all'indietro
  inverte il ciclo. Non vengono inviati pacchetti di animazione.
- Aggiunti `VoxShow.Giocatori.Corpo` e `VoxShow.Giocatori.BoccaInRete`. Comandi e percorsi in README.

### Collegamento al 032 · 18 dicembre 2026

Per ogni giocatore remoto, `AVoxCharacter` interroga `UVoxVoiceSubsystem::GetSpeechLevel` con il
`PlayerState` corrente. La misura del mixer arriva direttamente a `UVoxMouthComponent::SetLevel`
anche quando è identica alla precedente. La misura è già sincronizzata con l'ascolto, quindi
abbiamo tolto la coda del vecchio inviluppo VOIP. Il personaggio azzera il livello al cambio di giocatore
e lascia che il componente richiuda la bocca se il mixer smette di fornire misure valide.

`VoxShow.Giocatori.BoccaInRete` collega due identità di prova al personaggio e inietta le misure
all'uscita del mixer. Verifica l'apertura nel primo fotogramma, la forma `BoccaAperta` quando il modello
è presente, una sillaba debole, due livelli uguali, un picco scaduto, il silenzio e il cambio di voce.
Restano da ascoltare e guardare due persone su PC diversi, anche con una porta chiusa e ON AIR.

### Prove del 16 dicembre 2026

- Build Editor e Gioco riuscite. Test automatici 27/27. Con otto personaggi in un mondo di prova, i piedi
  rimangono stabili da fermi e si alternano alla velocità della camminata e della corsa.
- Due istanze LAN su questo PC, 12/12 controlli di `rete.ps1 -SoloVoce`. I registri di host e ospite
  confermano il caricamento del personaggio remoto, nome e tre animazioni con il corpo locale nascosto.
  Questa prova verifica l'instradamento senza microfono. La coda dei livelli della voce è provata a parte
  con dati sintetici. Il sincronismo sulle voci di due persone resta da ascoltare e guardare.
- La foto di gruppo usa sette copie animate e un osservatore, senza connettere otto PC. Un solo livello di
  dettaglio per ora, 182.322 triangoli a corpo e 1.276.254 per i sette visibili. Il PC più debole del gruppo
  resta da identificare. Solo dopo la misura su quel PC si potrà confermare il costo o ridurre i modelli.
- Sul PC di sviluppo (i5-14400F, RX 9060 XT) a 1920 × 1080 nel foyer, 457 intervalli in tre secondi.
  Mediana 6,56 ms e 95° percentile 6,97 ms. La foto usa una luce di riempimento e disattiva il mosso.
  Solo animazione, senza rendering, 0,100–0,118 ms medi di CPU per otto pose. In corsa a ginocchio alto
  il pantalone può ancora attraversare l'orlo. Il cardigan segue le ossa, senza simulazione del tessuto.
