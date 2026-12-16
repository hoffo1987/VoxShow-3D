# 035 Il cinema nella prova locale

Di: Astra · Stato: in revisione · Tappa: M1

## Cosa

Ricostruire sotto la cabina una grande sala cinematografica percorribile e provare il passaggio dalla proiezione in sala al film a schermo intero.

## Criteri

- [x] Platea in pendenza, file e corsie percorribili, palco, soffitto e arredi esclusivi del cinema.
- [x] Passaggio reversibile al film, con sfocatura progressiva della sala e continuità del video.
- [x] Verificare il percorso, la proiezione, i particolari e i tempi nei due profili.

## Contratti usati

Prova `-VoxDemo`, accesso e cabina del 031. Pianta e rete invariate.

## Domande

Nessuna.

## Consegna

Ramo locale `astra/035-cinema`, [bozza #34](https://github.com/hoffo1987/VoxShow-3D/pull/34).

Rifacimento su richiesta dell’utente. Prototipo locale.

## Come provarlo

Da `Prova-Cinema.cmd` o `Prova-Cinema-Leggera.cmd` si parte al centro della platea.
Per vedere un proprio MP4 locale basta trascinarlo sul lanciatore. Con **F** vicino
a una poltrona libera si prende posto. **G** alterna la sala e il film anche in piedi.
**L** alza e abbassa le luci. **H** nasconde la guida. Nell'altra direzione si può
raggiungere la cabina dal gioco con `Prova-Sala.cmd` e scendere le scale.

## Scelte di scena

Ho preso come riferimenti visivi il boccascena del Grand Rex nelle
[foto di Time Out](https://www.timeout.com/film/the-50-most-beautiful-cinemas-in-the-world),
le fasce luminose e i profili dei palchi del
[Royal Tuschinski](https://www.pathe.nl/en/info/discover-the-royal-theatre-tuschinski)
e i particolari delle sedute di
[Everyman Birmingham](https://www.everymancinema.com/venue-private-hire/x0vhe-everyman-birmingham-mailbox/).
I modelli e il disegno dei motivi sono originali.

La vecchia sala era larga 7 m, con due file da quattro e un telo da 4,32 m.
La nuova platea occupa circa 29,7 × 20,8 m sotto casa. Quattordici file di
venti poltrone, tre scale, un dislivello di 4,76 m dal fondo alla ribalta,
schermo da 11,20 × 6,30 m. Gli otto nuovi modelli di Blender sono in
`Modelli/Stanze/`. L'allestimento è in `VoxAuditorium.cpp`, agganciato al
volume della cabina. Il tag `VoxCinemaSchermo` conserva la direzione verso
il pubblico e la larghezza in metri in scala X. Nessuna scrittura sulla mappa.

- Ho sostituito la scacchiera grigia della prima prova abilitando le istanze
  sui quattro materiali di base. La verifica intercetta l'avviso del motore
  sul materiale predefinito. In alto risultano 56 mesh Nanite su 56.
- Ho rialzato l'arco per far leggere i festoni e alternato i ventagli con
  l'intarsio del faro. La fodera delle quinte è una superficie ondulata continua.
  File, schienali, lampade di cortesia e biglietto si vedono da vicino nelle foto.
- Per ridurre il costo ho separato le luci dei due piani e rivisto le ombre
  del rimbalzo della proiezione e delle plafoniere. A parità di vista centrale
  prima di queste modifiche la mediana GPU era 17,27 ms in alto e 17,53 ms in
  leggero. Le misure sono indicative, il carico del PC condiviso varia.

## Proiezione e limiti

`VoxCinemaPreview.cpp` apre in locale un solo lettore Electra. Il piano 3D e
il fotogramma sovrapposto in Slate leggono la stessa texture. Il focus
centra lo sguardo, sfoca la sala, ingrandisce il quadro rispettandone le
proporzioni e ripristina la visuale. La poltrona usa il metodo della demo,
con la capsula ferma nel punto di accesso. Quattro posti con popcorn sono
riservati alla scenografia. Le porte laterali e la finestra del proiettore
sono scenografiche. La scala di accesso è percorribile.

Il corto originale *Stella sette* è rigenerabile con `Tools/film_cinema.ps1`
e `Tools/film_cinema.py`. Verificati 480 fotogrammi H.264, traccia AAC stereo
di 20 secondi e quattro battute sintetiche italiane. Le prove senza finestra
riconoscono la traccia e disattivano l'uscita audio. Nelle clip della galleria
la traccia del corto è stata rimontata sul tempo indicato dal lettore.
L'ascolto dentro la partita non è stato verificato. Nessun accesso al
microfono, trasporto di rete, aggancio a una take o modifica alla serata
condivisa. La richiesta successiva sui due corridoi è descritta nel brief
locale separato, fuori da questa modifica.

## Verifiche della platea

Con `-Verifica -Cinema` e la variante leggera ho controllato la seduta,
l'avanzamento del video durante il focus, il ritorno alla stessa inquadratura,
il percorso della corsia fino alla ribalta e ritorno, le luci e l'inversione
a metà del focus in piedi. Diciannove foto per profilo. Con
`-Verifica -FilmCinema` ho acquisito altri 133 fotogrammi per profilo a
passo fisso di 30 fps. Galleria locale in `Saved/Foto/Cinema.html`.

i5-14400F, RX 9060 XT, 16 GB. Mediana / p95 in millisecondi, 180 fotogrammi
in tempo reale per vista a 1920 × 1080 prima della scrittura del PNG.
Limite di 60 fps per il cinema. La vista 6 del microfono è senza limite.
In leggero la risoluzione interna è all'80%.

| Profilo | Vista | Gioco | Rendering | GPU | Intervallo |
|---|---|---:|---:|---:|---:|
| Alto | Platea | 1,84 / 2,14 | 15,87 / 17,30 | 13,91 / 15,25 | 16,67 / 16,74 |
| Alto | Palco | 1,91 / 2,32 | 16,47 / 18,21 | 14,01 / 15,22 | 16,67 / 17,14 |
| Leggero | Platea | 1,63 / 2,12 | 3,84 / 5,06 | 5,08 / 5,23 | 16,67 / 16,68 |
| Leggero | Palco | 1,70 / 2,38 | 3,46 / 5,61 | 7,05 / 8,10 | 16,67 / 16,70 |
| Alto | Studio 01, vista 6 | 1,84 / 2,16 | 16,46 / 17,77 | 15,13 / 15,35 | 16,45 / 17,77 |
| Leggero | Studio 01, vista 6 | 1,77 / 2,16 | 10,36 / 11,19 | 9,24 / 9,47 | 10,36 / 11,12 |

La mediana dell’intervallo sul microfono nel 031 era di 16,89 ms in alto e
11,01 ms in leggero. Le differenze comprendono le correzioni del 034 ai costi
delle luci e della geometria di riserva. Non è possibile attribuirle al solo cinema.

## Ripetibilità e integrazione

Il ramo è allineato al 034 in `main`, commit `e8273a3`. Compilati editor e gioco
in Development. Su questa copia è stato aggiornato anche il personaggio dal
sorgente del 017, con `modelli.import_one`, conservando le clip e i materiali.
Verificate le 36 forme. Superati i 51 test VoxShow, i 64 controlli della
pianta e le 3 prove di `Tools/prova_modelli.py`. Restano le 14 righe
«Condition failed» prima dell'avvio dei test, già segnalate nel 014.

Nell’ultima prova prima di riallineare il ramo sono riuscite anche le due visite
complete della Stanza 1 con 53 foto per profilo e le riprese del focus.
Dopo l’allineamento ho ripetuto i controlli in platea e sul microfono, compresi
mira e voce simulata, in entrambe le rese.

Nel percorso della casa la prima risalita dopo l'allineamento si è fermata
a Y −206,53 cm, Z −237,31 cm. Sulla scala le pedate da 24 cm sono più corte
del raggio di 34 cm della capsula. Ora un piano continuo segue la pendenza
solo per il personaggio. Per oggetti e camera restano i venti gradini.
Dopo la correzione, `-Verifica -ControllaCasa` ha controllato gli 11 varchi
e completato due volte consecutive discesa, ingresso in platea e risalita
senza riposizionare la capsula fra i due giri. Tempi di risalita di 3,57 e
3,58 s in alto, 3,57 e 3,57 s in leggero. Le viste dalla platea in questa
prova hanno una mediana dell'intervallo di 16,67 ms in entrambi i profili.

### Raccordo con la [prova dei corridoi](https://github.com/hoffo1987/VoxShow-3D/pull/33)

Il 035 usa la cabina del 031 in `L_Casa`. Il 036 usa `L_Bivio`. Le due prove
restano distinte. All’integrazione servono entrambi gli avvii di
`Tools/demo.ps1` e i comandi e le verifiche di entrambi i rami in
`VoxStudioPreview.cpp` e `.h`. Conservare l'ingresso dal foyer del 036 e
l’avvio diretto del cinema del 035.

Per la geometria, il parametro `Booth` di `DressVoxCinema` è il centro della
cabina nel riferimento locale della scena. Lo scarto rispetto a
`VoxAuditorium::PlanBooth` trasla anche gradoni, luci e poltrone.
Dopo i venti scalini il varco ai piedi misura 112 cm. Per adattare il volume
del riverbero del 036, il fondo della nuova platea è a −3,60 m e la ribalta
scende a quota pavimento −8,36 m. Verificare anche la zona della rampa,
la corrispondenza fra schermo e cabina e il cammino dal nuovo foyer alla
ribalta e ritorno. Il 035 non modifica le regole della voce.
