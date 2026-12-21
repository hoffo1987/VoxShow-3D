# Numeri delle sale prove

## Intenzione

Dalla posizione del microfono si deve riconoscere la sala senza avvicinarsi alla parete. Due grandi cifre avorio, una riga di capitali più distanziate, una lama di luce. Le parti metalliche riprendono l’ottone della porta, il fondo in feltro mantiene il petrolio originale dello studio. La vena del noce segue il lato lungo di ciascuno dei quattro pezzi. Il numero deve restare leggibile anche sulla parete sabbia o prugna.

## Riferimenti osservati

- Nella tavola fotografica di [artless, pagina 56](https://artless.co.jp/PDF-Portfolio2018.pdf#page=56), la targa 329 accosta cornice in legno scuro, luce calda e numero ben separato. Dalla [segnaletica Dacryl, pagina 6](https://dacryl.com/wp-content/uploads/2021/07/Signage.pdf#page=6) viene l’idea di tenere separati tratto luminoso e numeri bianchi. Per le proporzioni ho confrontato la [foto di dettaglio della targa 950 di Identity Group](https://gsi-graphics.weebly.com/uploads/1/9/2/8/19282953/radisson_brochure.pdf#page=1).
- Il [catalogo tecnico di Gemini](https://geminimade.com/wp-content/uploads/Fabricated-Lit-Unlit-Specifier-Guide.pdf#page=6) e la [sezione dei caratteri retroilluminati](https://hub.geminimade.com/knowledge/fabricated-metal-halo-lit-product-specifications) distinguono fronte, costa metallica, diffusore e prigionieri. Ho ridotto la distanza dal fondo per stare nell’ingombro della stanza. Il diffusore proietta un contorno sottile sul feltro.
- Il [feltro di lana FilzFelt da 3 mm](https://www.filzfelt.com/shop/product/3mm-wool-design-felt) guida la distribuzione irregolare delle fibre. Il campione creato per il modello misura 25,6 cm con 379 000 filamenti simulati su tre mappe da 2048 × 2048. Il supporto scuro prosegue dietro il rivestimento.
- La [barra MICRO ALU di KLUŚ](https://www.klusdesign.com/blog/the-universal-micro-led-lighting-extrusion/) mostra il rapporto fra estruso, diffusore e terminali. Qui i terminali sono in ottone con vite d’acciaio. La [coppia di profili Hangman Z-Hanger](https://www.hangmanproducts.com/shop/p/z-hanger-mirror-and-picture-hangers) ha guidato la sospensione posteriore a incastro.

I profili delle lettere e delle cifre sono disegnati nel generatore. Le fotografie servono da riferimento, tutte le superfici derivano da mappe procedurali.

## Ingombro e lettura

Le coordinate sono quelle di `FVoxDemoRoom::BuildStudio`, in centimetri. In Blender si inverte Y. Il piano della parete è a X −438 e il centro è a Y 0, Z 166. L’origine dell’FBX è il punto di contatto con la parete all’altezza del centro. Il fronte guarda +X, l’asse orizzontale delle lettere va verso +Y in Blender.

| Parte | Vincolo e soluzione |
|---|---|
| Cornice | 112 × 150 cm, da Z 91 a 241. Spessore massimo dalla parete 9,152 cm. Quattro profili a 45° con filetto, gola, piastre di fissaggio e viti a taglio. |
| Fondo | Sede da 102 × 140 cm. Il feltro si arresta prima della gola interna, lasciando spazio alla guarnizione e al bordo in ottone. Il piano a vista è a X −430. |
| Numeri | Centro a Z 172, faccia a X −428,989. L’altezza visibile è 57 cm per un corpo nominale da 69. Il fronte più largo, 04, occupa 76,372 cm sugli 89 disponibili. Occhi chiusi su 0, 4, 6 e 8, compensazione ottica per 01. |
| Scritta | «SALA PROVE» a Z 134. Le maiuscole, alte circa 7,3 cm su un corpo nominale da 9,5, restano negli 85 cm disponibili senza toccare il numero. |
| Barra | Diffusore da 76 × 0,9 cm a Z 119. La cornice ha anche una piccola luce sotto la traversa alta. |
| Retro | Piastre e supporti elastici appoggiati alla parete, sospensione a incastro, coperchio di servizio, pressacavi, clip e conduttori. |

## Criteri di qualità

A distanza leggere prima il numero, poi le due parole. A tre quarti distinguere la faccia satinata dalla costa metallica e il filetto dalla vena del noce. In macro controllare le scanalature delle viti, gli occhi delle lettere, la trama del feltro e i bordi del diffusore. Sul retro verificare che cavi e piastre restino fra telaio e muro. La tavola delle otto sale usa otto istanze della stessa cornice e una coppia di cifre diversa per ciascuna.

## Collegamento alla stanza

Il corpo è unico e include la scritta. Alla posa selezionare un solo figlio `SM_NumeroStudioNN`, con NN ottenuto da `Index + 1` come in `BuildStudio`. Corpo e coppia di cifre hanno la stessa origine e gli stessi assi. Il parametro `Glow` di `MI_LuceNicchia` interviene sulle parti opaline, lasciando ferme le facce avorio.

La proprietà `Luce` della radice in Blender riprende i tre colori di `FVoxDemoRoom::SetLighting`. Preservare questa funzione alla posa. Applicare alle due mesh la stessa istanza dinamica dello slot `MI_LuceNicchia` e assegnare al suo `Tint` lo stesso valore lineare di `LedColors[Preset]` già inviato ad `Accent`. Ogni sala deve conservare il proprio colore.

Alla futura integrazione sostituire i tre blocchi e le due etichette della nicchia. Conservare la luce di riempimento dello studio. Nelle sale da 05 a 08 la scritta deve continuare a guardare +X. Con `Set.Prop` passare 180° in queste quattro sale e 0° nelle altre, così `Facing` restituisce sempre zero. Il corpo prevede un solo UCX e le cifre restano decorative. La consegna Blender lascia invariati i binari e il codice della stanza.

[Consegna e riproduzione](../../compiti/071-nicchia-studio.md)
