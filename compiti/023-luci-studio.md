# 023 Luci della Stanza 1

Di: Astra · Stato: integrato in `main` · Tappa: M1

## Cosa

Conservare il tono serale e le tre atmosfere. Leggere il copione passando dalla regia alla postazione.
Rafforzare i contatti e smorzare i riflessi sulle superfici vicine.

## Criteri

- [x] Diffusori incassati e ombre di contatto sulle luci principali.
- [x] Lavanda, Laguna e Tramonto con tenda aperta e abbassata, nei due profili.
- [x] Confronto dalla regia e dal leggio, tempi a 1080p e prova della sala.

## Contratti usati

Stanza locale del 014 con postazione 018–022. Nessuna modifica alla mappa o alle altre partite.

## Domande

Nessuna.

## Consegna

### Integrazione con `main`

L'integrazione con la casa limita il raggio di ogni sorgente senza ombre negli
otto studi al muro laterale più vicino, usando i volumi di `AVoxRoom`. Il profilo
leggero riutilizza le sorgenti di riempimento esistenti con intensità diverse ed
elimina le due sorgenti supplementari della prova originale.

Come obiettivo di verifica su GPU di riferimento a 1080p e dettagli medi, la stanza
con la casa visibile ha a disposizione 12 ms di GPU al 95° percentile. Restano
4,67 ms su 16,67 ms per gli altri sette corpi, lo schermo in riproduzione e il margine
di variazione. Questo valore è un obiettivo tecnico da verificare sulla macchina
di riferimento. La prova locale usa la RX 9060 XT e le impostazioni della demo.
Il vecchio confronto sul tempo di gioco al 95° percentile non isolava il carico
degli altri processi e non permette di attribuire la differenza alle luci.

Il 16 dicembre ho ripetuto la misura sulla casa integrata con il 03 e gli arredi
del 031. Vista 6 al microfono, 1920 × 1080, RX 9060 XT. Ho usato
`Tools\demo.ps1 -Verifica -SoloMicrofono` e la variante `-Leggera`, 180 intervalli per profilo,
prima della scrittura dei fotogrammi. Mediana e 95° percentile in millisecondi.
Le colonne si sovrappongono nel tempo.

| Profilo | Gioco | Rendering | GPU | Intervallo |
|---|---:|---:|---:|---:|
| Alto, risoluzione interna 100% | 1,91 / 3,20 | 16,70 / 17,95 | 15,30 / 15,57 | 16,70 / 18,06 |
| Leggero, risoluzione interna 80% | 1,63 / 2,04 | 7,54 / 8,26 | 6,34 / 6,69 | 7,57 / 8,28 |

Il profilo alto supera i 16,67 ms al 95° percentile dell'intervallo fra fotogrammi.
Il leggero resta sotto il limite nella vista provata. Una sola postazione con voce
simulata lascia aperta la verifica di otto giocatori su GTX 1660.

### Prova sul ramo di sviluppo

Ramo `astra/023-luci-studio`.

Riprese dalla stessa posizione senza interfaccia, prima e dopo gli interventi. Due fotogrammi aggiuntivi misurano il cambio di esposizione appena entrati in regia e davanti al copione.

Le tre sorgenti principali producono ombre di contatto nel raggio di 3,8 cm.
Il nastro luminoso arretra dietro il bordo del canale. Il lato del microfono
riceve un riflesso freddo. Con Lumen cresce il contributo indiretto delle tre
sorgenti. Senza Lumen due sorgenti diffuse riprendono il colore del banco e
della parete. Resta indipendente la scelta della tinta di pareti e LED.

Su 20 foto per versione e profilo, 1920 × 1080, `-Verifica -ControllaLuci`.
Il confronto usa la mediana sui pixel di 0,2126 R + 0,7152 G + 0,0722 B dei PNG
a 8 bit. Misura il cambiamento visibile dopo un taglio di camera, compreso
il tempo di assestamento della luce indiretta. Non è una misura in lux.
Differenze assolute fra i fotogrammi 4 e 60 in Lavanda con tenda aperta.

| Vista | Alto prima | Alto dopo | Leggero prima | Leggero dopo |
|---|---:|---:|---:|---:|
| Regia | 17,49 | 3,00 | 17,87 | 2,84 |
| Copione | 17,88 | 3,21 | 21,63 | 3,34 |

Nei 18 scatti a camera ferma la regia risulta più scura e il copione resta
leggibile. Nel profilo leggero una prima regolazione ha portato i pixel
quasi neri (tutti i canali ≤ 5) fino al 12,14% in regia. Dopo la correzione
dal banco il massimo è 4,32% contro 9,91% nel 022. Nessuna vista ha
raggiunto lo 0,001% di pixel con tutti i canali ≥ 250.

Tempi reali senza limite di fotogrammi con `-Verifica -SoloMicrofono`.
i5-14400F, RX 9060 XT, RAM 16 GB, vista 6 a 1920 × 1080, risoluzione interna
100% e 80%. Mediana / p95 in ms di 180 campioni per esecuzione.

| Profilo e versione | Gioco | Rendering | GPU | Intervallo |
|---|---:|---:|---:|---:|
| Alto 022 | 2,08 / 2,68 | 16,90 / 18,90 | 15,40 / 16,22 | 16,90 / 19,01 |
| Alto 023 | 1,92 / 2,29 | 16,75 / 17,73 | 15,46 / 15,63 | 16,78 / 17,73 |
| Leggero 022 | 1,74 / 2,28 | 9,62 / 10,11 | 8,61 / 8,78 | 9,60 / 10,12 |
| Leggero 023 | 2,09 / 3,26 | 9,80 / 11,03 | 8,78 / 9,24 | 9,82 / 11,04 |

Una prima prova leggera del 022 è uscita prima di raccogliere i campioni,
durante il cammino automatico. La misura in tabella viene dal giro riuscito.
Aggiunti dati diagnostici al controllo del cammino e della tenda, senza
modificare il comando. Entrambi i giri completi producono 53 fotografie
e provano l'inversione della tenda dalla sala e il divieto dal corridoio.

Build Development di editor e gioco riuscite. Superati 27 test VoxShow e 64 controlli
della pianta. Restano le 14 righe «Condition failed» all'avvio dei test, già note nel 014.
