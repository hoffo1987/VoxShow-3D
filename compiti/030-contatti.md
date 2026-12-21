# 030 Seduta e contatti in sala

Di: Astra · Stato: integrato in `main` · Tappa: M1

## Cosa

Far cedere la seduta sotto il lettore e al contatto con un oggetto, ridurre le compenetrazioni di foglie, filo e oggetti impugnati.

## Criteri

- [x] Prova del carico, recupero graduale e impatto del libro nei due profili.
- [x] Movimento del giocatore seduto e ripristino degli oggetti a fine prova.
- [x] Contatti della chioma, del cavo e della presa, con diagnostica della tenda.

## Contratti usati

Prova locale del 014 con gli arredi del 024. Stesse 19 masse, stessi comandi. Nessuna modifica al gioco in rete.

## Domande

Per Claude: la [#28](https://github.com/hoffo1987/VoxShow-3D/pull/28)
è il 024 degli arredi su questo ramo, già pubblicata prima di `fabbdce`.
Il 024 della casa in rete su `main` resta un compito distinto. Ho tenuto
liberi 025–029 e ripreso dal 030.

## Consegna

Ramo `astra/030-contatti`.

Mantenere le collisioni della seduta allineate alla superficie. Registrare la mira prima di intervenire sul comando intermittente della tenda.

Il telaio resta fisso. I due posti cedono di 3,05 e 3,75 cm con il lettore al
centro. Ogni posto ha una molla smorzata, un volume UCX in traslazione e la
fodera visibile che si comprime alla stessa quota. La camera segue la media.
Nel primo tentativo il guanciale generava urti continui. Ora un appoggio
persistente non dà un nuovo impulso. In un secondo tentativo il ridimensionamento
dell'UCX interrompeva il sostegno del libro durante il rimbalzo. Per questo la
ripresa controlla il fondo del libro anche tra l'impatto e il ritorno a riposo.

La mano verifica l'ingombro con una sfera di raggio variabile. Il cavo delle
cuffie separa i tratti distanti lungo il filo. La ripresa delle cuffie passa
nei due profili, inclusi lo sgancio e l'appoggio di taglio. La chioma scambia
impulsi con sonde distribuite su ciascuna lamina. La prova della rivista nei
due profili dà zero scambi a vuoto, 7 contatti con la rivista e 17 fra lamine,
picco 20,57 cm e residuo inferiore al millimetro dopo 3,25 s. Queste sonde
non escludono incroci tra i bordi fini. Il cavo non trascina gli oggetti.

Entrambi i giri completi con 19 oggetti e 53 foto sono riusciti. La tenda
ha risposto da (132, 186, 162) cm locali verso (0,357, 0,931, 0,070) a
229,4 cm dal centro finestra. Raggio oggetti a vuoto, VoxStudioWindow_0
raggiungibile. Inversione al 41,1% in alto e 40,2% in leggero dopo circa 0,57 s.
Il 16 dicembre restava aperta l'anomalia del 014. Il comando è invariato.

In `-Verifica -FilmSeduta` a 30 fps la compressione media passa da 3,400 cm
al fotogramma 42 a 1,842 dopo 5 fotogrammi di recupero e zero all'83. Il libro
cade a partire dal fotogramma 84. Al 95 il suo centro è a 44,36 cm invece di
41,82 nella prova scartata. La base resta entro il limite di affondamento di
5 mm rispetto all'UCX. Il cedimento è uniforme per posto. Le piccole pieghe
del tessuto non hanno una propria collisione. Le prove automatiche ignorano
la rotazione del mouse esterno che aveva spostato una ripresa fuori campo.

Vista 6 a 1920 × 1080 in tempo reale con `-Verifica -SoloMicrofono` prima
di isolare la camera dei test dal mouse. i5-14400F, RX 9060 XT, RAM 16 GB.
Mediana / p95 in ms per 180 campioni. Carico esterno non isolato.

| Profilo e versione | Gioco | Rendering | GPU | Intervallo |
|---|---:|---:|---:|---:|
| Alto 024 | 1,93 / 2,56 | 16,91 / 18,39 | 15,63 / 16,05 | 16,88 / 18,58 |
| Alto 030 | 1,96 / 2,41 | 16,99 / 18,47 | 15,61 / 16,01 | 16,99 / 18,49 |
| Leggero 024 | 1,57 / 1,85 | 10,01 / 10,60 | 9,04 / 9,20 | 10,00 / 10,65 |
| Leggero 030 | 1,84 / 2,35 | 10,02 / 10,94 | 8,95 / 9,14 | 10,03 / 10,95 |

Build Development di editor e gioco riuscite. Superati 27 test VoxShow e 64 controlli
della pianta. Restano le 14 righe «Condition failed» all'avvio dei test, già note nel 014.

### Isolamento dei comandi nella prova della tenda · 18 dicembre 2026

Il registro `demo-leggera-backup-2026.12.16-15.14.19.log` mostra l'errore dopo la foto 25,
prima della pressione di F. Allora mancava la diagnostica della mira. Nei dodici giri successivi
con diagnostica, sei per profilo, tutte le 125 letture della fase 56 mostrano la stessa posizione
e il suggerimento «Abbassa la tenda». La causa del singolo errore resta incerta.

Con `-VoxDemoVerifica` la sala ora ignora anche i tasti fisici della finestra durante la prova.
Prima si bloccava solo la rotazione del mouse. Nell'attesa di un secondo davanti al divano
un passo indietro poteva spostare la mira oltre i 245 cm e H poteva nascondere la guida.
I comandi simulati arrivano direttamente al controller. Alla chiusura la prova riabilita
l'ingresso soltanto se l'aveva disattivato. La fase 56 distingue ora guida nascosta,
finestra fuori mira e suggerimento inatteso. La visita manuale conserva i comandi e le distanze.

Per ripetere il giro usare `Tools/demo.ps1 -Verifica`, poi aggiungere `-Leggera`.
Tra la foto 25 e la 29 si controllano la guida, la discesa, l'inversione e la risalita.
