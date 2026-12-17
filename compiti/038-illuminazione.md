# 038 Luce e costi di rendering della casa

Di: Astra · Stato: integrato con il [039](039-integrazione-ambienti.md) · Tappa: M1

## Cosa

Misurare la luce di gioco in `L_Casa`, con e senza l'allestimento della prova locale.
Conservare il calore delle lampade, il colore di ogni studio e il buio durante la
proiezione. Avvicinare il profilo leggero a 60 fotogrammi al secondo a 1080p.

## Criteri

- [x] Confrontare prima e dopo a parità di percorso, camera, risoluzione e limite di 60 fps.
- [x] Verificare anche la partita ordinaria con sette personaggi nella luce del foyer.
- [x] Controllare le ombre vicino alle pareti e la leggibilità del copione e degli strumenti.
- [x] Provare le tre atmosfere, le tende, i due piani e il passaggio al buio.
- [x] Compilare i due eseguibili e ripetere i test.

## Domande

Nessuna.

## Consegna

Ramo `astra/038-illuminazione`, sul 035 aggiornato a `b959a3d`.
La pianta condivisa è quella di `L_Casa`. Il bivio e il ristoro nelle copie
del 036 e del 037 seguono rami distinti.

### Metodo

UE 5.9, DirectX 12, SM6, i5-14400F, RX 9060 XT, 16 GB di RAM. In ciascuna
delle cinque viste della casa si registrano 180 campioni prima della foto.
Il limite di 60 fps può nascondere la riduzione del lavoro della GPU. I
tempi di gioco, rendering e GPU si sovrappongono e non vanno sommati.

Ho confrontato i registri effettivi con le indicazioni di Epic sulla
[scalabilità di Lumen](https://dev.epicgames.com/documentation/unreal-engine/lumen-performance-guide-for-unreal-engine),
la [risoluzione della cronologia TSR](https://dev.epicgames.com/documentation/en-us/unreal-engine/temporal-super-resolution-in-unreal-engine),
le [ombre virtuali](https://dev.epicgames.com/documentation/en-us/unreal-engine/virtual-shadow-maps-in-unreal-engine)
e la [direzione delle luci rettangolari](https://dev.epicgames.com/documentation/en-us/unreal-engine/rectangular-area-lights-in-unreal-engine).
Il riferimento di 60 fps di Epic per il livello alto di Lumen è un obiettivo
per console. La verifica su PC riguarda queste scene e questa macchina.

### Intervento

Il livello originale crea 19 luci puntiformi mobili. La luce di una plafoniera
arrivava anche sul soffitto appena sopra il disco. In corridoio ognuna poteva
richiedere ombre verso sei direzioni. I log della prova indicavano Lumen,
riflessi e antialiasing su Epic anche prima dei comandi del profilo leggero.

`UVoxHouseLighting` usa le posizioni e i flussi delle sorgenti della pianta
come riferimento. Installa luci rettangolari rivolte al pavimento e un
ritorno più morbido verso la parte alta delle pareti. Le sorgenti che
raggiungono i divisori proiettano ombre. Il ritorno usa una scala di 0,46
per la risoluzione delle ombre tradizionali. La prima prova, con un ritorno
corto senza ombre, lasciava fasce nere negli angoli e tra i dischi.

In High la partita sostituisce le 19 sorgenti con 42 pannelli. La demo ne
sostituisce 17 con 36 pannelli e mantiene i circuiti specifici di Stanza 1
e cabina. Nel profilo leggero i pannelli diventano rispettivamente 58 e 68.
Per ogni plafoniera del corridoio tre piccoli ritorni senza ombre prendono
il posto del singolo ritorno con ombre. Il raggio è al massimo di 179 cm
e i punti alle estremità rientrano per rispettare i limiti del corridoio.
Nel corridoio arredato due luci da 9 lm per plafoniera illuminano le
lamelle in assenza della luce indiretta. I pannelli sono componenti
locali transitori senza replica e senza aggiornamento per fotogramma. Il server dedicato e le sessioni prive di rendering restano
esclusi. Le lampade della casa e gli accenti del piano superiore si spengono
in platea. Sulla scala si conservano i segnapasso della cabina. Nessuna
modifica ai file della mappa, ai materiali salvati o ai circuiti del video.

La camera nel gioco e nella demo usa lo stesso intervallo di esposizione.
Raccolta finale e riflessi di Lumen passano da 2 a 1. Restano il dettaglio
di scena a 1,35 e la qualità della luce di scena a 1,4. Il profilo storico chiamato alto applicava in realtà
i gruppi Epic. Le prove ora chiedono esplicitamente High, Medium o Epic.
La risoluzione di prova in questi tre profili è 1920 × 1080. La cronologia
TSR occupa il 100% in High e il 200% in Epic. Il preset di una prova è
temporaneo e non sostituisce le preferenze salvate.

Con `-VoxStudioLight` il motore disattiva Lumen, ombre virtuali e Nanite.
L'immagine interna resta all'80%. La cronologia di TSR scende dal 200 al 100%
dell'uscita e la qualità di aggiornamento da 3 a 2. La risoluzione massima
delle ombre tradizionali passa da 2048 a 1024 e la soglia del raggio da 0,01
a 0,04. I riflessi in spazio schermo leggono il colore a risoluzione dimezzata.
La contropartita possibile è meno dettaglio fine durante il movimento.
Le scritte sui leggii secondari spariscono oltre 6,8 m in entrambi i profili.

### Impostazioni controllate nella 5.9 installata

- Il progetto usa DX12, SM6, TSR, la curva Filmic (valore 0), senza grana,
  aberrazione cromatica o mosso nella camera della casa. Il percorso TSR
  usa le velocità del passaggio di profondità. Il materiale della fodera,
  delle foglie e dell'archetto conserva anche la posa precedente. DLSS,
  FSR e XeSS non sono stati installati o misurati.
- Con hardware DXR sono disponibili [MegaLights](https://dev.epicgames.com/documentation/en-us/unreal-engine/megalights-in-unreal-engine),
  [Lumen hardware](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-ray-tracing-in-unreal-engine),
  Skin Cache e proxy per il ray tracing. In High ed Epic Hit Lighting è
  previsto per i riflessi (modo 2). I raggi secondari usano la cache delle
  superfici. Le soglie condivise `r.LightCulling.MinSampleWeight=0.001` e
  `r.LightCulling.LightAttenuationFalloff=0.18` conservano i valori del
  [motore 5.9](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes).
  [Substrate](https://dev.epicgames.com/documentation/unreal-engine/overview-of-substrate-materials-in-unreal-engine) usa il GBuffer Blendable a una chiusura per pixel.
- In Medium il valore effettivo per la raccolta di Lumen è
  `r.Lumen.FinalGatherMethod=0` (Irradiance Field Gather). In High ed Epic
  è 1 (Screen Probe Gather). `-VoxSoftware` permette di escludere DXR.
- Le VSM restano disponibili per le luci che le usano. Il passaggio
  identificato da PerfToolset per le luci locali è One Pass Projection.
  In 5.9 questo passaggio ignora `r.Shadow.Virtual.ProjectionResolutionScale`.
  La variante `AsyncProjection=1` ha dato 16,00 ms contro 15,94 ms a parità
  di prova con bias 2,5. Si conserva il valore 0. Le luci della casa sono
  locali. Il filtro stocastico per le direzionali non interviene in questa scena.
- Significance Manager controlla le distanze dalle camere locali quattro volte
  al secondo quando sono presenti più personaggi. Oltre 22 m esclude il corpo
  dal calcolo delle ombre, sotto 18 m lo riammette. La fascia fra i limiti
  evita cambi continui. Voce, animazione e replica rimangono invariate.
- Il generatore FBX smette di generare UV di lightmap per le mesh statiche.
  Il materiale delle foglie ha un limite di 28 cm, quello delle cuffie di 1 cm
  e la fodera di 9 cm. Il movimento delle foglie e dell'archetto si esclude
  oltre i 12 m. La fodera procedurale si esclude oltre i 24 m. I nuovi parametri
  dei generatori valgono alla prossima importazione. La verifica di sola
  lettura non salva i pacchetti della copia di lavoro.
- SVT è previsto per rivestimenti a potenza di due da 4096 pixel in su.
  I rivestimenti attuali sono al massimo da 2048. La pianta interattiva
  usa la geometria delle singole foglie. In questa mappa mancano paesaggi,
  vegetazione densa e terreni da comporre con RVT.
- Il gioco usa IoStore e Oodle Kraken. La verifica di
  [PSO Precaching](https://dev.epicgames.com/documentation/en-us/unreal-engine/pso-precaching-for-unreal-engine)
  richiede una build cotta. Anche con la variabile a 1 il motore esclude
  il percorso con `WITH_EDITOR`. La compilazione a freddo e i tempi dopo il
  caricamento si misurano separatamente.

### Ripetere la verifica

Dopo la compilazione con `.\Tools\build.ps1 -Gioco`, dalla radice eseguire
un comando per volta. Le prove della casa, del cinema e delle luci verificano
le opzioni effettive dal registro di avvio e la data di ciascuna immagine.

```powershell
.\Tools\demo.ps1 -Verifica -ControllaCasa
.\Tools\demo.ps1 -Verifica -ControllaCasa -Leggera
.\Tools\demo.ps1 -Verifica -ControllaLuci
.\Tools\demo.ps1 -Verifica -ControllaLuci -Leggera
.\Tools\demo.ps1 -Verifica -Cinema
.\Tools\demo.ps1 -Verifica -Cinema -Leggera
.\Tools\foto.ps1 -Gruppo -SoloLuceCasa -Risoluzione 1920x1080 -SenzaBuild
.\Tools\foto.ps1 -Gruppo -SoloLuceCasa -Risoluzione 1920x1080 -SenzaBuild -Leggera
.\Tools\demo.ps1 -Verifica -ControllaCasa -Profilo Medium
.\Tools\demo.ps1 -Verifica -ControllaCasa -Profilo Epic
.\Tools\profilo_ue.ps1 -Profilo High
.\Tools\test.ps1 -SenzaBuild
```

Nella prova della sala ho confrontato i PNG della Stanza 2. La parte di
immagine sotto 8 su 255 scende dal 37,2% al 18,1% nel profilo alto, con
la somma pesata 0,2126 R + 0,7152 G + 0,0722 B sui valori dei file. Durante
il film il valore medio del fotogramma `buio.png` passa da 5,3 a 5,4 su 255.
Le cifre descrivono gli scatti salvati e non misurano la luminanza fisica.

### Foyer con sette personaggi

La prova locale usa sette copie animate di `SK_Persona` e la camera
dell'osservatore a 1080p. Ciascun corpo ha 182.322 triangoli. Si vedono
sette pose in movimento, senza traffico di rete e senza luce aggiunta alla
camera. I numeri sono mediane e 95° percentili in ms. Il test di gruppo
non ha il limite a 60 fps. Ogni riga è una sessione nuova con gli shader
già compilati. Il primo avvio a freddo, con un solo intervallo valido, è
stato scartato e lo strumento ora richiede almeno 60 intervalli.

| Profilo | Campioni | GPU | Intervallo | fps dalla mediana |
|---|---:|---:|---:|---:|
| High, DXR e MegaLights | 315 | 7,98 / 8,29 | 9,49 / 10,96 | 105 |
| High, percorso software | 231 | 11,58 / 12,02 | 12,95 / 13,90 | 77 |
| Medium | 287 | 9,20 / 9,51 | 10,41 / 11,10 | 96 |
| Leggero | 363 | 7,24 / 7,72 | 8,23 / 9,10 | 122 |

Il confronto fra le due righe High varia insieme il tracciamento di Lumen
e le luci dirette. Non attribuisce il guadagno di 3,60 ms a una sola funzione.
La CPU del gioco passa da 2,14 ms in software a 2,25 ms con DXR.

Prima di intervenire sul profilo High ho usato Unreal MCP nella partita
e i tre strumenti della suite PerfToolset, con la proiezione delle ombre
originale. Il campione di `TriggerGPUProfile` segnava 15,65 ms sulla coda
grafica, dei quali 8,35 per `RenderVirtualShadowMaps(Non-Nanite)`.
Il costo di `LumenScreenProbeGather` era 1,06 ms. Durante le letture per
passaggio ho portato `r.RDG.AsyncCompute` a 0 e l'ho ripristinato a 1
via MCP. La misura con `GetFrameTimings` ha registrato 3,92 ms di gioco,
17,59 ms di rendering e 15,74 ms di GPU. Un campione di `GetProcessMemory`
riportava 2,54 GiB fisici usati dal processo. Non è una misura della VRAM.

Due catture finali High con PerfToolset e calcolo asincrono sospeso
mostrano il passaggio MegaLights della luce diretta a 1,62 e 1,64 ms.
Il tracciamento hardware dei campioni richiede rispettivamente 0,32 e
0,33 ms, già inclusi. Il tempo della coda grafica è 8,08 e 13,83 ms.
Nel secondo fotogramma il filtro della cache di Lumen da solo richiede
3,17 ms. Questi due fotogrammi confermano il percorso di rendering.
Per valutare la fluidità uso le serie con calcolo asincrono riattivato.

Nella traccia indipendente con calcolo asincrono attivo, [Unreal Insights](https://dev.epicgames.com/documentation/unreal-engine/unreal-insights-in-unreal-engine)
ha registrato 297 fotogrammi fra 21 e 26 s. Il ramo più costoso di
`RenderVirtualShadowMaps` ha richiesto 9,60 ms medi per fotogramma.
[Memory Insights](https://dev.epicgames.com/documentation/unreal-engine/memory-insights-in-unreal-engine)
ha esportato un primo campione di 2.500.000 allocazioni a 23 s.
Fra le etichette visibili figurano `MorphVertexBuffer`, `SK_Persona` e
`T_Passatoia_Rilievo`. Alcuni eventi di allocazione erano incompleti.
I valori includono l'editor, le sue riserve e la strumentazione.
Non li uso per dedurre risparmi o dimensionare il pool delle texture.

### Audit degli asset

Eseguire con l'editor chiuso e senza salvare i pacchetti.

```powershell
. .\Tools\comune.ps1
Stop-VoxSeEditorAperto 'audit' 'serve un solo Unreal alla volta'
& (Get-VoxEditorCmd) $Uproject -RenderOffscreen "-ExecutePythonScript=$Progetto\Tools\audit_grafica.py" -unattended -NoP4 -nosteam -nosound
```

Il rapporto locale `Saved/audit_grafica.json` distingue asset, pacchetti,
dipendenze hard, collisioni e dimensioni effettive su disco. UE 5.9 e
Python 3.13.17 hanno letto 318 pacchetti senza errori, con 86 statiche,
3 mesh scheletriche, 88 texture e 4 Blueprint di manichini e rig.
83 statiche hanno Nanite. Le eccezioni sono `SM_Lampada`, `SM_TV` e
`SM_Targhetta`, senza utilizzatori hard nel registro. Tutte le statiche
dichiarano collisioni semplici. I cinque materiali Masked appartengono
ai manichini. Nessuno è negli slot delle statiche VoxShow.
Il registro non espone il formato di tutte le texture. Il rapporto indica
le stime mancanti e non le sostituisce con zeri.

Nella copia esaminata la generazione delle UV di lightmap risultava
ancora spuntata su tutti gli 86 LOD0, inclusa la pianta, e gli undici
materiali e istanze di cuffie e fodera non avevano limite WPO.
L'importatore ora imposta e verifica la proprietà anche dopo Interchange.
I materiali sorgenti sono stati corretti. I dati dei binari già presenti
rimangono quelli fotografati dall'audit finché non vengono rigenerati.

### Confronto della casa e del cinema

Mediana / 95° percentile, millisecondi, 180 fotogrammi a 1080p per vista.
Le colonne «prima» riportano i profili storici. Nelle righe High il confronto
include il passaggio da Epic al vero High oltre alle modifiche alla luce.
Le prime cinque viste provengono dal 035 alla partenza del lavoro.
Per platea e palco i registri del 035 precedono anche l'ultima rifinitura
del soffitto della cabina. Sono riferimenti storici per il percorso.
Il confronto fra i due High nella foto di gruppo è più indicato per isolare
il contributo dei diversi sistemi d'illuminazione.

| Profilo | Scena | GPU prima | GPU dopo | Fotogramma prima | Fotogramma dopo |
|---|---|---:|---:|---:|---:|
| High | Corridoio | 13,09 / 13,68 | 6,96 / 7,11 | 16,67 / 16,77 | 16,67 / 16,67 |
| High | Foyer | 11,58 / 11,79 | 6,38 / 7,21 | 16,67 / 16,69 | 16,67 / 16,68 |
| High | Ristoro | 10,72 / 11,17 | 6,05 / 7,05 | 16,67 / 16,68 | 16,67 / 16,69 |
| High | Stanza 2 | 11,65 / 11,93 | 6,52 / 6,93 | 16,67 / 16,68 | 16,67 / 16,68 |
| High | Proiezione | 13,08 / 13,34 | 7,33 / 7,88 | 16,67 / 16,69 | 16,67 / 16,68 |
| High | Platea | 15,08 / 15,93 | 7,54 / 7,71 | 16,67 / 16,67 | 16,67 / 16,67 |
| High | Palco | 15,80 / 16,60 | 7,80 / 8,58 | 16,77 / 17,77 | 16,67 / 16,68 |
| Leggero | Corridoio | 19,34 / 19,54 | 12,54 / 12,74 | 20,33 / 21,61 | 16,67 / 16,68 |
| Leggero | Foyer | 8,27 / 10,07 | 8,42 / 9,29 | 16,67 / 16,68 | 16,67 / 16,68 |
| Leggero | Ristoro | 7,41 / 8,05 | 6,79 / 7,04 | 16,67 / 16,68 | 16,67 / 16,68 |
| Leggero | Stanza 2 | 6,35 / 7,32 | 5,93 / 7,84 | 16,67 / 16,68 | 16,67 / 16,68 |
| Leggero | Proiezione | 11,97 / 12,49 | 11,02 / 11,43 | 16,67 / 16,68 | 16,67 / 16,67 |
| Leggero | Platea | 12,34 / 12,58 | 11,45 / 11,79 | 16,67 / 16,68 | 16,67 / 16,68 |
| Leggero | Palco | 16,47 / 17,00 | 12,54 / 13,20 | 17,56 / 18,76 | 16,67 / 16,68 |

La GPU del foyer leggero è salita di 0,15 ms in mediana. Il 95° percentile
della GPU nello studio 2 leggero è salito da 7,32 a 7,84 ms. Entrambi
rispettano i 16,67 ms per fotogramma. Nel corridoio leggero la mediana
dell'intervallo scende da 20,33 a 16,67 ms, da circa 49 a 60 fps.

La prova aggiuntiva Medium registra 5,41 ms di GPU nel corridoio, 5,48 nel
foyer, 5,11 al ristoro, 5,29 in Stanza 2 e 5,55 in proiezione. In ogni
vista il 95° percentile dell'intervallo è 16,68 ms.

### Verifica della consegna

- Build Development per editor e gioco riuscite. Test VoxShow 51 su 51,
  controlli di pianta 64 su 64, test dell'importatore 5 su 5.
  Restano le 14 righe di avvio `Condition failed` del motore già note nel 003.
- In High e leggero, prove completate per casa, tre atmosfere con tenda aperta
  e chiusa, ingresso e uscita dalla platea, poltrona, proiezione, focus, pausa,
  ripresa e ritorno alla guida. Le sei serie contengono 174 scatti a 1080p.
  Ripetuta su Medium la prova della casa con due giri della scala.
- Traccia High finale di otto secondi con `Tools/profilo_ue.ps1`. I 853
  campioni misurano 9,36 / 10,41 ms per fotogramma, 7,95 / 8,26 ms di GPU
  e 2,80 / 3,58 ms di gioco, con strumentazione attiva. Nei cinque secondi
  centrali Insights vede MegaLights su 533 fotogrammi e il lavoro di
  preparazione dei raggi hardware di Lumen. Il confronto non usa la somma
  delle durate dei passaggi asincroni. La seconda esportazione contiene
  4.533.036 allocazioni e riporta ancora anomalie MemAlloc.
- Non sono stati verificati otto PC in rete, un PC di fascia bassa, altri
  driver o una sessione prolungata. La prova in software sulla RX 9060 XT
  non simula le risorse di una scheda più vecchia.

### Pacchetto Windows Development

Collaudo locale separato in `Saved/Collaudo038/Windows` preparato con
BuildCookRun, senza creare o distribuire lo zip della serata. Il registro
`cook038.log` conferma IoStore e Oodle Kraken livello 4, con contenitori
`.utoc` e `.ucas`. Il gioco registra AsyncLoading2, thread di caricamento
e post-caricamento asincrono attivi. Il registro e la convalida confermano
il precalcolo dei PSO attivo nell'eseguibile.

| Foyer a 1080p | Campioni | GPU mediana / p95 | Intervallo mediana / p95 | fps dalla mediana |
|---|---:|---:|---:|---:|
| High, 8 secondi | 860 | 7,96 / 8,27 ms | 9,27 / 10,26 ms | 108 |
| Epic, 5 secondi | 415 | 10,15 / 11,02 ms | 12,02 / 14,53 ms | 83 |

La prima apertura con statistiche a schermo ha segnalato 33 PSO mancanti
e 15 ritardi. In due avvii successivi senza sovrimpressione con
`r.PSOPrecache.Validation=2`, il conteggio è di 32 mancanze entro il
fotogramma 2 in entrambi i casi, senza ulteriori mancanze negli otto
secondi della misura. Con `r.PSOPrecache.Resources=1` la mediana è di
9,37 ms contro 9,33 ms con il valore standard 0. Si conserva 0.
Il dato di regime non esclude scatti al primo avvio, cambi di driver o
passaggi in ambienti non ancora visitati.
