# VoxShow 3D

Party game 3D in prima persona per 2–8 amici. Ognuno doppia le sue battute in una stanza tutta sua; alla fine l'host
porta il rullo al proiettore e tutti guardano il risultato insieme, al cinema. Unreal Engine 5, Windows, Steam.

Da dove partire:

- `BRIEF.md`: cosa facciamo e perché.
- `COLLABORAZIONE.md`: come lavorano l'utente, Claude e Astra.
- `STATO.md`: a che punto siamo e cosa aspetta chi.

Il gioco 2D da cui nasce, con il codice da portare, è nel repository `hoffo1987/voxshow`.

## Sul PC

Servono Unreal Engine 5.9 e Visual Studio 2026 (o 2022 17.14) con gli strumenti C++ per i giochi. Gli script di
`Tools/` trovano l'engine da soli; se non ci riescono, la variabile `UE_ROOT` dice dov'è. Si lanciano dalla cartella
del progetto, con PowerShell.

- **Compilare**: `powershell -ExecutionPolicy Bypass -File Tools\build.ps1`. Dice in una riga se è andata bene;
  se no, dà il primo errore con file e riga. Il registro completo è in `Saved\Logs\build.log`. Poi rigenera la
  mappa di gioco se manca o se la pianta è cambiata, e prima i modelli di Astra cambiati (`Tools\modelli.ps1`, qui
  sotto). Opzioni:
  - `-Gioco`: compila anche il gioco da solo, non solo l'editor;
  - `-Configurazione DebugGame`;
  - `-AzioniParallele 2`: meno RAM usata; di base UnrealBuildTool chiede 1,5 GB liberi per ogni compilazione in
    parallelo;
  - `-SenzaMappa`, `-SenzaModelli`.
- **Provare**: `powershell -ExecutionPolicy Bypass -File Tools\test.ps1`. Compila se serve, lancia senza finestra i
  test di `Source/VoxShowTests` e scrive il rapporto in `Saved\test-report.txt`. In una riga dice quanti test sono
  passati, oppure il primo fallito e perché. Opzioni:
  - `-Filtro VoxShow.Pack`: solo una parte dei test;
  - `-SenzaBuild`: non compila prima.
  Il codice di uscita è 0 se passano tutti.
- **Provare la rete**: `powershell -ExecutionPolicy Bypass -File Tools\rete.ps1`. Senza amici e senza Steam, su
  questo PC: un host apre una serata con due posti, un ospite entra, un secondo trova la serata piena e lo legge; poi
  il gioco parte senza Steam in «Doppia da solo» e lo dice. Rapporto in `Saved\rete-report.txt`. Opzioni:
  - `-ConSteam`, con Steam aperto: anche la lobby privata di Steam e il relay di Valve (con il tuo account);
  - `-Pacchetto`: la stessa prova con il gioco cucinato di `Saved\Pacchetto` invece dell'editor, da fare prima di
    dare lo zip agli amici;
  - `-SenzaBuild`.
  Servono circa 4 GB di RAM liberi. Le istanze ascoltano solo su questo PC, quindi il firewall non chiede niente.
- **Provare la voce spaziale**: `powershell -ExecutionPolicy Bypass -File Tools\voce.ps1`. Senza microfono e senza
  casse: una voce finta passa dalla stessa strada di quella che arriva dalla rete, e si misura cosa esce a sinistra,
  a destra, dal corridoio, con la porta chiusa e da ON AIR. Rapporto in `Saved\voce-report.txt`; quello che si è
  sentito in `Saved\voce-prova.wav`, da ascoltare in cuffia. Opzione `-SenzaBuild`.
- **Provare lo schermo della scena**: `powershell -ExecutionPolicy Bypass -File Tools\scena.ps1`. Apre il gioco in
  finestra con uno schermo che suona un pack vero (di base il video più piccolo) e misura quanto il video resta a
  tempo con l'audio. Dice in una riga lo scarto medio, il 95% e la partenza; la fotografia finisce in
  `Saved\scena-prova.png`, il rapporto in `Saved\scena-report.txt`. Serve ffmpeg sul PC. Opzioni:
  - `-Pack 12`: il pack numero 12 di `Vox.Pack` (o la sua chiave);
  - `-Secondi 60 -Da 30`: quanto provare e da che secondo della scena;
  - `-Risoluzione 3440x1440`: la finestra grande come l'ultrawide;
  - `-Suono`: anche alle casse (di base il suono si calcola ma resta muto);
  - `-SenzaBuild`.
- **Il pacchetto per gli amici**: `powershell -ExecutionPolicy Bypass -File Tools\pacchetto.ps1` compila e cucina il
  gioco e lo chiude in `Saved\VoxShow-3D-<versione>.zip`, con il `LEGGIMI.txt` per chi lo riceve
  (`Tools/LEGGIMI-amici.txt`). La prima volta ci vuole qualche minuto. Prima di darlo, alza `ProjectVersion` in
  `Config/DefaultGame.ini` (host e ospiti devono avere la stessa) e lancia `Tools\rete.ps1 -Pacchetto`. I simboli
  per leggere i crash (`.pdb`) restano fuori dallo zip, in `Saved\Pacchetto`.
- La partita usa `L_Casa`. La genera `Tools\genera_mappa.ps1` dalla [pianta](Data/pianta.json) con un blocco
  Git LFS. Con Unreal chiuso, `Tools\build.ps1` prepara i modelli, le finiture e la mappa. Per aggiornare
  una copia con **tutti** i contenuti del 039 già pronti basta `Tools\build.ps1 -Gioco -SenzaModelli`.
  Le prove della pianta e dei percorsi sono in `Tools\prova_pianta.py` e `Tools\prova_bivio.py`.
- L'editor per gli agenti: `Tools\editor_mcp.ps1` apre l'editor senza finestra con Unreal MCP acceso,
  `node Tools\mcp_unreal.js python <script.py>` esegue uno script dentro l'editor, `Tools\editor_mcp.ps1 -Ferma` lo
  chiude. Non apre un secondo editor se ce n'è già uno (codice 2), e `-Ferma` chiude solo quello aperto da lui:
  lo riconosce da numero, ora di avvio e progetto, salvati in `Saved\editor-mcp.json`. Nel dubbio non chiude niente.
- Con un editor di UE 5.9 aperto `build.ps1`, `test.ps1` (anche con `-SenzaBuild`) e `genera_mappa.ps1` non partono:
  dicono quale editor è aperto ed escono con codice 2. Un secondo editor darebbe un esito su moduli vecchi.

## Sala prove locale

Con la copia Windows compilata e i modelli generati, apri **[Prova-Sala.cmd](Prova-Sala.cmd)**. Avvia la Stanza 1
in **prima persona**, come in partita. Premi **V** per ispezionare il personaggio da fuori. Questa vista è
riservata alla prova locale. Chiudi prima eventuali altri editor di Unreal. Il lanciatore riusa la build
e i contenuti locali. Per preparare un clone nuovo servono Blender, il manichino dei modelli di progetto
di Unreal e `.\Tools\build.ps1 -Gioco`.

La Stanza 1 misura 8,80 × 9 m. La prova allestisce il leggio e il microfono davanti allo schermo.
Per entrare in regia passa a destra o a sinistra della vetrata. Il computer si trova fra mixer e rack.
Sopra il divano la finestra dà sul corridoio. Ognuna delle otto stanze di doppiaggio ha un solo
vano vetrato verso il corridoio. Per provare la tenda a pacchetto in prima persona avvicinati
al divano, guarda il vetro, il tessuto o il cordino e premi **F**. Il suggerimento in basso
indica la direzione. Puoi invertire la corsa anche a metà. Il comando è sul lato interno
di ogni studio e lo stato dura fino alla chiusura della prova locale.

| Avvio locale | Resa |
| --- | --- |
| [Prova-Sala.cmd](Prova-Sala.cmd) | Lumen, Nanite e ombre virtuali su DX12 con SM6. Risoluzione interna al 100%. |
| [Prova-Sala-Leggera.cmd](Prova-Sala-Leggera.cmd) | Stessa sala senza Lumen, Nanite e ombre virtuali. Risoluzione interna all’80% e bagliore ridotto. |

Per isolare un effetto usa `.\Tools\demo.ps1 -SenzaLumen` o `.\Tools\demo.ps1 -SenzaNanite`.
Quest'ultimo disattiva anche le ombre virtuali. Le opzioni durano una sessione. Entrambi gli avvii
usano una finestra di 1600 × 900.

La [luce della casa](compiti/038-illuminazione.md) si attiva al caricamento di
`L_Casa` sia in partita sia nella prova. La camera limita le variazioni di
esposizione quando si passa dal copione allo schermo. Le prime aperture dopo
il cambio di renderer possono richiedere diversi minuti per gli shader e la
preparazione delle mesh. I profili scelti da riga di comando durano un avvio.

| Avvio del gioco | Prova con `Tools\demo.ps1` | Caratteristiche |
| --- | --- | --- |
| `-VoxHigh` | `-Profilo High` (predefinito) | Obiettivo 60 fps a 1080p. Lumen, TSR, Nanite e luci dinamiche. |
| `-VoxMedium` | `-Profilo Medium` | Lumen con campo di irradianza, riflessi in spazio schermo e ombre virtuali. |
| `-VoxEpic` | `-Profilo Epic` | Più campioni per le ombre, cronologia TSR al 200%. |
| `-VoxStudioLight` | `-Leggera` | Compatibilità senza Nanite, Lumen o DXR. Risoluzione interna all'80% e ombre tradizionali fino a 1024. |

Per isolare il costo di DXR aggiungi `-VoxSoftware` al gioco o `-Software`
alla prova High o Epic. Su schede compatibili il progetto abilita il supporto
a ray tracing hardware, proxy dedicati e MegaLights.

Per ripetere il confronto a 1080p usa i comandi `-Verifica -ControllaCasa`
e `-Verifica -ControllaCasa -Leggera` qui sotto. Per vedere i volti in partita
usa `.\Tools\foto.ps1 -Gruppo -SoloLuceCasa -Risoluzione 1920x1080 -SenzaBuild`
dopo la compilazione. Lo scatto con sette copie animate nel foyer non aggiunge
una luce sulla camera. Accetta anche `-Profilo`, `-Leggera` e `-Software`.

`.\Tools\profilo_ue.ps1 -Profilo High` acquisisce la prova separata di otto
secondi con Unreal Insights e Memory Insights. Conserva la traccia locale e
i due CSV in `Saved/ProfiliUE/`. L'audit Python dei pacchetti è descritto
nel [resoconto delle verifiche](compiti/038-illuminazione.md).

| Comandi | Azione |
| --- | --- |
| WASD, mouse | Cammina e guarda intorno. In vista esterna, da fermo, puoi girare attorno al personaggio. |
| Maiusc sinistro, spazio | Tieni premuto Maiusc per correre. Spazio salta o ti rialza dalla seduta. |
| F su un oggetto | Prendi ciò che punti. Premi di nuovo F o il tasto destro per lasciarlo. |
| Sinistro con un oggetto in mano | Tieni premuto per caricare il lancio e rilascia per tirare. |
| Rotella, Z e X | Avvicina o allontana l’oggetto in mano e giralo nei due sensi. |
| Backspace | Riporta tutti e 19 gli oggetti al loro posto, anche quello in mano. |
| F sul divano o sulla sedia | Siediti. Puoi prendere oggetti e usare i comandi da seduto. Per alzarti premi spazio o muoviti. |
| F sulla piantana, sul leggio o sui quadri della regia | Accendi la lampada, cambia pagina del copione o scegli la tinta delle pareti. |
| F sul banco o sulle casse | Ascolta la voce di prova. Usa la rotella sul banco per regolare i cursori stereo a mani libere. |
| F sul rack | Prova la voce con il filtro radio o torna al suono normale. |
| F vicino al microfono | Avvia o ferma gli otto secondi di voce sintetica. Osserva la bocca e la spia. |
| F vicino al computer | Cambia il colore dei LED e delle pareti fra Lavanda, Laguna e Tramonto. |
| F vicino allo schermo | Spegne e riaccende lo schermo. |
| F guardando la finestra in prima persona | Abbassa o alza la tenda dello studio. |
| F guardando una foglia in prima persona | Sfiora la parte inquadrata entro 1,6 m. La portata si ferma al primo ostacolo. |
| V, R | V cambia visuale. R torna all’ingresso in prima persona. |
| H, Esc | H nasconde o mostra tutta l’interfaccia della prova. Esc apre il menu da cui si esce dal gioco. |

Quando due oggetti sono vicini, guarda verso quello che vuoi usare e controlla il suggerimento in basso.
Prova a lanciare il cuscino verso la regia, a leggere la rivista dal divano o a sollevare il piattino
con i due biscotti. Anche le bobine dell'archivio, gli occhiali, le cuffie, la tastiera e il mouse si spostano.
Sul divano prova a prendere il cuscino prima vicino al bottone, poi verso un angolo. Avvicinalo
con la rotella e ruotalo con Z o X. La stoffa cede nel punto in cui hai mirato e si stringe di più
caricando il lancio. Ruota il cuscino e lascialo cadere di piatto con il tasto destro, poi
prova a lanciarlo di taglio. La superficie a contatto frena per prima e il resto dell’imbottitura
si comprime e si allarga. Prova anche il guanciale a cilindro. Gli oggetti restano dove cadono fino al
riordino o alla chiusura della prova. Gli urti sono silenziosi.
La profondità è nella pianta condivisa. Arredi e interazioni vengono creati per la prova locale.
La voce è sintetica, il microfono resta spento e nessun take viene salvato. La verifica automatica
`.\Tools\demo.ps1 -Verifica` esegue il percorso senza uscita audio, salva le foto in `Saved/Foto/Sala/`
e chiude soltanto la propria partita. Con `-Verifica -Leggera` salva le stesse viste in `Saved/Foto/SalaLeggera/`.
Le foto 46–49 mostrano la strelitzia, le foglie, la ceramica e il terriccio. La 53 inquadra
i fusti al livello del bordo. Le foto 50–52 confrontano il rovere, la passatoia e il foyer.
Gli oggetti lanciati attraverso la chioma piegano i singoli getti. Per vedere la reazione
della strelitzia alla rivista esegui `.\Tools\demo.ps1 -Verifica -SoloOggetti -FilmFoglie`.
La prova salva 97 fotogrammi a 30 fps in `Saved/Foto/Foglie/`. Cerca «foglie» nel registro
per i contatti, lo spostamento massimo e il ritorno a riposo.
Con `-Verifica -FilmTenda` salva anche la sequenza a 30 fotogrammi al secondo in `Saved/Foto/Tenda/`.
Con `-Verifica -FilmOggetti` registra i tre lanci e la caduta del cuscino da 95 cm vista
dal pavimento a 30 fotogrammi al secondo in `Saved/Foto/Oggetti/`. Il filmato sostituisce le foto
30–33 e 41–45. Nel registro `Saved/Logs/demo.log`, cerca «caduta» per le misure di spessore. Con `-Verifica -SoloOggetti` passa direttamente alla prova degli oggetti.

## Modelli, materiali e foto

Dalla radice del progetto, dopo la prima compilazione, PowerShell può aggiornare i modelli e fotografarli.
Per aggiornare la strelitzia e le finiture comuni su una copia già compilata, esegui
`.\Tools\modelli.ps1 -Modello SM_Pianta` e poi `.\Tools\genera_mappa.ps1`. I materiali condivisi
sono usati anche dagli altri arredi. La mappa applica le finiture a tutti gli ambienti.
Chi lavora sul repository acquisisce prima i blocchi Git LFS per i binari interessati.

```powershell
.\Tools\modelli.ps1 -Modello SK_Persona
.\Tools\modelli.ps1 -Modello SM_Porta,SM_Telaio
.\Tools\modelli.ps1 -Tutti
.\Tools\foto.ps1 -Modello SK_Persona -Animazione Cammina -Tempo 0.5 -Bocca 0.8
.\Tools\foto.ps1 -Livello /Game/VoxShow/Modelli/Prova/L_ProvaPersonaggio -ConSuono
```

- `modelli.ps1` senza opzioni aggiorna solo gli asset mancanti o cambiati. Cerca Blender in `BLENDER` (percorso
  dell'eseguibile), poi in Steam e in Program Files. I sorgenti sono gli script in `Modelli/` e `Tools/materiali.py`.
  La prima volta copia dal motore i contenuti del manichino necessari alle animazioni. Per il rapporto di importazione
  vedere `Saved/Modelli/esito.json`, per il confronto delle ossa `Saved/Modelli/scheletri.json`.
- `build.ps1 -Gioco` compila anche il gioco. `-SenzaModelli` salta il controllo dei modelli, `-SenzaMappa` quello
  della casa. Se manca Blender la build può continuare, ma per provare il personaggio servono gli asset generati.
- `foto.ps1` salva davanti, tre quarti e lato in `Saved/Foto/<nome>/`. `-Tempo` è in secondi, `-Bocca` va da 0 a 1.
  Si può scegliere `Fermo`, `Cammina`, `Destra`, `Sinistra`, `Indietro`, `Corsa`, `CorsaDestra`, `CorsaSinistra`,
  `CorsaIndietro`, `Salto`, `Caduta` o `Atterraggio`. Con `-Livello` salva uno scatto dal punto di ingresso e misura
  l'apertura massima della bocca. Il livello di prova usa la voce sintetica originale anche senza uscita audio.
  `-SenzaBuild` riusa l'ultima compilazione e gli asset presenti.

### Controllare il microfono in sala

In prima persona punta un braccio e premi **F**. La rotella cambia l'altezza,
**Z** ritira il braccio e **X** lo estende. Premi **F** o il tasto destro per bloccarlo.
Punta la testata o il filtro e premi **F** per la voce. **Backspace** ripristina la posizione.

Su una copia con le finiture del 014 già importate, per rigenerare il gruppo blocca con Git LFS
i quattro file `.uasset` sotto `Content/VoxShow/Modelli/Stanze/` indicati nel comando
e `Content/VoxShow/Materiali/M_VoxAntipop.uasset`. Dopo l'importazione libera i cinque blocchi.
In PowerShell, con l'editor chiuso, compila il codice e aggiorna il modello.

```powershell
.\Tools\build.ps1 -Gioco -AzioniParallele 3 -SenzaMappa -SenzaModelli
.\Tools\modelli.ps1 -Modello SM_Microfono,SM_Morsetto,SM_Bilanciere,SM_Avambraccio -RiusaMateriali
.\Tools\demo.ps1 -Verifica -SoloMicrofono
.\Tools\demo.ps1 -Verifica -FilmMicrofono -Leggera
.\Tools\demo.ps1 -Verifica -FilmBraccio
```

`-RiusaMateriali` richiede un elenco esplicito di statici e usa le finiture comuni già presenti.
Se cambia il codice delle finiture comuni, aggiornale con l'importazione ordinaria.
Il microfono genera sempre anche il materiale del telo.

Entrambe le prove usano l'uscita a 1920 × 1080 e registrano 180 campioni a camera ferma nel
registro `Saved/Logs/microfono.log` o `microfono-leggera.log`. Il profilo leggero calcola
l'immagine all'80% della risoluzione. Le foto sono in `Saved/Foto/Microfono` e `MicrofonoLeggera`.
Usa `-SoloMicrofono` per i tempi in gioco. Con `-FilmMicrofono` il passo di simulazione
è fissato a 30 fps e si aggiungono 91 fotogrammi del passaggio da sinistra a destra.
Con `-FilmBraccio` la camera segue la regolazione fino ai due fermi.
La prova controlla anche le collisioni, la lunghezza del cavo e il riordino.

### Regolare il leggio

Punta il tubo o la base. La **rotella** alza e abbassa il piano a passi di 1,5 cm.
Tieni premuto **Z** per ridurre l'inclinazione o **X** per aumentarla.
Punta il copione e premi **F** per passare da *Il traghetto* a *Il ritorno* e viceversa.
Durante il cambio il leggio resta fermo. **Backspace** ripristina anche i fogli.

Su una copia con le finiture già presenti, dopo la build del codice blocca con Git LFS
i quattro file `.uasset` corrispondenti sotto `Content/VoxShow/Modelli/Stanze/`.
Libera i blocchi dopo il primo comando, anche se l'importazione fallisce.

```powershell
.\Tools\modelli.ps1 -Modello SM_BaseLeggio,SM_SteloLeggio,SM_Leggio,SM_Fogli -RiusaMateriali
.\Tools\demo.ps1 -Verifica -FilmLeggio
.\Tools\demo.ps1 -Verifica -FilmLeggio -Leggera
```

Le cartelle `Saved/Foto/Leggio` e `LeggioLeggera` contengono il movimento
a 30 fotogrammi al secondo, la vista iniziale, il fermo basso e il ripristino.

### Provare le cuffie

Le cuffie sono sul rack in regia. **F** le prende o le lascia. Con le cuffie in mano
o sotto il mirino, premi **C** per collegarle alla presa più vicina del rack o dell'asta
entro un metro. Premi ancora **C** per sganciarle. Il jack si sfila anche al lancio
o se tendi troppo il filo. **Backspace** riporta le cuffie scollegate sul rack.

Su una copia con le finiture del 014, dopo la build, per l'importazione mirata
blocca con Git LFS `Content/VoxShow/Modelli/Stanze/SM_Cuffie.uasset` e dieci file in
`Content/VoxShow/Materiali/`. I tre materiali sono `M_VoxArchetto_Studio_Satinato`,
`M_VoxArchetto_Vena` e `M_VoxArchetto_Fibra`. Le sette istanze si chiamano
`MI_<finitura>_Cuffie` per Metallo, Alluminio, Ottone, Opale, Suola, Legno e Tela.
L'estensione è sempre `.uasset`. Dopo il primo comando libera gli undici blocchi.

```powershell
.\Tools\modelli.ps1 -Modello SM_Cuffie -RiusaMateriali
.\Tools\demo.ps1 -Verifica -FilmCuffie
.\Tools\demo.ps1 -Verifica -FilmCuffie -Leggera
```

Le riprese sono in `Saved/Foto/Cuffie` e `CuffieLeggera`, insieme alle foto
della caduta di taglio e dell'appoggio finale.

### Confrontare le luci della sala

Con `-Verifica -ControllaLuci` la camera si ferma due secondi davanti al divano,
in regia e al leggio. Ripete il percorso nelle tre atmosfere con la tenda aperta,
poi abbassata. Le 18 viste e due scatti all'arrivo sono in `Saved/Foto/Luci`
e `LuciLeggera`. La risoluzione di uscita è 1920 × 1080. Il passo fisso
di 30 fotogrammi al secondo serve al confronto. Per i tempi reali si usa
`-Verifica -SoloMicrofono` senza opzioni di ripresa.

```powershell
.\Tools\demo.ps1 -Verifica -ControllaLuci
.\Tools\demo.ps1 -Verifica -ControllaLuci -Leggera
```

### Vedere da vicino gli arredi

Per l'importazione mirata su una copia con i materiali del 023, blocca in
Git LFS i file `Content/VoxShow/Modelli/Stanze/SM_<nome>.uasset` elencati
nel primo comando. Libera i tuoi blocchi dopo l'importazione. Le dieci viste
di dettaglio vengono salvate in `Saved/Foto/Arredi` o `ArrediLeggera`.

```powershell
.\Tools\modelli.ps1 -Modello SM_Divano,SM_Banco,SM_Rack,SM_Scrivania,SM_Lettura,SM_Faro,SM_Pannello,SM_Listelli -RiusaMateriali
.\Tools\build.ps1 -SenzaMappa -SenzaModelli -AzioniParallele 3
.\Tools\demo.ps1 -Verifica -ControllaArredi
.\Tools\demo.ps1 -Verifica -ControllaArredi -Leggera
```

### Provare la seduta

Dal 030 il divano è composto da telaio e due sedute. Sul ramo aggiornato blocca
con Git LFS `SM_Divano.uasset` e `SM_Seduta.uasset` in
`Content/VoxShow/Modelli/Stanze/`. Rilascia i due blocchi dopo il primo comando.

```powershell
.\Tools\modelli.ps1 -Modello SM_Divano,SM_Seduta -RiusaMateriali
.\Tools\build.ps1 -SenzaMappa -SenzaModelli -AzioniParallele 3
.\Tools\demo.ps1 -Verifica -FilmSeduta
.\Tools\demo.ps1 -Verifica -FilmSeduta -Leggera
```

In sala, premi **F** sul divano e alzati con la barra spaziatrice.
La prova completa verifica la quota degli occhi e la presa della rivista
da seduti. La ripresa in `Saved/Foto/Seduta` e `SedutaLeggera` riproduce il
carico dalla parte del tavolino, poi lascia cadere il libro.

### La casa in partita

Nella copia di sviluppo già compilata, avvia **Gioca-VoxShow.cmd** per entrare
in partita con il menu della serata. **Prova-Sala.cmd** resta la visita guidata.
Per giocare con la grafica leggera e senza Steam usa `Tools\gioca.ps1 -Leggera -SenzaSteam`.

Host, ospiti e giocatori in solitaria partono nel foyer della stessa mappa.
Girandoti vedi il portone, che si apre all'avvicinarsi di un giocatore. La tazza a sinistra indica
gli studi 01–04 e la sala ristoro. La bobina a destra indica gli studi 05–08 e la cabina.
In fondo alla cabina aggira il parapetto dal lato dell'archivio e scendi la scala verso **PLATEA**.
Le spie ON AIR seguono chi registra in ciascuno studio. In proiezione il film della serata
appare sullo schermo da 11,20 m e la platea si oscura. Le luci tornano a fine proiezione.

Tutte le stanze hanno la pianta dello studio 01. Le quattro dell'ala destra sono
specchiate rispetto a quelle dell'ala sinistra. La scrivania e il banco sono dietro
la vetrata, il divano è accanto alla finestra. Per confrontarle apri la
[galleria degli studi](docs/arte/modelli/index.html) nella copia locale.

### Doppiare una scena nella casa

Nel menu puoi scegliere un nome di scena. Il gioco lo ricorda anche alla prossima serata.
Entra in uno studio libero. Il tuo nome compare sulla porta. Guarda il computer da vicino
e premi **E**. L'host sceglie la scena e il timer, ciascuno può prendere una voce.
L'host può anche assegnare i ruoli o distribuire quelli liberi. Quando tutti hanno la scena
e il cast è pronto, l'host preme **Via**. Se sei da solo, **Prendo tutti** assegna tutte
le voci in un clic. Con **E** o **Esc** lasci il computer.

Mettiti sulla T chiara del tappeto per vedere tutto il film dal microfono.
Guarda il leggio. A sinistra trovi la battuta da dire e il suo tempo
nel film, a destra la prossima che spetta a te. Ai lati della spia ON AIR leggi
il numero della battuta, quando entrare e quanto tempo ti resta. Il cartello
sotto lo schermo riporta il testo e i comandi disponibili.

| Tasto | Azione in partita |
|---|---|
| **R** | Registra, ferma o rifai la battuta. Allontanarti dal microfono interrompe la registrazione. |
| **O** e **P** | Ascolta l'originale o la tua take. Premi di nuovo per fermare l'ascolto. |
| **←** e **→** | Sfoglia le tue battute. |
| **Backspace** | Scarta la take nuova. Se avevi già inviato una versione, resta quella dell'host. |
| **Invio** | Manda la take e passa oltre. All'ultima torni agli eventuali invii da completare. |

Il timbro **Buona** sul copione indica che l'host ha ricevuto la take. Puoi provare lo
studio con due istanze locali e voce sintetica tramite `Tools/rete.ps1 -SoloStanza`.
Per il computer usa `Tools/rete.ps1 -SoloComputer`. Le visite avviate da `Prova-Sala.cmd`
mantengono il copione di esempio e i loro comandi.

### Assistere a una registrazione

Se una porta è chiusa, premi **E** per bussare. Se è chiusa a chiave, aspetta
che ti aprano. Durante una take la spia rossa si accende. Entra nello studio e
guarda il telo con la scritta **DAL VIVO**. Senti la voce di chi registra e vedi
la clip con un ritardo che segue quello della voce. Chi è al microfono torna a
sentirti a fine take. Per registrare le tue battute torna al tuo leggio.

### Portare il rullo in cabina

Quando il montaggio è finito, il computer indica quali giocatori hanno già il film.
Se ospiti la serata, posa con **F** l'eventuale oggetto in mano. In cabina guarda
il rullo sul banco e premi **E**. Portalo al perno superiore del proiettore e premi
ancora **E**. Il film parte per tutti appena i presenti sono pronti o dopo un minuto.
Gli altri possono già scendere in platea. A fine proiezione, per rivedere la scena
usa **E** al perno o **Riguarda** sul computer.

Per provare una copia già preparata, a Unreal chiuso, esegui i comandi uno alla volta.

```powershell
.\Tools\foto.ps1 -Casa -Profilo Medium -SenzaBuild
.\Tools\voce.ps1 -SenzaBuild
.\Tools\rete.ps1 -SenzaBuild -ConVideo
```

Le 19 immagini della partita singola sono in `Saved/Foto/Partita`. Il registro `Saved/Logs/foto.log` riporta
i tempi a 1080p per vista. La prova in rete avvia host e ospite locali. Controlla fra l'altro il portone,
la spia dello studio 01, la voce dalle due ali e il rientro durante il film. Per verificare la versione
Windows già preparata con `Tools\pacchetto.ps1`, usa `Tools\rete.ps1 -Pacchetto -ConVideo`.

### Oggetti in partita

Il progetto **0.0.8** ha **431 oggetti mobili**. Nella sala ristoro puoi sfilare
una bottiglia dal distributore, prendere un cornetto dalla vetrina e spostare perfino le singole
bustine di zucchero. Tra i 275 pezzi della sala ci sono anche la radio, i dischi e la pallina del
calcetto. Ognuno degli otto studi ha 19 oggetti mobili, ai quali si aggiungono quattro
secchielli di popcorn in platea. Valgono gli stessi comandi in solitaria e in rete.

| Comando | Azione |
|---|---|
| F guardando l'oggetto da vicino | Prendi |
| Rotella | Avvicina o allontana |
| Z e X | Ruota nei due sensi |
| F oppure tasto destro | Lascia cadere |
| Tieni premuto il tasto sinistro e rilascialo | Carica e lancia nella direzione dello sguardo |

Ogni giocatore può tenere un oggetto. L'host assegna la presa alla prima persona che raggiunge
l'oggetto. Chi entra più tardi ritrova gli oggetti dove sono in quel momento. Se qualcuno si
scollega, lascia cadere quello che ha in mano. Il ripristino generale con Backspace resta nella visita.

Per verificare le pose di arrivo su due istanze locali usa `Tools\prova_oggetti.ps1 -Pacchetto`
oppure `Tools\prova_oggetti.ps1 -SenzaBuild` con l'editor già compilato e chiuso.
Aggiungi `-Ristoro` per provare le prese direttamente dagli arredi, `-Tutti` per il giro completo
o `-ConRitardo` per simulare anche ritardo e perdita di pacchetti. I dettagli sono nelle
schede [040](compiti/040-oggetti-in-rete.md) e [041](compiti/041-ristoro-interattivo.md).

### Visita locale di ingresso, corridoi, ristoro e cinema

Per preparare la copia o aggiornare una pianta precedente, segui [la guida del 039](compiti/039-integrazione-ambienti.md#avvio).
Apri **[Prova-Corridoi.cmd](Prova-Corridoi.cmd)** oppure esegui `Prova-Corridoi.cmd -Leggera`.
Alla partenza girati per vedere il portone. Avvicinati per aprire i battenti e osservare
la vetrata del vestibolo. Le ante si richiudono al rientro nel foyer.
Oltre il salotto e il banco, segui la tazza a
sinistra per gli studi 01–04 e il ristoro. La bobina a destra porta agli studi 05–08
e alla scala del cinema. **R** riporta alla partenza e **V** cambia la vista. Negli studi
**E** aziona la porta e **L** la chiave dall'interno. Nella seconda ala cerca la cinepresa
storica fra le nicchie. In cabina **P** prova il proiettore. In platea **F** serve per sedersi
e **G** alterna la sala e lo schermo intero senza interrompere il film.

La visita usa la stessa pianta della partita. Il riordino degli oggetti, il video
di esempio e la selezione delle poltrone appartengono alla visita. `Prova-Sala.cmd` e
`Prova-Sala-Leggera.cmd` iniziano invece nello studio 01. Premi **R** per tornare allo studio.
Per percorrere automaticamente le due ali nella mappa aggiornata usa
`Tools\demo.ps1 -Verifica -ControllaCasa`. Con `-CasaPrima` fotografa il piano terra prima degli arredi.

### Prova locale della sala cinema

Apri `Prova-Cinema.cmd` oppure `Prova-Cinema-Leggera.cmd` per partire in platea.
Apri `Prova-Cabina.cmd` per partire accanto alla macchina da proiezione.
Anche dalla platea puoi raggiungerla. Sali fino all'ultima fila, attraversa
il varco **CABINA**, gira a destra e sali i venti gradini. Al piano superiore
gira di nuovo a destra. Con **P** puoi provare in silenzio il trascinamento della
pellicola e il video di ritorno sulla consolle. Premi ancora **P** per
fermare la macchina. Anche uscendo dal locale la prova si arresta.
I due strumenti sotto il monitor seguono la luminosità rispettivamente
a sinistra e a destra dell'immagine. I tasti e i cursori sono scenografici.
L'orologio a fianco del quadro elettrico segna l'ora locale del computer.
La visione in platea conserva la sua sequenza di oscuramento.
Per provare un doppiaggio già esportato, trascina un MP4 locale H.264 con
audio AAC sul lanciatore. In alternativa usa `-VideoCinema "C:\Percorso\Film.mp4"`.
Il quadro conserva le proporzioni originali. Nel profilo di prova il film si
ripete. Entrando dalla casa il lettore cerca `Saved/Cinema/StellaSette.mp4`.
Se il file manca resta visibile il telo a riposo e la sala rimane illuminata.

- **WASD** per camminare, **Maiusc** per accelerare. Avvicinati a un posto libero e guarda la poltrona.
- **F** per sederti o alzarti. Da seduto puoi anche alzarti con **Spazio** o muovendoti.
- **G** per passare al film a tutto schermo e tornare alla stessa visuale. Funziona anche in piedi.
- **P** dalla platea mette in pausa e rialza le luci. Premi di nuovo per riprendere la proiezione.
- **I** alza o abbassa le luci senza interrompere il film. Prima della proiezione si spengono in sequenza la ribalta, il lampadario e le gole del soffitto. Le luci laterali si attenuano per ultime. Il colore del riflesso sulla platea segue quello dello schermo.
- La guida scompare durante la proiezione. **H** la richiama o la nasconde. **R** fuori dalla visione a tutto schermo riporta allo studio.

La prima apertura diretta senza MP4 genera un corto locale di venti secondi
con Windows PowerShell, una o due voci italiane di Windows, Python con Pillow
e ffmpeg con libx264. Il comando di rigenerazione è
`powershell.exe -NoProfile -ExecutionPolicy Bypass -File Tools\film_cinema.ps1`.
La demo usa soltanto l'audio già presente nel file. Microfono, invio di dati,
sincronizzazione fra giocatori e salvataggio delle take restano fuori dalla prova.

Per aggiornare una copia del 031 con i materiali già pronti, blocca con Git LFS
ciascuno dei 29 file elencati con `-Modello` sotto `Content/VoxShow/Modelli/Stanze/`
con estensione `.uasset`. Blocca anche gli asset in `Content/VoxShow/Materiali/`
per `M_VoxSuperficie`, `M_VoxSatinato`, `M_VoxLegno`, `M_VoxPanno`, `M_VoxTelaCinema`,
`M_VoxVelluto`, `M_VoxDamasco`, `M_VoxMoquetteCinema`, `M_VoxFonoCinema`,
`M_VoxNoceCinema`, `M_VoxSmaltoCinema`, `M_VoxFrassinoCabina`, `M_VoxPannoCabina`,
`M_VoxFibraCabina`, `M_VoxBinarioCabina`, `M_VoxVinileCabina`, `M_VoxLinoleumCabina`,
`M_VoxLaccaCabina` e le 39 texture dei tredici rivestimenti.
Per ogni materiale dei rivestimenti sostituisci il prefisso `M_Vox` con `T_`
e aggiungi i suffissi `_Tinta`, `_Rilievo` e `_Ruvido`. Il comando Python richiede NumPy.
Su una copia nuova la generazione completa include già queste finiture.
Rilascia i tuoi blocchi dopo l'importazione anche in caso di errore.

```powershell
. .\Tools\comune.ps1
python -B -c "from pathlib import Path; import sys; sys.path.insert(0,'Modelli'); import finiture; finiture.cinema(Path('Saved/Modelli/fbx'))"
$script = (Resolve-Path .\Tools\materiali_cinema.py).Path
& (Get-VoxEditorCmd) $Uproject "-ExecutePythonScript=$script" -unattended -nullrhi -nosplash -nosound -NoP4
.\Tools\modelli.ps1 -Modello SM_PannelloSala,SM_AppliqueSala,SM_Fauteuil,SM_Popcorn,SM_Corsia,SM_FilaSala,SM_FronteFila,SM_TendaSala,SM_Rosone,SM_PortaleSala,SM_CieloSala,SM_PortaSala,SM_LanternaSala,SM_MascheraSala,SM_DiffusoreSala,SM_Ribalta -RiusaMateriali
.\Tools\modelli.ps1 -Modello SM_ScalaCabina,SM_VanoScala,SM_Proiettore,SM_Rullo,SM_BancoCabina,SM_ArchivioCabina,SM_SoffittoCabina,SM_ConsolleCabina -RiusaMateriali
.\Tools\modelli.ps1 -Modello SM_ParquetCabina,SM_BoiserieCabina,SM_FoderaCabina,SM_PareteBanco,SM_PassatoiaSala -RiusaMateriali
.\Tools\build.ps1 -SenzaMappa -SenzaModelli -AzioniParallele 3
$check = (Resolve-Path .\Tools\prova_superfici_cinema.py).Path
& (Get-VoxEditorCmd) $Uproject "-ExecutePythonScript=$check" -unattended -nullrhi -nosplash -nosound -NoP4
.\Tools\demo.ps1 -Verifica -Cinema
.\Tools\demo.ps1 -Verifica -Cinema -Leggera
.\Tools\demo.ps1 -Verifica -FilmCinema
.\Tools\demo.ps1 -Verifica -FilmCinema -Leggera
.\Tools\demo.ps1 -Verifica -Cabina
.\Tools\demo.ps1 -Verifica -Cabina -Leggera
.\Tools\demo.ps1 -Verifica -FilmCabina
.\Tools\demo.ps1 -Verifica -FilmBanco
.\Tools\demo.ps1 -Verifica -FilmDettagli
.\Tools\demo.ps1 -Verifica -ControllaCasa
.\Tools\demo.ps1 -Verifica -ControllaCasa -Leggera
```

Il controllo delle superfici verifica le impostazioni dei tredici materiali e delle
39 texture importate. Ricarica i 29 modelli in sola lettura e salva in
`Saved/superfici-cinema.json` il conteggio delle normali del sorgente e delle
normali, tangenti e binormali della geometria di riserva.
Le prove salvano in `Saved/Foto/Cinema`, `CinemaLeggera`, `Cabina` o `CabinaLeggera` e usano il video
senza uscita audio. Le riprese delle luci e del focus usano il passo fisso per la camera.
Le misure della platea e della vista dal palco usano 180 fotogrammi in tempo reale.
Per controllare il montaggio delle porte, confronta `uscita-frontale.png`,
`uscita-palco.png` e `uscita-opposta.png`. Le due righe `cinema: uscita` nel
registro indicano le distanze fra i bordi dei modelli importati. Guarda anche
`bracciolo.png`, `poggiatesta.png`, `scocca.png` e `numero.png` per i dettagli
delle poltrone, `rivestimento.png`, `targa.png`, `gradino.png` e `passi-buio.png`
per i frontali delle file e le scale. Fra le 48 viste per profilo ci sono anche
`intradosso.png`, `quinta.png`, `gradinata.png`, `traversa.png` e
`ripresa-aria.png` per volta, pannelli fonoassorbenti e pavimentazione.

La verifica della cabina salva 48 viste in `Saved/Foto/Cabina` o
`CabinaLeggera`. Per il parquet e la salita guarda `pavimento.png`,
`parete-scala.png` e `alzata.png`. Per la cabina guarda anche `binari.png`,
`orologio.png`, `ingranaggi.png`, `aspirazione.png` e `pedana.png`.
Per il banco guarda `strumenti.png`, `tavolo.png`, `visore.png`, `documenti.png`
e `cassetti.png`. Per la consolle guarda `quadranti.png`, `mixer.png` e `tastiera.png`.
I primi piani della parete sono `nastri.png`, `rastrelliera.png`, `lame.png` e
`molle.png`. Quelli del soffitto sono `intradosso-cabina.png`, `sospensione.png`,
`raccordi.png` e `diffusori-cabina.png`. La ripresa `-FilmDettagli` segue questi
due gruppi e salva la sequenza da `dettagli-000.png` a `dettagli-374.png` a 30 fps.
La ripresa `-FilmBanco` produce i fotogrammi da `banco-000.png` a `banco-374.png`.
Per codificarla usa il comando della salita qui sotto con `banco-%03d.png`
come sequenza d'ingresso e `Banco.mp4` come nome del video.
La ripresa `-FilmCabina` genera 375 fotogrammi a 30 fps.
Per vedere il movimento continuo salendo e le bobine in funzione puoi
codificarlo con `ffmpeg -framerate 30 -i Saved/Foto/Cabina/visita-%03d.png -frames:v 375 -c:v libx264 -pix_fmt yuv420p -movflags +faststart Saved/Foto/VisitaCabina.mp4`.
Il controllo del movimento del personaggio sulla stessa scala si esegue con
`-ControllaCasa`.

### Controllare i giocatori

```powershell
.\Tools\foto.ps1 -Gruppo -Risoluzione 1920x1080
.\Tools\rete.ps1 -SoloVoce -SenzaBuild
```

La foto in `Saved/Foto/Gruppo/1-davanti.png` mostra sette personaggi animati nel foyer dal punto di vista
dell'ottavo. Le targhette «Voce 1» … «Voce 7» sono nomi di prova. Il comando misura gli intervalli fra i
fotogrammi per tre secondi a scena caricata. È una prova locale di rendering.

La seconda prova avvia un host e un ospite su questo PC, senza microfono. In entrambi i registri
`Saved/Logs/rete-voce-*.log` cercare `personaggio: remoto SK_Persona` per controllare modello, nome e animazioni.
Per valutare il sincronismo fra la bocca e la voce reale servono due persone con microfono.
