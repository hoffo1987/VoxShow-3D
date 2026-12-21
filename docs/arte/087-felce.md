# 087 · Felce a spada del foyer

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

## Concept e vincoli prima della costruzione

[Voce 05](inventario-ingresso.md). Dal divano la sagoma deve aprirsi come un ventaglio di fronde che curvano a quote diverse. Sul lato del portale lasciare una mezzaluna di vuoto. Nel cuore due pastorali, quello più alto ancora chiuso. I verdi vanno dall’oliva luminoso dei getti al verde intenso delle fronde mature. Riprendere i filetti del tavolino, la ceramica chiara del servizio da caffè e un accento petrolio fra due linee di ottone. Il ritmo delle coste fa da contrappunto alla griglia sul dorso del divano.

[VoxFoyer.cpp](../../Source/VoxShow/Private/Character/VoxFoyer.cpp#L158) monta `SM_Felce` a (−499, −261, 0) cm, imbardata −35°. Lo spessore delle doghe di [SM_Quinte](../../Modelli/Ingresso/SM_Quinte.py) riduce il margine dal muro. Tenere il perno a pavimento, la base in noce di circa 30 cm, il piano di sostegno a 37 cm, il vaso largo 41,6 cm con orlo a 64,3 e la cima intorno a 138 cm. Conservare i due convessi, l’uso statico e il passaggio. Per i contatti verificare le pareti e gli oggetti alle quote di montaggio.

## Fotografie viste nel browser integrato

| Fonte | Scelta per il modello |
|---|---|
| [Carbeth Plants](https://carbethplants.co.uk/cdn/shop/files/71WpvRyIWLL.jpg?v=1753777748&width=1200) e [Azbitki](https://azbitki.com/resim/2008/01/saksida-ask-merdiveni.jpg) | Cuore fitto con punte chiare in salita. In basso gli archi ricadono sotto l’orlo. Foglioline più corte agli estremi, vuoti irregolari tra i piani della chioma. |
| [Jardineiro](https://www.jardineiro.net/wp-content/uploads/2014/01/nephrolepis-exaltata-8.jpg) | Inserzione sfalsata su asse bruno. Base del lembo allargata da un lato, costa curva, margine ondulato. |
| [World Plants](https://www.worldplants.de/fileadmin/Modules/Plants/Images/ferns/NepExal4.jpg) e [iNaturalist](https://inaturalist-open-data.s3.amazonaws.com/photos/382353535/large.jpg) | Sul rovescio due file di sori lungo il bordo, da mezzalune chiare a dischi ruggine. Nervature a ventaglio sulla pagina più chiara. Rendere distinguibili fronde giovani e fertili. |
| [Nomenplantor](https://galeria.nomenplantor.org/var/albums/nomenplantor/hojas/Helecho_fronde.jpg?m=1445262075) | Pastorale verde giallo con pinnule ripiegate all’interno della curva. Le più basse cominciano a srotolarsi, la costa rimane in rilievo. |
| [Home Centre](https://media.homecentre.com/i/homecentre/163378295-163378295-HC21062021_02-2100.jpg?%24prodimg-m-sqr-pdp-2x%24=&%24quality-standard%24=&fmt=auto&sm=c) e [base del vaso Barbi](https://a.1stdibscdn.com/large-vintage-tommaso-barbi-italian-70s-ribbed-ceramic-vase-planter-brass-base-for-sale-picture-2/f_76562/f_33245732/image_1547758f_db16_4051_9c01_9f7732366919_1_1678531213758_master.jpg?width=768) | La scanalatura del corpo si assottiglia salendo verso la fascia liscia. Spessore visibile del labbro, riflesso caldo sul cerchio di ottone e fondo rientrante. |
| [Piedistallo, base](https://i.etsystatic.com/32820340/r/il/365e88/5886134819/il_fullxfull.5886134819_aerq.jpg) e [testa](https://i.etsystatic.com/32820340/r/il/5a8b7b/5838034674/il_1588xN.5838034674_gwxp.jpg) | Noce con venatura longitudinale sul fusto, gola e toro prima del bordo del disco, spalla curva sotto il piano. |
| [Soil Ninja](https://verd.ie/cdn/shop/files/Anthurium-IMG_6204.jpg?v=1682435138) e [terriccio in vaso](https://baseec-img-mng.akamaized.net/images/item/origin/a2b20a30afba8bcf1446088f1a8e25e1.jpg?im=Resize%2Cwidth%3D1280%2Ctype%3Dnormal&imformat=generic&q=90) | Scaglie rossastre, torba scura e granuli pallidi irregolari, talvolta coperti per metà. Lasciare qualche zona leggibile fra gli steli. |

## Criteri di riuscita

- Verificare su ogni fronda gli innesti e il verso delle due pagine. Controllare anche le punte, la parte interna dei pastorali e tutti i contatti fra i fusti, le lamine e il contenitore.
- Controllare l’impronta al pavimento, la spalla di supporto, il fondo, le viti e il contenimento di tutto il substrato. Cercare parti sospese, punte attraverso i bordi o sovrapposizioni accidentali e ripetere sull’intero FBX.
- Fotografare la sagoma e il retro in Cycles, poi le due facce della fronda, il riccio, il colletto, il vaso sul piedistallo e il fondo. Confrontare con le fotografie e correggere le famiglie di elementi difettose.


## Costruzione e correzioni

Le 39 fronde hanno lunghezze e curvature diverse. Ogni pinna è un guscio chiuso con costa, due pagine e margine ondulato. Il lato giovane ha un verde più chiaro. Come nelle foto del rovescio, i sori appaiono in due file sulle fronde mature. Due germogli emergono fra le fronde con 92 lembi ripiegati e 407 peli. Alla base dei piccioli ci sono 495 squame. Si distinguono le 24 coste della coppa, le 96 losanghe a sbalzo fra i filetti, la venatura lungo il fusto tornito e il fondo con l’onda e sei viti.

Nella prima chioma alcuni lembi si ripiegavano e gli innesti erano troppo radi. Il costruttore ora verifica i triangoli prima di posare ogni pinna. Cambia prima l’inclinazione, poi le proporzioni nei passaggi stretti. Anche la zolla è stata rivista. Dopo aver corretto i granuli privi di contatto, un frammento al centro si staccava solo al ritorno dell’FBX. La parte centrale della zolla ora ha triangoli espliciti prima di calcolare le quote dei granuli.

## Riscontro in Blender tramite MCP

[Compito 087](../../compiti/087-felce.md) · [Costruttore](../../Modelli/Ingresso/SM_Felce.py) · [Controlli](../../Modelli/controllo_felce.py) · [Studio](../../Modelli/felce_blender.py) · [Accostamento](../../Modelli/verde_foyer_blender.py).

| Controllo | Sorgente e FBX |
|---|---|
| Forma e collegamenti | 652.894 triangoli, 4.087 volumi collegati a terra, 4.086 contatti previsti. Nessuna interferenza inattesa, parte isolata, faccia degenere, inversione o ripiegamento. |
| Esportazione | Scarto massimo 0 mm sui vertici, anche sui due convessi. Un canale UV e dodici slot nello stesso ordine. Identici tutti i 500.142 abbinamenti distinti fra vertice, coordinate UV e materiale. |
| Profondità degli innesti | Su entrambe le versioni i 39 steli entrano nella zolla di almeno 5,31 mm, i germogli di 11,34 mm. Le 1.936 pinne entrano nella costa di almeno 0,56 mm. Prese minime di 0,55 mm per i lembi dei germogli, 0,28 mm per i peli, 0,29 mm per le squame, 0,35 mm per le losanghe e 0,27 mm per i 991 granuli. |
| Pavimento | 288 vertici del feltro a quota zero. Il feltro rientra di 3,88 mm nella base. I sei tagli delle viti rimangono a 0,26 mm dal pavimento. |
| Fusto, vaso e terra | Margini radiali di 3,09 mm sul piede, 4,48 mm sulla spalla di noce e 4,49 mm al fondo della zolla. I granuli rimangono almeno 3,44 mm dentro la bocca e le losanghe a 2,30 mm dai limiti della fascia. |
| Posa della voce 05 | Altezza 138,03 cm. Margini di separazione dalle doghe 2,81 cm, dall’applique 6,47 cm e dall’imbotte 24,38 cm. |
| Tre FBX insieme | Proiezioni lungo X nella posa di gioco. Fra la felce e il divano 21,38 cm, fra la felce e il tavolino 67,72 cm. Fra i due convessi della pianta e i sette degli arredi 45,78 cm. Considerando insieme forme visibili e collisioni il margine minimo è 21,28 cm. |

Le profondità sono distanze fra i vertici di ogni elemento e la superficie triangolata che lo riceve. La triangolazione FBX dei quadrilateri curvi cambia i minimi misurati di un massimo di 0,0011 mm. La tolleranza del controllo dei contatti è 0,002 mm. La verifica richiede sia presa sia rilievo superiori a 0,25 mm per ciascun elemento delle otto famiglie.

Le mappe delle nervature e dei sori e la risposta dei materiali alla luce sono finiture Cycles nella scena Blender. L’FBX porta le forme reali, le UV, i materiali di contratto e le collisioni. Rimangono da valutare nel passaggio a Unreal i materiali e il costo della mesh. Nessuna prova UE o in gioco.
