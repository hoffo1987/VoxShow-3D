# Faro della regia · Vox F 61

## Intenzione

Alzando gli occhi dal leggio si vedono una forcella sottile, il cilindro inclinato e due cerchi neri
contro il disco caldo. Questo disegno deve restare leggibile anche nei cinque fari in fila. Il colore del
corpo richiama lo smalto verde petrolio degli apparecchi di regia. I profili di ottone si limitano alle
battute, ai giunti e al bordo dell'ottica. Da vicino si deve poter seguire il montaggio dalla presa
alla vite che trattiene la schermatura.

## Riferimenti reali

| Riferimento | Cosa osservare | Scelta per Vox |
|---|---|---|
| [ERCO Optec](https://www.erco.com/it/prodotti/ambienti-interni/faretti-per-binari-elettrificati/optec-125/) | Fotografie del corpo orientabile, della presa al soffitto e della ghiera di regolazione | Testa di circa 13 cm di diametro, snodo verticale sotto il binario e ghiera larga con un indice davanti |
| [ARRI 150 W con bandiere](https://www.rule.com/product/arri-150w-light-with-barndoors/) e [seconda vista del proiettore](https://shashinki.com/shop/arri-150-watt-tungsten-fresnel-light-120vac-p-32406.html) | Forcella che scavalca la cassa, perni sui fianchi, alluminio a nervature e lente di Fresnel | Staffa piegata, sei alette, lente gradinata e campana riflettente. Il modello Vox adotta l'aspetto di un apparecchio LED compatto |
| [Nordic Aluminium GA69 con pressacavo](https://ledpro.no/wp-content/uploads/2025/11/GA69SET-3_ProductSheet_Ledpro.pdf#page=1) e [selettore di fase descritto da Spottune](https://support.spottune.com/en/articles/15942937-understanding-the-ga69-adapter-on-the-spottune-omni-track) | Attacco al binario, rotella per i tre circuiti, uscita protetta del cavo | Leva e rotella sui lati opposti del perno. Sulla scala Vox lo zero si aggiunge ai circuiti 1, 2 e 3 |
| [City Theatrical, Concentric Rings](https://www.citytheatrical.com/docs/default-source/accessory-spotlight/2025-02-accessories-spotlight---martin-mac-era-800-performance.pdf#page=2) | Lamelle concentriche di profondità ridotta collegate da sostegni radiali | Due anelli coassiali su tre staffe, con riscontri in ottone e labbro brunito |

La grafica Vox, la combinazione delle parti e le incisioni sono originali. I valori 18 W, 230 V,
50 Hz, IP20, 3000 K e 24° appartengono alla targhetta di questo apparecchio immaginario.
L'angolo di fascio indicato sulla targa è distinto dai 21° di inclinazione della testa.

## Criteri per le viste ravvicinate

- **Presa e raccordo.** La linguetta superiore entra di 5 mm nella barra. L'adattatore presenta una
  leva con quattro rilievi, l'indice sul circuito 1 e una ghiera graduata. Il cavo esce dalla coda
  della presa e rientra nel fondello della testa. I due pressacavi hanno dadi esagonali e manicotti
  in gomma a diametro decrescente. L'intreccio nero e rame segue la lunghezza dell'ansa.
- **Forcella e perni.** Il bordo d'ottone accompagna le due curve della staffa. Sui perni, la scala
  va da −90° a +90° con divisioni ogni 10°. L'indice punta a 21° e la chiave trova sede nell'incavo
  esagonale della vite. I pomelli hanno 24 risalti per lato.
- **Corpo e raffreddamento.** Le 16 costole arretrano sotto il fondello. La luce passa tra le sei
  alette e ne evidenzia il bordo tornito. Seguono le targhe curve, la ghiera con 48 rilievi e le
  tacche di riferimento. Le due targhe e il selettore condividono una tavola da 2048 × 1024 pixel.
- **Ottica.** A luce spenta si distinguono il centro convesso, i sette gradini della lente e i 36
  settori del riflettore. A luce accesa si devono leggere le lamelle più scure, le tre staffe e le
  sei teste a taglio sulla corona. Nel materiale `MI_Opale` della scena Blender il nodo
  `Accensione` vale 1 per la vista accesa e 0 per quella spenta.

## Inserimento nella sala

Il [montaggio della sala](../../Source/VoxShow/Private/Character/VoxDemoRoom.cpp) dispone cinque
fari per linea alle ascisse −371, −174, 13, 175 e 371 cm. I due binari misurano 834 × 5 × 5 cm,
con centri a Y −191 e 298, Z 314 cm. La prima fila ruota di 180°. L'origine di `SM_Faro` resta a
Z 312 cm sul centro superiore della presa. La testa ruota attorno a X a −15,19 cm dall'origine.
L'ingombro locale complessivo è 18,780 × 18,311 × 28,134 cm.

Il tratto di binario da 66 cm, con profilo aperto, isolatori e conduttori, serve solo alla scena
Blender. In sala sono già presenti le due barre. Il modello mantiene le assegnazioni di
`MI_Opale` per l'emissione calda e di `MI_Ottone` per le finiture. Il comando nella scena Blender
lascia invariata l'illuminazione della stanza.

## Consegna

La [scheda 061](../../compiti/061-faro.md) riporta i generatori, i conteggi e le verifiche.
Nella cartella locale `Saved/061`, `faro.blend` contiene le sette parti e `galleria.blend` raccoglie
le sedici viste Cycles. Il menu dell'editor immagini di Blender permette di passare da una vista
all'altra.
