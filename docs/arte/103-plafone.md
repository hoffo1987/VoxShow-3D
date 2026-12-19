# 103 · La luce dei due imbocchi

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

[Inventario 21](inventario-ingresso.md) · [compito](../../compiti/103-plafone.md) · [montaggio](../../Source/VoxShow/Private/Character/VoxWings.cpp#L69) · [soffitto](../../Tools/genera_mappa.py#L448)

## Fotografie viste nel browser integrato

- [Hector Finch, CL33 con opale](https://www.hectorfinch.com/products/square-flush-mount-with-opal-glass-small). La piastra ha uno spessore leggibile contro il soffitto, un bordo ripiegato e piccoli fermi arretrati dagli angoli. Il piano luminoso è quasi uniforme. Riprendere il gradino di montaggio, le teste dei fissaggi e la sottile ombra di separazione.
- [Hector Finch, CL32 rigata](https://www.hectorfinch.com/products/square-flush-mount-with-ribbed-glass-small). La luce resta distinguibile in fasce sottili anche sulla parete verticale. Usare vere coste su tutte le lenti dei fianchi.
- [High Style Deco, quadrato in ottone e vetro](https://www.incollect.com/listings/furniture/lighting/mid-century-modernist-brass-frosted-glass-rod-square-flush-mount-658357), [dettaglio delle coste](https://cdn.incollect.com/sites/default/files/large/Mid-Century-Modernist-Brass-Frosted-Glass-Rod-Square-Flush-Mount-658357-3197810.jpg). Nelle macro 3197810 e 3197870 si distinguono i cambi di profondità nell’angolo, il vetro sfaccettato e i profili lucidi che si chiudono a squadro. Il piccolo fermo centrale dà una scala al campo diffuso. Tradurlo nella stella del foyer, con raggi corti e una doppia cornice.
- [Lighting Center, oblò ovale](https://www.lighting-center.co.uk/garden-wall-lights/94247-bulkhead-oval-brass-outdoor-porthole-wall-light-ribbed-glass.html), [macro](https://www.lighting-center.co.uk/413009-large_default/bulkhead-oval-brass-outdoor-porthole-wall-light-ribbed-glass.webp). Le estremità arrotondate delle nervature si fermano prima della ghiera. Il bordo di fusione ha un riflesso più sottile del dorso. Riprendere il bisello degli oblò e la battuta dei piccoli fermi.

## Concept e vincoli

Una sola plafoniera quadrata nelle due direzioni. Dal bivio si riconoscono i tre oblò su ciascun fianco. Sotto il vetro la stella a quattro punte riprende portale, nuvola e intarsio. I profili graduati in ottone satinato separano diffusore opalino e scocca brunita. Sul retro prevedere battute forate, passaggio di alimentazione e viti. Lasciare visibili il fondo dei tagli e le spalle fra coperchio e piastra.

- Mantenere 80 × 80 × 13 cm, origine al centro della faccia di montaggio, Z locale da −13 a 0 cm. Conservare i tre slot `MI_Metallo`, `MI_Ottone` e `MI_Opale`. Il gioco sostituisce l’opale con Milk. Il punto luce resta separato, 7 cm verso la galleria e 76 cm sotto il perno.
- Copia ristoro a (−120, −460, 320) cm dal setto, cinema a (−120, +460, 320). Stessa rotazione e scala, nessuna collisione. Nel riferimento Blender del seminato X 664 cm, Y +460 e −460. Controllare l’intradosso a 320 cm fra X 366 e 784 e Y ±640. Verificare anche la soglia dell’ala e l’inizio della volta.
- Per ogni copia misurare tutte le impronte sul cielo, i margini fino al cambio del soffitto e alla parete, le distanze da arredi e strutture. Nessuna parte sopra il piano o fuori dal profilo, nessuna interferenza. Verificare il contatto fra vetro, battute, viti, nervature e cornici e la continuità dei materiali nelle curve. Ripetere sulla mesh rientrata dall’FBX.
- Controllare in Cycles da sotto, sul fianco, dal lato del soffitto, dal centro del bivio e dai due imbocchi. Le nervature devono rimanere leggibili in luce radente e il disegno centrale deve essere riconoscibile dal passaggio. Conservare scene, appoggi dei modelli adiacenti e passaggi. La resa delle luci di gioco rimane da verificare su richiesta.

## Risultato in Blender e confronto con le foto

Vista dal basso, la stella resta leggibile sul campo opale quasi uniforme della CL33. Lungo i lati le coste della CL32 e dell’oblò ovale diventano 17 nervature modellate su ciascuna delle 12 lenti. Come nelle macro di High Style Deco, la luce scorre su più piani fra la cornice, il gradino del vetro e il filetto di ottone. Quattro ventagli di sette raggi e quattro ghiere zigrinate raccordano gli angoli. Sotto il cielo si vedono solo i profili, il vetro e il bordo del carter. Per leggere le battute ho portato due camere nello spazio fra piastra e soffitto.

Sul retro ci sono quattro battute d’ottone con due asole passanti ciascuna, una corona per il passaggio dell’alimentazione, 44 alette e le viti della piastra. Nella prima triangolazione ho rilevato otto triangoli di area nulla sulle asole. Ho inclinato i tagli in modo speculare e ricontrollato tutti e quattro i supporti. Ho anche uniformato il segno dello zero nelle UV per poter confrontare le coordinate dell’FBX con quelle della sorgente.

### Appoggi e sporgenze delle due copie

| Riscontro sulla mesh e sul rientro FBX | Ristoro | Cinema |
|---|---:|---:|
| Battute a soffitto, inclusa la corona | 5 | 5 |
| Vertici sulla faccia inferiore del soffitto | 496 | 496 |
| Superficie di contatto | 343,85 cm² | 343,85 cm² |
| Scarto misurato dalle due facce triangolari del cielo | 0 mm | 0 mm |
| Quota minima e massima da terra | 307–320 cm | 307–320 cm |
| Bordo verso il portale, fino alla fine del cielo | 258 cm | 258 cm |
| Bordo verso la galleria, fino al cambio del cielo | 80 cm | 80 cm |
| Distanza dalla parete esterna | 140 cm | 140 cm |
| Altre istanze del foyer confrontate | 22 | 22 |

Ognuna delle quattro battute appoggia su 71,48 cm², la corona su 57,93 cm². Nessun altro pezzo raggiunge o attraversa il soffitto. La separazione fra le due sagome è di 840 cm. Il primo raccordo della galleria inizia 80,035 cm oltre il bordo della plafoniera. Per entrambe le pose ho confrontato gli ingombri con 93 volumi di riferimento, incluso l’inizio della volta, e con le quinte suddivise per parte. Nella scena arredata ho usato le scatole di ingombro per escludere le coppie distanti e controllato le superfici triangolate delle quinte dove le scatole si sovrappongono. Nessuna interferenza. Per questa posa ho riportato il campione di soffitto alle dimensioni di mappa, da X 366 a 784 e da Z 320 a 330 cm, in una copia separata.

Su entrambi i lati ho misurato separatamente i 579 pezzi che devono rimanere distanti dal soffitto. Il più vicino è l’anello interno del passacavo a 1,90 mm. Rimangono almeno 2,35 mm sopra le alette e 2,73 mm sopra le viti posteriori. Il rapporto locale `Saved/103/distacchi.json` conferma anche la coincidenza degli 82 648 vertici dopo aver compensato la traslazione di 920 cm fra i due centri.

Le ghiere dei dodici oblò rimangono 1,80 mm dentro l’ingombro esterno. Le 204 coste sono arretrate di 1,46 mm rispetto alle ghiere e appoggiano sul tratto piano della lente con almeno 2,09 mm di margine. Ho controllato tutte le 24 rondelle. Anche la più vicina all’angolo precede l’inizio della curva di 0,926 mm.

Nelle due riprese all’altezza degli appoggi ho visto uno stacco della satinatura nel passaggio da un fianco all’altro. Ho svolto i quattro perimetri e le otto asole in dodici fasce continue, tenendo il taglio dalla parte centrale della piastra. Su tutti i 1 472 vertici laterali del gruppo, la sorgente e il rientro coincidono. Solo i quattro vertici di chiusura di ogni fascia hanno due coordinate laterali. Il confronto con la prima versione conferma che la correzione interessa soltanto le UV delle battute. Ho rifatto le immagini del dorso, dell’asola, delle alette e dei due appoggi. Riscontri in `satinatura.json`.

Ho verificato anche le due guide del pavimento. Le scatole d’ingombro lasciano 306,82 cm fra il colmo dell’ottone a terra e la punta della stella. Nel tratto vicino alla verticale della stella i triangoli più bassi sono separati dalle guide di almeno 20,66 cm in pianta, quindi sotto la stella si conservano i 307 cm dal piano di calpestio. Misure in `pavimento.json`.

### Esportazione e riproduzione

- [Costruzione](../../Modelli/Ingresso/SM_Plafone.py) e [controlli](../../Modelli/Ingresso/controllo_plafone.py). Un solo FBX da 82 648 vertici e 163 132 triangoli, con tre materiali. Tutti i 584 volumi chiusi sono collegati. Verificati 583 contatti senza parti isolate, incastri, facce degeneri o sporgenze. Scarto misurato di 0 mm fra i vertici e corrispondenza delle 130 194 combinazioni di vertice, materiale e UV. Le impronte e i due rapporti di posa coincidono.
- [Studio Cycles](../../Modelli/Ingresso/plafone_blender.py). Nella sessione Blender MCP in modalità oggetto, con le scene delle quinte di `Saved/100/set.json`, le parti in `Saved/100/parti.json` e la sala arredata di `Saved/102/onda.json`, eseguire `run(range(1,15))`. In `Saved/103/`, `Plafone.blend` contiene la sorgente e il rientro di `SM_Plafone.fbx`. Le immagini 01–14 sono del rientro. I riscontri sono in `esportazione.json`, `sorgente.json`, `ritorno.json` e nei relativi file con suffissi `-impronte` e `-pose`.
- [Posa finale](../../Modelli/Ingresso/plafoni_bivio.py). Con le scene precedenti e quelle della plafoniera aperte, eseguire `run(range(15,25))` in Blender MCP. `Foyer.blend` conserva la scena delle 23 istanze e `bivio.json` i due confronti per ciascuna copia. Le immagini 15–24 mostrano il montaggio. Nelle viste 23 e 24 si vede il fianco della battuta fra la piastra e il soffitto. Le finiture e le luci di ispezione sono dello studio Cycles. L’illuminazione in Unreal e in partita resta da valutare solo su richiesta esplicita.
