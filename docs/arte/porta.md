# Porta dello studio

## L’idea

Una porta da studio di doppiaggio deve leggersi prima nella luce del corridoio e poi a un palmo dalla maniglia.
Da lontano il punto di orientamento è la targa laterale. Il battente le lascia la precedenza con una superficie
ampia in rovere e un solo medaglione in noce. Una doppia cornice scura riduce otticamente la larghezza dell’anta.
Nella fuga corre l’ottone della ferramenta. Sulla faccia interna il campo in rovere prosegue senza medaglione.

Al passaggio ravvicinato si distinguono i quattro tranciati accoppiati a libro, le piccole differenze fra fogli,
il tratto in V sui bordi, le cinque nocche di ogni cerniera e la bussola della maniglia. La mano segue una presa
sagomata in noce con pancia ovale e coda che curva verso la porta. Sul terminale torna in miniatura il motivo a tre
barre. L’onda da nove elementi scende da 22,5 a 18,5 cm dal suolo. Nella cabina del proiettore il battipiede
aggiuntivo copre così per intero il motivo e nelle sale di doppiaggio rimangono visibili tutte le barre.

## Riferimenti fotografici e costruttivi

- [Acoustical Surfaces, Studio 3D, foto di posa su Archello](https://archello.com/product/studio-3d-soundproof-interior-doors).
  Nella vista in apertura il bordo chiaro stacca dal quadro scuro dei pannelli acustici. Qui si conserva
  l’anta cieca del progetto. Le quote provengono dalla pianta, il vetro è nel vano accanto.
- [Jeld-Wen, Eiche Classic](https://www.deinetuer.de/schallschutztuer-eiche-classic-echtholzfurniert-jeld-wen.html)
  e [Overly, Wood Acoustical Doors](https://door.overly.com/product-types/acoustical/wood).
  Dalla prima immagine il verso del tranciato di rovere e il contrasto fra maniglia e legno. Dalle soluzioni
  in legno per sale isolate la continuità del perimetro e l’integrazione fra pannello e ferramenta.
- [Olivari, Chelsea, fotografia del Salone del Mobile](https://www.salonemilano.it/en/prodotti/olivari-b/chelsea)
  e [scheda M232B](https://www.olivari.it/wp-content/uploads/2023/05/chelsea_legno.pdf).
  Presa sagomata in noce, rosetta in metallo, attacco e rapporto fra legno e ottone satinato. Il disegno di
  VoxShow conserva la placca lunga verso il corridoio e quella corta verso la sala.
- [Simonswerk P1560, foto e disegno della cerniera](https://selector.uk.simonswerk.com/download/file?locale=en-UK&product=brass-hinge-ref-p1560&type=datasheet).
  Dalla tavola frontale il barilotto da 11 mm, l’altezza di circa 100 mm, le teste a bottone e le quattro sedi
  svasate per ala. Larghezza delle ali e tipo di impronta sono adattati allo spessore dell’anta.
- [Lorient LAS7005 si](https://www.lorientuk.com/products/las7005-si) e
  [Planet FT, dettaglio della posa](https://products.planet.ag/en/produktkatalog/planet-t611076-p371606-planet-ft).
  Il primo riferimento guida il coprifilo della battuta. Il secondo ispira l’incasso del profilo inferiore e
  il labbro a scomparsa. Nel modello il labbro resta ritratto. Il disegno non attribuisce al gioco prestazioni
  acustiche certificate.

Le mappe sono procedurali. Fotografie, loghi e trame dei produttori restano fuori dai file.

## Regole di montaggio

| Parte | Quote e vincoli |
|---|---|
| Telaio | Vano 110 × 220 cm, muro da 20 cm, origine al centro della soglia. Tre collisioni semplici, nessuna traversa a terra. |
| Anta | Corpo da 106 × 219 × 4 cm, bordo basso a 5 mm. Una sola collisione sul corpo. Ferramenta e bordature restano fuori dal volume semplice. |
| Cardine | Visto dal corridoio a sinistra. Origine del battente in Blender a (−53, 2, 0) cm rispetto al telaio. Rotazione da 0 a +90° su Z verso la sala, equivalente ai −90° di `AVoxDoor`. |
| Cerniere | Assi a 26,4, 114,4 e 193,6 cm dal suolo. Perno e tre nocche fisse col telaio, due nocche mobili con l’anta. |
| Serratura | Asse della leva a 103,5 cm, 8,5 cm dalla costa libera. Cilindro esterno a 96,28 cm, nottolino interno a 97,68 cm. Scrocco e catenaccio rientrati. |
| Materiali | Si conservano `MI_Legno`, `MI_Metallo`, `MI_Ottone`, `MI_Noce` e `MI_Tela` sui corpi di provenienza. Nuove serie `RoverePorta` e `OttonePorta`, insieme a `Officina` e `NoceLeggio`. |
| Cabina del proiettore | Restano libere le zone di posa di `SM_FoderaCabina`. Il gioco conserva la sostituzione di legno e metallo sui bordi e sulle piastre. |

La targa fisica e la spia sono nella parete dell’ala. Numero e scritta «STUDIO» dipendono da
`VoxRoomDresser.cpp`, il nome sopra il vano dipende da `AVoxDoor` e `VoxDubbing.cpp`.
Nel set fotografico si usa la parete del primo studio da `Modelli/Ali/pareti_ali.py`, con numero 01 e nessun
occupante. Pavimento, giunto a filo, fondale a doghe e rivestimento interno sono parti del set. Restano separati
da entrambi gli FBX.

## Criteri di consegna

1. Il tranciato cambia agli accostamenti senza una ripetizione periodica lungo la porta. Le cornici incontrano
   gli angoli a 45°. Il noce della maniglia porta la fibra lungo l’impugnatura.
2. Nella vista dalla sala si riconoscono le tre cerniere e il nottolino. Sul taglio dell’anta si vedono la
   mortasa e la vite del cilindro. Le due aperture della piastra di incontro hanno pareti e fondo.
3. Il telaio resta fermo. Il battente aperto libera la soglia e il vano non contiene geometrie di segnaletica
   solidali alla maniglia. Le collisioni conservano 3,5 mm di gioco laterale a riposo e 2 mm in alto.
4. Si rileggono gli FBX e si controllano la scena con le mappe incorporate e la galleria Cycles. I controlli
   qui descritti si svolgono in Blender. Per comandi e nomi dei file si veda il [compito 067](../../compiti/067-porta.md).
