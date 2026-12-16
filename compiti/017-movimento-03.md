# 017 Movimento e mimica del doppiatore 03

Di Astra · Consegnato nella [#21](https://github.com/hoffo1987/VoxShow-3D/pull/21) in bozza · M1

## Cosa

Dare al 03 una recitazione riconoscibile dal primo passo. L’utente ha scelto la commedia fisica con
anticipi, slanci e pose esagerate dopo aver visto il primo filmato basato sul retarget. La decisione 24
autorizza movimenti originali per questo personaggio.

## Criteri

- [x] Produrre il movimento sul corpo effettivo del giocatore e conservarne prima persona, capsula e replica.
- [x] Riprendere la stessa sequenza da più angoli, misurare gli appoggi e i cambi bruschi di posa.
- [x] Verificare mimica, 32 forme facciali, livello della voce e posa bloccata delle fotografie.
- [x] Compilare, provare la sala nei due profili e misurare il costo di sette corpi visibili.

## Contratti usati

Decisioni 21, 23 e 24. Personaggio del 006, materiali e retarget del 007, corpo del giocatore del 011,
prova locale del 013 e studio del 014. Ramo `astra/017-movimento-03` dal 014 a `dc97c4a`, aggiornato
alla [#17](https://github.com/hoffo1987/VoxShow-3D/pull/17) a `fcb63ad`.

I dodici movimenti di riferimento del progetto provengono da `Templates/TemplateResources/High/Characters`
di Unreal 5.9 tramite `Tools/modelli.ps1` e `Tools/modelli.py`. I contenuti dei modelli di progetto sono
inclusi nella [licenza Unreal di Epic, sezioni 1, 2 e 5b](https://www.unrealengine.com/eula/unreal).
Rimangono disponibili per le fotografie, il pupazzo di prova e i controlli delle risorse.
Nessuna risorsa esterna aggiunta. Le riprese e i binari restano locali.

## Domande

Nessuna.

## Consegna

### Come si muove il 03

`VoxLocomotion.cpp` costruisce la posa dallo scheletro del 03 ad ogni valutazione di `AVoxCharacter`.
Il giocatore si muove senza usare le clip del manichino. Le chiavi della camminata e della corsa
descrivono in centimetri il richiamo del tallone, il passaggio, lo slancio e la rullata. Il tempo
della falcata segue la velocità locale. La fase resta continua anche attraversando la retromarcia.

A riposo il 03 inclina la testa e porta una mano al fianco. Si raccoglie prima della falcata,
cammina a mento alto con un secondo rimbalzo, poi alza le ginocchia e porta indietro i gomiti
nella corsa. In frenata allarga le dita, si sbilancia all’indietro e recupera l’equilibrio con
un passo. Lo sguardo anticipa il busto nella girata. Nel salto un braccio si tende in avanti,
l’altro si apre dietro. Il bacino assorbe il peso e risale con un piccolo contraccolpo.

`VoxShoe.h` ricava i tasselli della suola dalla posa di riferimento. Il punto d’appoggio si conserva
nel mondo mentre il peso passa dal tallone alla punta. La quota del bacino segue l’estensione utile
delle gambe. La cinematica inversa di `AnimationCore` risolve anca, ginocchio e caviglia senza
allungare le ossa. Il vincolo si rilascia quando si alza il piede e si azzera dopo una discontinuità
di tempo o posizione. `VoxBodyMesh.h` aggiorna il volume di disegno sulla posa completata per evitare
scie nell’ombra delle scarpe. Prima persona, visibilità del corpo, capsula e replica restano quelle del 014.

### Recitazione e prove in studio

Le clavicole partecipano al respiro. Il braccio parte prima del polso e le dita si aprono durante
la battuta. `VoxMouth.cpp` usa il livello della voce prima del volume dell’ascoltatore. L’attacco
sposta lo sguardo, poi alza un sopracciglio e accenna un sorriso asimmetrico. Nella pausa gli occhi
si abbassano. In corsa il 03 tende il sopracciglio e in frenata spalanca gli occhi anche in silenzio.
Questi gesti lasciano indipendente la mandibola. Le fotografie in posa bloccata tengono a riposo
le altre forme. Il segnale disponibile non distingue fonemi.

Sul dialogo l’apertura della bocca coincide con quella del retarget corretto in tutti i 90 campioni,
con massimo 0,99935. Il battito si chiude al campione 48. Il sopracciglio sinistro arriva a 0,687
durante la battuta e a 0,922 nella frenata silenziosa.

### Misure sullo stesso percorso

Le tre colonne corrispondono alla base del 014 con la sola sonda del 017 (`3e57176`), al primo
intervento sul retarget (`c52c113`) e al movimento originale a `28fb8db`. Il filmato affianca le ultime due.
Nello sfondo si vedono alcuni aggiornamenti dello studio fra le sessioni. Modello, velocità,
rotazione della capsula, percorso e punto di vista delle sei riprese comuni sono gli stessi.
I CSV delle cinque viste di movimento coincidono fra loro e lo stesso vale per le tre viste in studio.

| Misura | Base | Retarget corretto | Pose originali |
|---|---:|---:|---:|
| Cammino | 197,83 cm/s | 1,98 cm/s | 0,55 cm/s |
| Corsa | 154,54 cm/s | 2,32 cm/s | 0,29 cm/s |
| Frenata | 257,87 cm/s | 11,00 cm/s | 12,73 cm/s |
| Rotazione | 87,05 cm/s | 43,40 cm/s | 11,77 cm/s |
| Diagonale | 236,00 cm/s | 46,40 cm/s | 36,61 cm/s |
| Inversione | 255,31 cm/s | 34,59 cm/s | 33,06 cm/s |
| Media di tutti gli appoggi | 142,49 cm/s | 14,98 cm/s | 9,39 cm/s |
| Intervalli di appoggio | 345 | 241 | 265 |
| Penetrazione massima nei campioni | 5,77 cm | 0,00 cm | 0,00 cm |
| Fotogrammi con penetrazione oltre 1 mm | 203/255 | 0/255 | 0/255 |
| Massima variazione tra rotazioni successive | 37,75° | 21,55° | 35,24° |

Lo scivolamento è la velocità media orizzontale in appoggio. Con la nuova fase cambiano gli istanti
di contatto. Solo 26 intervalli fra le ultime due versioni corrispondono allo stesso tassello della
stessa scarpa nello stesso istante. Su questo sottoinsieme la media passa da 8,69 a 3,49 cm/s.
Restringendo la soglia da 1,5 cm a 5 mm su tutte le fasi si passa da 12,82 a 8,86 cm/s.
Durante la camminata la suola più alta arriva a 11,2 cm contro 6,7 cm nel retarget corretto.
Almeno una suola rimane a circa 1,6 mm da terra nei 52 fotogrammi del cammino.
In corsa entrambi i piedi superano 1,5 cm in 10 fotogrammi su 34.

La prima prova originale riportava per un fotogramma il tallone destro nella posa di decollo
all’atterraggio. Ora la punta è a 0,76 cm nel primo fotogramma a terra, contro 27,16 cm nella
prova difettosa. La variazione massima fra rotazioni successive all’atterraggio scende da 96,77°
a 13,53°. Nella frenata ho ritardato e alzato il piede di richiamo dopo il trasferimento del peso.
Lo scivolamento scende da 48,63 a 12,73 cm/s rispetto al tentativo intermedio. Rimane leggermente
sopra la versione con retarget corretto. Anche il picco di variazione angolare sul percorso completo
è maggiore rispetto a quella versione. Si verifica alla caviglia destra durante l’accelerazione,
al fotogramma 95.

### Come ripetere la prova

Da una copia con la mappa, il modello e la voce di prova già preparati, compilare la versione da riprendere
e scegliere un nome nuovo per ogni serie. La prima versione del filmato affiancato è `c52c113`, con il
retarget corretto. Per tornare fino al movimento iniziale usare invece `3e57176`. Lanciare le riprese
prima su quella versione e poi sul codice finale. Serve un solo editor alla volta.

```powershell
.\Tools\passo.ps1 -Nome Integrata
# Dopo aver compilato la versione con le pose originali
.\Tools\passo.ps1 -Nome Svolta03 -Viste track,stage,side,front,back,feet,face,cloth
python Tools/misura_passo.py Saved/ProveAstra/Integrata/side/gait.csv Saved/ProveAstra/Svolta03/side/gait.csv
python Tools/confronto_passo.py Saved/ProveAstra/Integrata Saved/ProveAstra/Svolta03 Saved/ProveAstra/Teatro017 --scena
```

La misura usa Python 3. Il montaggio usa anche FFmpeg con `drawtext` nel PATH e Segoe UI Semibold
di Windows. `03-in-scena.mp4` presenta l’azione continua da tre quarti e la battuta in studio.
Per il solo piano del corridoio in movimento si usa l’esposizione della foto di gruppo, −0,35 EV.
`Doppiatore-03.mp4` contiene le sei viste affiancate, compresa la ripetizione degli appoggi a metà
velocità con gli stessi fotogrammi. Le riprese di volto, maglia e gesto nello studio usano le
impostazioni della camera della sala. Nessun audio nel montaggio.

La prova avvia Unreal in modalità gioco a 1280 × 720 e 30 Hz fissi. Un attore locale percorre il corridoio
con velocità, orientamento e traiettoria imposti. Le sequenze hanno 255 fotogrammi, inclusi una rotazione
di 180°, un cambio di direzione diagonale e un salto. Il suolo piano è a quota zero. Le tre riprese
in studio durano tre secondi e usano i livelli della stessa voce sintetica. Il microfono rimane spento.

Per ciascuna scarpa si campionano quattro punti della suola con i pesi di caviglia e metatarso.
Si confronta lo stesso punto su due fotogrammi consecutivi se in entrambi è entro 1,5 cm dal suolo.
Il cambio di rotazione fra intervalli comprende anche l’accelerazione intenzionale di un gesto.
Queste misure non coprono ogni vertice della scarpa né i pavimenti irregolari.

### Verifiche locali del 16 dicembre

Compilati `VoxShowEditor` e `VoxShow` in Development con due azioni parallele, senza rigenerare mappa
o modelli. Superati 64 controlli della pianta e 27 test Unreal, inclusi corpo, labiale remoto,
conteggio delle 32 forme, mimica e blocco della posa. La prova del corpo controlla l’alternanza e
il verso dei passi su otto andature, la continuità in retromarcia, l’arresto, la mimica a bocca
chiusa e il primo contatto dopo il salto da fermo e a 155 cm/s. I vettori facoltativi dei pack reali
erano assenti. La valutazione di otto pose ha richiesto in media 0,117 ms da fermo, 0,121 ms in cammino
e 0,126 ms in corsa per fotogramma, senza rendering.

La foto di riferimento di `SK_Persona` usa ancora la clip `Cammina` a 0,5 s e bocca a 0,8.
Per i due avvii di sala ho usato lo script dei file CMD in modalità automatica, `Tools/demo.ps1 -Verifica`
e la variante con `-Leggera`. Entrambe le prove hanno superato le interazioni e prodotto 53 immagini
ciascuna a 1600 × 900. Un’esecuzione intermedia si era fermata alla fase 82, sulla piantana.
Non ho cambiato il controllo né l’oggetto. La causa non è accertata. Il problema non si è ripresentato
nelle successive coppie di prove.

Il modello conserva 184.998 triangoli, 1.294.986 per sette copie. La prova
`Tools/foto.ps1 -Gruppo -Risoluzione 1920x1080 -SenzaBuild` mostra sette corpi animati sul posto nel
foyer con una RX 9060 XT e una sola istanza locale. Sono tempi dell’intero fotogramma, su circa
tre secondi per serie. La prima correzione delle scie nelle ombre ingrandiva di 3,2 volte il volume
del corpo su tutti gli assi, saturando la coda delle ombre virtuali. Ho scartato quella variante.

| Versione | Intervalli | Mediana | 95° percentile |
|---|---:|---:|---:|
| Codice iniziale del personaggio | 139 | 21,55 ms | 23,27 ms |
| Prima correzione delle ombre, scartata | 88 | 34,35 ms | 36,48 ms |
| Retarget corretto con volume aggiornato sulla posa | 136 | 21,87 ms | 23,69 ms |
| Pose originali | 137 | 21,91 ms | 24,38 ms |

Il confronto è indicativo. Le sessioni condividono il PC e lo studio del 014 è stato aggiornato
tra le prove. Il campione non dimostra i 60 fps. Mancano una partita con altre persone, la verifica
su un altro PC e la voce reale in rete.

### Limiti visibili

Resta uno scorrimento in diagonale e nei cambi di direzione. La luce davanti alla finestra
può schiarire molto il viso. Nello studio ho controllato la continuità fra volto, nuca e collo,
la distanza fra polso e fianco, il passaggio delle braccia davanti al busto, le ascelle e i bottoni
in movimento. Di taglio rimangono un piccolo spazio al risvolto e il bordo dentellato della tasca.
Lo spacco sotto l’ultimo bottone lascia vedere il pantalone come previsto in `SK_Persona.py`.
Le riprese non escludono compenetrazioni fra singoli vertici in tutte le pose.

Il cardigan conserva sagoma, trecce, toppe e pesi originali. Ho mantenuto il tessuto vincolato allo
scheletro. Per provare la dinamica secondaria isolerei l’orlo con collisioni sulle cosce e bottoni
solidali alla costa, misurando la differenza sul gruppo di sette prima di introdurla in gioco.
Nessuna riduzione della geometria di primo piano.
