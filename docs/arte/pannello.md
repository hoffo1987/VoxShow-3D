# Vox Acustica · Pannello a canali

## Disegno per la regia

Il primo segno leggibile dal leggio è l'onda che sale da sinistra a destra, disegnata dalle sei doghe.
Tra i due gruppi di noce restano sei canali di stoffa color petrolio. La luce sotto la traversa prende
la sommità delle coste e lascia in ombra le cuciture. Avvicinandosi devono distinguersi la trama curva
della tela, la testa delle viti e il sottile giunto scuro sotto ogni doga.

La parete ha già il proprio disegno. Restano il passo di 47,4 mm tra le coste, il passo di 38,6 mm fra le doghe,
lo sfalsamento delle doghe e la posizione delle due travette orizzontali. La carpenteria, gli interni,
l'intarsio nella traversa e le etichette sono disegni originali per VoxShow.

## Riferimenti fotografici e costruttivi

| Riferimento | Criterio ricavato per il pannello |
|---|---|
| [Fonolab Fonoforma, dettagli Spago e Rigatone](https://atlanticomilano.it/products/pannelli-acustici-tessuto-fonoforma-fonolab-milano) | Leggere le coste anche in luce radente. Sul modello Vox le gole sono cucite e il rilievo si riduce localmente sotto ogni fermatura |
| [Camira Cara](https://www.camirafabrics.com/en-uk/contract/fabrics/cara) e [campioni di tessuto acustico](https://content.camirafabrics.com/media/czxnjmlt/acoustic-brochure-uk.pdf#page=5) | Differenza tra filo, ordito e pelo superficiale. La tinta di regia resta continua anche sui due fianchi delle coste |
| [WoodUpp Akupanel in noce](https://woodupp.com/products/akupanel-acoustic-panel-natural-wood-walnut-black-felt-240-x-60-cm) e [sezione del pannello](https://woodupp.com/wp-content/uploads/2025/01/Akupanel-Datasheet.pdf#page=3) | Contrasto tra legno e feltro scuro. La doga reale da 27 mm guida le tre larghezze Vox di 23,28, 27,76 e 30,84 mm |
| [Primacoustic Broadway](https://www.primacoustic.com/product/broadway-wall-panels/) e [guida AlphaSorb sugli agganci a Z](https://mage.acousticalsolutions.com/media/productattach/a/s/as-alphasorb-fabric-wrapped-acoustic-panels-installation-guide.pdf#page=11) | Tessuto risvoltato sul bordo del materassino e coppie di profili posteriori sovrapposti, distanziati dalla parete |
| [KLUŚ KUBIK 45](https://www.klusdesign.com/blog/kubik-45-led-lighting-extrusion/) e [profilo 45-ALU](https://klusdesign.com/product/45-alu-extrusion-32) | Distinguere il profilo metallico, il nastro e lo schermo in opalina. Sul modello la luce esce da sotto la traversa e lascia leggibile un filo chiaro frontale |

Le sigle di serie e l'alimentazione riportate sulla piastra sono parte della scenografia. Le viste
descrivono il montaggio visivo del pannello, senza attribuirgli valori misurati di assorbimento
acustico o di illuminamento.

## Controllo delle finiture

**Fodera.** Il tessuto avvolge un materassino di fibra smussato. In sezione, il suo sviluppo segue
la lunghezza di ogni costa. Il campione di 24 cm conserva così la densità della trama nelle gole.
I punti longitudinali scompaiono nella piega. Alle due estremità del canale una travetta con quindici
passaggi obliqui trattiene la costa. Sui fianchi, il doppio bordo in tessuto più scuro lascia visibile
una fila di 144 punti ocra per lato. La linguetta è cucita sopra l'orlo a destra.

**Legno e minuteria.** Ogni doga poggia su una striscia di tessuto scuro e un risalto di metallo
arretrato. La vena corre lungo il listello e si dispone in orizzontale sulla traversa. Le estremità
sono arrotondate. Una rondella, una sede scura e due metà della testa di ottone delimitano il taglio
della vite. Per compensare l'allungamento in sala, le sezioni che devono apparire rotonde sono
precompresse lungo Z secondo il rapporto medio di 1,485. Lo scarto residuo nei due allestimenti
è circa il 3%.

**Luce e fissaggi.** La visiera lascia visibile il diffusore dal basso. Togliendo l'opalina si vedono
le piste laterali e i contatti del circuito da 42 sorgenti. Sul dorso ci sono il morsetto con il
cavetto di servizio, quattro coppie di profili a Z e quattro tamponi. Il riquadro di tela tesa,
la targhetta di serie e il cablaggio rimangono arretrati rispetto ai tamponi.

## Istanze della sala

Il [montaggio della regia](../../Source/VoxShow/Private/Character/VoxDemoRoom.cpp) usa sette
istanze per studio. La larghezza è sempre 60 cm e l'asse di posa dista 66 cm da quello adiacente.
Le coordinate della tabella sono locali alla stanza, prima di eventuali simmetrie.

| Parete | X dei centri in cm | Y in cm | Base e sommità in cm | Rotazione | Scala Z |
|---|---|---|---|---|---|
| Telo | −209, −143, 143, 209 | −504 | 114–258 | 0° | 1,44 |
| Lato opposto alla finestra | −144, −210, −276 | 373 | 97–250 | 180° | 1,53 |

La radice Blender `SM_Pannello` è in metri, con origine al centro inferiore e fronte verso −Y.
Nella scena di lavoro è a scala unitaria. I render della stanza usano i rapporti della tabella.
I materiali in Blender riprendono le due tinte previste per `MI_Parete`, più chiare sul lato del telo,
e la finitura di `MI_Legno`, noce oliato con venatura sfalsata fra i moduli. La stanza imposta
ancora `MI_LED` e `MI_Ottone`. La presentazione Blender usa una luce d'area radente per
evidenziare i canali. Il codice della sala rimane invariato.

[Consegna e verifiche del 063](../../compiti/063-pannello.md).
