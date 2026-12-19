# 085 · Salotto del foyer, tre posti

**Inventario numerato e totali prima della costruzione. Una voce per sessione, fotografie e brief prima di modellare, Blender sempre tramite MCP e qualità da primo piano per ogni parte. Unreal e partita soltanto alla fine del foyer su richiesta esplicita, anche dopo l’integrazione.**

## Concept e vincoli prima della costruzione

[Voce 03](inventario-ingresso.md). Una piccola platea nell’attesa del turno di doppiaggio. Restano i tre posti separati in velluto ruggine, il dorso a coste con bottoni, i due guanciali petrolio ricamati, i sei piedi con puntale e la piega continua del noce. I ventagli riprendono il sole sul lago, i fili miele e gli anelli d’ottone legano il mobile al banco. Sul retro, la cadenza dei listelli deve seguire le tre sedute. Sotto, lasciare leggibili i supporti, le traverse e il fondo.

[VoxFoyer.cpp](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L151) colloca il mobile statico a (−677, −265, 0) cm senza rotazione, con il fronte verso −Y in Blender. Ingombro di riferimento circa 223 × 78 cm, sommità circa 87 cm, piano delle sedute a 43 cm. Conservare il perno a pavimento, i quattro convessi, gli slot e le funzioni. Tavolo a (+35, −94, 0) cm nel riferimento del divano, rotazione locale +12°. Verificare anche la fascia a parete, il battiscopa e il quadro soprastante.

## Fotografie viste nel browser integrato

| Fonte | Osservazione e scelta |
|---|---|
| [Glostrup, insieme](https://a.1stdibscdn.com/60s-70s-teak-sofa-couch-3-seater-svend-aage-eriksen-for-glostrup-danish-design-for-sale/f_66302/f_291084821655216211988/f_29108482_1655216212375_bg_processed.jpg) | Si leggono tre campi pieni sul vuoto sotto il traverso. L’imbottitura della seduta si schiaccia verso il telaio e si arrotonda sul davanti. |
| [Relics of Retro, fianco](https://relicsofretro.co.uk/cdn/shop/files/A1A025FD-9782-4D5C-BAB6-82E1BE76A7E2.jpg?v=1737540627&width=1224) | La sezione del legno si addolcisce alla curva. La seduta e il dorso inclinato si incontrano con una piega, resta un vuoto sotto il braccio. |
| [Selig, retro](https://a.1stdibscdn.com/kofod-larsen-for-selig-mid-century-danish-walnut-sofa-for-sale-picture-4/f_54082/f_453851221749482870838/Kofod_Larsen_for_Selig_Mid_Century_Danish_Walnut_Sofa_5_master.jpg) e [Ohlsson, attacchi](https://a.1stdibscdn.com/midcentury-walnut-sofa-by-folke-ohlsson-for-sale-picture-9/f_16382/1554212498418/fo_walnut_sofa9_master.jpg) | Listelli inclinati incastrati in due correnti, venatura continua, orlo di stoffa visibile sopra la traversa. |
| [Macro della piega](https://furniture123.co.uk/Images/780573511SOF090_4_Supersize.jpg?v=2) e [velluto in luce radente](https://i.etsystatic.com/9554443/r/il/08fcc4/1926784493/il_1588xN.1926784493_83ae.jpg) | Distinguere il pelo della stoffa, il cambio di luce nella conca e le grinze irregolari che partono dal bottone. |
| [Cohen, profili](https://furniture123.co.uk/Images/CHN001_6_Supersize.jpg?v=63) | Una coppia di cordoni corre lungo i lati della seduta e si chiude sugli angoli. Mantenere il punto più piccolo del cordone. |
| [Guanciale a ventagli](https://i.etsystatic.com/8459955/r/il/a82bee/5235645103/il_600x600.5235645103_p1k3.jpg) e [particolare](https://i.etsystatic.com/8459955/r/il/c53065/4282815441/il_fullxfull.4282815441_46wc.jpg) | Fili chiari a raggiera sul fondo scuro, triangoli fra gli archi. Sviluppare un disegno originale di sole e onde che si pieghi con il tessuto. |
| [Piede con puntale](https://www.myknobs.com/images/product/main/xxl/dd-01240009wlsb6.webp) e [attacco superiore](https://i.ebayimg.com/images/g/GMwAAOSwsyNkHfQm/s-l1600.jpg) | Il cono di legno si restringe fino alla ghiera a filo. Svasare i piedi, far lavorare la piastra superiore e tenere il taglio inferiore parallelo a terra. |

## Criteri di riuscita

- Conta dei sei appoggi a pavimento, loro complanarità, margini delle piastre e dei fissaggi su tutta la superficie. Sella di ciascun bracciolo contenuta nel noce. Nessuna estremità della modanatura o testa di vite sospesa.
- Controllare i giunti fra i posti, i due appoggi di ogni guanciale, il sostegno di tutti i dorsi, il passaggio dei cordoncini, dei punti e del ricamo. Niente inserti che spuntino dal lato opposto. Verificare tutti i pezzi analoghi dopo ogni correzione.
- Confrontare con le fotografie in Cycles da davanti, di lato, da dietro, dal basso e in macro. Rileggere l’FBX, ripetere i controlli geometrici, misurare la distanza dal tavolo e confrontare i quattro convessi con il sorgente.


## Costruzione e riscontro

Tre posti in velluto ruggine, bordi a doppio cordone e 564 punti a vista sulle sedute.
Le dodici tirature del dorso hanno bottoni rivestiti e filo incrociato. I due guanciali
hanno posa e pieghe differenti, 195 punti lungo i bordi e 120 tratti di ricamo. Sul retro
quindici listelli, quattro montanti e due correnti. Sotto il telaio, tre fondi tessili,
due traverse, targhetta e sei piedi con piastra a quattro viti, bussola, puntale e feltro.

Il paragone con il retro Selig ha guidato la sagoma dei correnti. Ho ridotto il raccordo
alla loro estremità per lasciare una faccia piana sufficiente a tutti i montanti.
Nelle macro ho seguito il verso della venatura sulla piega del braccio e verificato il
cambio di luce fra i canali del velluto. Ho rifatto la chiusura del colmo e del fondo
di tutti e tre i dorsi, poi ripetuto il controllo delle facce ripiegate su ogni isola.

| Verifica | Sorgente e ritorno FBX |
|---|---|
| Ingombro | 222,80 × 74,92 × 87,32 cm. Perno a terra e quattro convessi. Scarto massimo sui vertici esportati 0 mm. |
| Geometria | 271.340 triangoli, sette slot e una mappa UV. Tutti i 1.090 volumi sono collegati. Nessun bordo aperto, triangolo degenere, volume invertito o ripiegamento. |
| Appoggi | Sei feltrini, 240 vertici a quota zero. Piastre almeno 43,7 mm entro il bordo piano. La distanza dai piani è controllata lungo tutto il perimetro di appoggio. |
| Braccioli | Almeno 3,45 mm fra base e raccordo del telaio. Inserto superiore arretrato 8,3 mm per lato. Almeno 4,34 mm fra sedute e legno. Rosette e viti delle piastre entro la sede con almeno 0,90 mm di margine. |
| Guanciali | Entrambi toccano seduta e schienale. Compressione intenzionale della stoffa di circa 0,72 mm in basso e 1,6 mm dietro. |
| Parete | Oltre 7,5 cm verso il muro, 7,8 cm al battiscopa, 38,67 cm sotto la cornice del trittico. |

## Riproduzione

Usare Blender tramite MCP in modalità oggetto. Con `runpy.run_path` caricare
[il set](../../Modelli/salotto_blender.py) e [i controlli](../../Modelli/controllo_salotto.py).
Il primo espone `build()`, che restituisce il nome della nuova scena. Passare quel nome
a `verify(nome)` nel secondo per i controlli, l’FBX e la lettura di ritorno.
Il set espone `shoot(nome, [1], save=True)` per la foto intera e la copia autonoma.
Le camere 2–12 coprono retro, fianco, dettagli e fondo. Per la verifica visiva
dell’esportato chiamare `readback(nome, rapporto["scena"])`, poi `shoot` con il nuovo
nome e `prefix="fbx-"`. Conservare le scene esistenti.

In `Saved/085` si trovano `Salotto.blend`, `SM_Salotto.fbx`, rapporti e immagini.
Luci e finiture di studio restano in Blender. Il costo in gioco e la resa in Unreal
andranno verificati alla fine del foyer solo su richiesta esplicita.
