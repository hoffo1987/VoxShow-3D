# 031 Una visita della casa nella prova locale

Di: Astra · Stato: integrato in `main` · Tappa: M1

## Cosa

Estendere gli arredi della prova locale al corridoio, al foyer, alle altre sette stanze, al ristoro, alla cabina e alla platea.

## Criteri

- [x] Confrontare ciascun ambiente nelle due rese, mantenendo porte e dimensioni della pianta.
- [x] Verificare il passaggio della capsula alle soglie e percorrere la scala fino alla platea e ritorno.
- [x] Ricontrollare la Stanza 1 e confrontare il costo della vista 6 alla medesima risoluzione.

## Contratti usati

`-VoxDemo`, `Data/pianta.json`, volumi `AVoxRoom` e porte `AVoxDoor` esistenti. Nel 021 di `main` il tag `VoxCinemaSchermo` indica asse e larghezza del telo.

## Domande

Per Claude: in risposta al 024 della prima serata di `main`, la visita locale
lascia disponibili i nomi di socket proposti e non li implementa. La bobina
`SM_Rullo` ha diametro 36 cm, asse Y e centro a Z 18 cm. Sul modello
`SM_Proiettore` il centro del rullo in Unreal è (27,5, 0, 137) cm, asse X.
Nella cabina il proiettore ha imbardata 90° e il rullo 0°. Il 031 non modifica
le classi della serata o il formato della pianta.

## Consegna

Ramo `astra/031-casa`.

Solo allestimento in memoria nella prova locale. Il 024 della prima serata di `main` resta distinto e dipende dall’integrazione delle PR precedenti.

Confronto con `-Verifica -ControllaCasa` e la variante `-CasaPrima` nelle due
rese. Le stesse quindici viste prima e dopo, poi quattro del cinema, danno
68 foto a 1920 × 1080. Durante la prima acquisizione il controllo Nanite ha
rilevato 45 modelli pronti su 48. Rigenerati solo proiettore, rullo e poltrona
sotto blocco LFS, ora 48 su 48. I blocchi sono stati rilasciati.

- Le targhe numerate rispettano porte e vetrate. La lampada esterna del primo
  studio segue la voce sintetica. La reception, le due isole del ristoro e i
  sette studi riprendono le finiture del 014 con tappeti, tessuti, legni e
  luci diversi. Le postazioni aggiuntive, le piante fuori dal gruppo del 014,
  il distributore e il proiettore sono scenografici.
- La demo usa le stanze esistenti. Solo in memoria, il pavimento della cabina
  lascia posto alla scala con venti alzate da 18 cm. Platea da otto posti,
  schermo 16:9 largo 432 cm. L'attore con tag `VoxCinemaSchermo` fornisce il
  riferimento del 021. Il telo mostra il porto. Rete, proiezione sincronizzata,
  nuovi volumi vocali e porte del piano inferiore restano fuori da questa prova.
- La capsula del giocatore supera gli undici varchi in entrambi i profili. Dal
  pianerottolo, il controllo usa il tasto W, scende, entra in platea e torna
  in cabina. Nei giri completi della Stanza 1 superati i controlli in entrambe
  le rese, con 53 foto ciascuna e 19 oggetti mobili. Per il confronto visivo
  dei dettagli usare le gallerie locali in `Saved/Foto`.

### Tempi in gioco

i5-14400F, RX 9060 XT, 16 GB di RAM. Mediana / p95 in millisecondi, 180
fotogrammi reali a 1920 × 1080 per posizione prima di scrivere il PNG. Resa
alta con Lumen e Nanite, leggera con risoluzione interna all'80%. I tempi CPU
e GPU si sovrappongono. Il carico degli altri programmi può variare.

La Stanza 1 usa la vista 6 senza limite di fotogrammi (`-SoloMicrofono`) nei
due compiti. Le altre viste usano il limite di 60 fps della demo. Per queste
la colonna 030 indica il medesimo eseguibile avviato con `-CasaPrima`, senza gli
arredi del 031 né il piano inferiore. Il cinema non ha una vista precedente.

| Profilo | Vista | Compito | Gioco | Rendering | GPU | Intervallo |
|---|---|---|---:|---:|---:|---:|
| Alto | Cinema | 031 | 1,69 / 1,93 | 7,11 / 8,76 | 12,00 / 12,26 | 16,67 / 16,68 |
| Alto | Corridoio | 030 | 1,94 / 2,51 | 6,87 / 8,45 | 12,79 / 12,96 | 16,67 / 16,68 |
| Alto | Corridoio | 031 | 1,61 / 1,95 | 6,62 / 8,27 | 13,04 / 13,26 | 16,67 / 16,68 |
| Alto | Foyer | 030 | 1,84 / 2,43 | 5,95 / 7,92 | 10,37 / 10,76 | 16,67 / 16,68 |
| Alto | Foyer | 031 | 1,77 / 2,28 | 6,21 / 7,81 | 11,70 / 11,93 | 16,67 / 16,68 |
| Alto | Ristoro | 030 | 1,75 / 2,14 | 5,77 / 6,85 | 9,66 / 9,86 | 16,67 / 16,68 |
| Alto | Ristoro | 031 | 1,57 / 2,13 | 5,39 / 6,92 | 10,78 / 11,13 | 16,67 / 16,68 |
| Alto | Stanza 1 | 030 | 1,96 / 2,41 | 16,99 / 18,47 | 15,61 / 16,01 | 16,99 / 18,49 |
| Alto | Stanza 1 | 031 | 2,03 / 2,42 | 16,87 / 18,05 | 15,63 / 15,77 | 16,89 / 18,04 |
| Alto | Stanza 2 | 030 | 1,77 / 2,28 | 6,26 / 7,91 | 10,43 / 10,63 | 16,67 / 16,69 |
| Alto | Stanza 2 | 031 | 1,76 / 2,19 | 6,74 / 8,39 | 11,63 / 11,84 | 16,67 / 16,68 |
| Leggero | Cinema | 031 | 1,75 / 2,03 | 4,54 / 5,48 | 5,81 / 6,81 | 16,67 / 16,69 |
| Leggero | Corridoio | 030 | 1,68 / 1,91 | 4,06 / 5,20 | 9,46 / 9,76 | 16,67 / 16,68 |
| Leggero | Corridoio | 031 | 1,79 / 2,09 | 4,81 / 5,71 | 13,03 / 13,26 | 16,67 / 16,68 |
| Leggero | Foyer | 030 | 1,64 / 1,90 | 2,92 / 3,77 | 5,79 / 5,92 | 16,67 / 16,68 |
| Leggero | Foyer | 031 | 1,90 / 2,30 | 3,58 / 4,62 | 7,90 / 9,00 | 16,67 / 16,69 |
| Leggero | Ristoro | 030 | 1,68 / 2,05 | 2,57 / 3,93 | 5,97 / 6,09 | 16,67 / 16,68 |
| Leggero | Ristoro | 031 | 1,73 / 2,55 | 3,06 / 3,84 | 6,99 / 8,53 | 16,67 / 16,68 |
| Leggero | Stanza 1 | 030 | 1,84 / 2,35 | 10,02 / 10,94 | 8,95 / 9,14 | 10,03 / 10,95 |
| Leggero | Stanza 1 | 031 | 1,83 / 2,24 | 11,01 / 11,72 | 9,71 / 9,96 | 11,01 / 11,76 |
| Leggero | Stanza 2 | 030 | 1,71 / 2,47 | 3,12 / 4,94 | 7,21 / 7,84 | 16,67 / 16,68 |
| Leggero | Stanza 2 | 031 | 1,84 / 2,19 | 3,93 / 4,73 | 6,46 / 8,25 | 16,67 / 16,68 |

La luce di servizio delle stanze sfuma con la distanza. Nella prova leggera
con gli arredi, portare il limite da 17,40 a 10,44 m ha ridotto la mediana
GPU da 14,27 a 13,03 ms nel corridoio e da 10,74 a 9,71 ms alla vista 6.
Il corridoio resta il punto più costoso fra le viste leggere. La variante di
confronto senza arredi precede questo aggiustamento e non imposta distanze
massime sulle luci. Nella Stanza 1 in alto l'intervallo mediano supera di
0,22 ms il tempo per 60 fps. Il risultato non garantisce 60 fps costanti.

Build Development di editor e gioco riuscite. Superati 27 test VoxShow e 64 controlli
della pianta. Restano le 14 righe «Condition failed» all'avvio dei test, già note nel 014.
