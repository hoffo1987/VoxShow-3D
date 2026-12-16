# 018 Postazione di doppiaggio · Microfono e antipop

Di: Astra · Stato: integrato in `main` · Tappa: M1

## Cosa

Partire dal difetto più visibile dal leggio. Nella foto 6 del 014 i rombi del filtro
si sovrappongono a quelli della griglia. Dietro i fili il cilindro è pieno.
Distinguere la membrana interna, il cestello metallico e il telo davanti alla bocca.
Conservare il punto di lettura e il comando della voce sintetica.

## Criteri

- [x] Capsula, intreccio, sospensione e connettore visibili anche in movimento.
- [x] Tessuto che lascia passare la luce, senza una seconda griglia grossolana.
- [x] Stessa inquadratura in Unreal prima e dopo, due profili e tempi a 1920 × 1080.
- [x] Prova automatica di F e dell'arresto della voce. Verifica delle collisioni dopo l'importazione.

## Contratti usati

Modelli del 006, generazione del 007, prova locale del 013 e del 014.
La separazione delle articolazioni del braccio richiede un compito successivo.

## Domande

Nessuna.

## Consegna

### Integrazione con `main`

Il tessuto dell'antipop è facoltativo. Se manca `M_VoxAntipop`, la sala e
le altre sette postazioni conservano la testata e il telaio. Il registro segnala
l'assenza. La prova delle geometrie ridotte è nel [014](014-studio.md).

### Prova sul ramo di sviluppo

Ramo `astra/018-postazione-doppiaggio` da `astra/014-studio` a `fcb63ad`.

Ho confrontato la disposizione dello [Studio 1 di krADR](https://www.kradr.co.uk/studios/studio1)
e il telaio con snodo del [filtro SM6](https://rode.com/en/accessories/shock-mounts/sm6).
Il modello originale per la sala ha una capsula con due membrane, contatti e isolatori.
Sessanta fili formano il cestello. L'elastico avvolge i perni e il connettore ha una
presa zigrinata, linguetta e manicotto flessibile. Queste parti sono statiche.
La tela ha due direzioni di tessitura e una copertura media quando il singolo filo
diventa più piccolo del pixel. La griglia metallica resta geometria anche nel profilo leggero.

Blender 5.3.1 e Unreal 5.9. Verificati 103.036 triangoli, sei slot assegnati e 19 UCX.
Il [README](../README.md#controllare-il-microfono-in-sala) descrive il percorso di prova.
La verifica mirata con `-FilmMicrofono` ha registrato otto foto e 91 fotogrammi a 30 fps
per profilo, sia con il modello iniziale sia con quello nuovo. Mira a 51,13 cm e
controllo della voce sintetica tramite F in entrambe le visuali. Foto e filmati restano locali.

Tempi di tutta la sala sulla vista 6 a 1920 × 1080. i5-14400F, RX 9060 XT, 16 GB di RAM.
Mediana e 95° percentile in ms su 180 intervalli collezionati prima dei PNG di dettaglio
con simulazione a passo fisso. I tempi dei due thread CPU e della GPU si sovrappongono.

| Profilo e versione | Gioco | Rendering | GPU | Intervallo reale |
|---|---:|---:|---:|---:|
| Alto 014 | 2,05 / 2,44 | 16,04 / 17,07 | 14,94 / 15,17 | 16,07 / 17,14 |
| Alto 018 | 2,04 / 2,61 | 16,15 / 17,32 | 15,01 / 15,20 | 16,16 / 17,43 |
| Leggero 014 | 1,83 / 2,25 | 9,43 / 10,18 | 8,56 / 8,79 | 9,44 / 10,29 |
| Leggero 018 | 1,64 / 2,07 | 9,81 / 10,56 | 8,88 / 9,18 | 9,80 / 10,60 |

Il profilo leggero usa l'80% della risoluzione interna. Una ripresa per combinazione
non isola il costo della mesh dalle variazioni di carico del PC. Nelle viste laterali
la capsula rimane riconoscibile. Nei dettagli molto vicini si distinguono ancora le
estremità di alcuni fili sulla calotta. Rifinire quel raccordo separando la testata.

Build Development di gioco ed editor riuscite, 27 test VoxShow e 64 controlli della
pianta superati. Il registro dei test conserva le 14 righe «Condition failed» del 014.
Il percorso mirato non comprende il giro completo dei 19 oggetti della sala.
