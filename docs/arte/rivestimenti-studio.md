# Il tessuto delle pareti e il battiscopa dello studio

## Intenzione

La prima cosa che si deve leggere dal divano è la sagoma in noce dell’ingresso. La seconda è la linea sottile che corre a 91 cm da terra, gira intorno alle quattro pareti e si ferma sul coprifilo. Il tessuto blu assorbe la luce diffusa. Una luce di taglio rivela l’ordito e i rientri fra i teli. Il bordo scuro dei binari e la costa superiore del battiscopa separano il rivestimento dal parquet anche nella tinta sabbia.

## Da quali esempi partiamo

- Nelle [fotografie del Battery Studio 2](https://milocostudios.com/studios/battery-studio-2/studio-photos/) e del [Blue Bell Hill](https://milocostudios.com/studios/blue-bell-hill/studio-floorplan/) di Miloco ho osservato la scala dei campi di tessuto accanto al banco e il passaggio alle finiture in legno. Qui ho scelto campi verticali larghi circa 90 cm. La cornice della finestra determina i tagli più piccoli.
- I [campioni di Camira Cara](https://www.camirafabrics.com/en-uk/contract/fabrics/cara) guidano l’armatura a piccoli motivi, il pelo corto e il colore del filato. Il campione del modello misura 32 cm. I 346 passi longitudinali e i 288 trasversali sono una scelta visiva per la scala della stanza.
- I [dettagli di FabriTRAK](https://www.fabritrak.com/resources/trak-pdf-details) nelle tavole 31.26, 32.1 e 32.2 sui telai e sui giunti verticali e orizzontali, insieme alla [sezione dei profili Fabricmate](https://www.fabricmate.com/web/content/slide.slide/54/datas?download=true#page=3), spiegano dove ripiegare la stoffa e come alloggiare le cimose. Fra due teli ci sono due labbri separati davanti al fondo scuro.
- La [foto del battiscopa posato](https://yongjininterior.com/entry/%EC%9A%A9%EC%96%B4%EA%B1%B8%EB%A0%88%EB%B0%9B%EC%9D%B4%EC%97%90-%EB%8C%80%ED%95%B4), le [indicazioni di posa Orac](https://www.oracdecor.com/lv_lv/blog/post/practical-tips-when-placing-skirting-boards-en) e la [sezione Squarejolly di Profilitec](https://us.profilitec.com/en-us/product/wall-covering-profiles/decorative-profiles-for-walls/square-section-trims-for-coverings-squarejolly-sj) hanno guidato la giunzione angolare, il piede arretrato e il filo chiaro nella gola. Il disegno del profilo e il tono dell’ottone riprendono gli arredi VoxShow.

Tutte le texture vengono calcolate dai generatori. Le fotografie sono riferimenti per il disegno dei pezzi.

## Costruzione e posa

Una mesh con origine sul pavimento in asse alla porta. In Blender X e Z corrispondono a `FVoxDemoRoom::BuildStudio`, Y è invertita. Le misure sono in centimetri.

| Parte | Quote e verifiche |
|---|---|
| Quattro lati | X da −440 a 440, Y da −390 a 510, Z da 0 a 320. Centro in pianta (0, 60). Dalla parete grezza al tessuto ci sono 2 cm. |
| Ingresso | Vano di 110 × 220 a Y −390. Il coprifilo in tre pezzi ha tagli a 45°, filetto in ottone, compensatore sopra il telaio e due protezioni avvitate al piede. Il giunto sotto la porta è del 068. |
| Finestra | Vano di 262 × 122 con centro X 213 e soglia a Z 117. L’incasso segue il risvolto del 064, compresi davanzale e carter. Il sottotelaio scuro si arresta a 0,1 mm dal noce. |
| Rivestimento | Due ordini di stoffa separati da un profilo fra Z 89,86 e 91,74. Le fughe da 2,42 mm fra i teli lasciano vedere i bordi smussati. La stoffa ha coordinate proprie anche sui risvolti. |
| Battiscopa | Ventiquattro tavole su otto profili sovrapposti, con taglio adattato alla profondità dei due lati in ogni angolo. Aggetto dal filo grezzo di 10 cm sui lati, 8,5 all’ingresso e 6 sul fondo. Il labbro di gomma tocca il parquet a Z 0,285. La guarnizione in alto termina a 14,337. |

### Raccordo con il 068

La faccia inferiore della guarnizione è a Z 0,285. Il bordo utile si trova alla frazione 0,774 della distanza fra telo e filo esterno dello zoccolo. Il perimetro del parquet 068 arretra di 0,115 cm fra fuga e bisello della faccia superiore. Anche sul fondo resta più di un centimetro di appoggio.

| Lato | Bordo del parquet finito | Limite della guarnizione a contatto | Sormonto |
|---|---|---|---|
| Laterali | X ±436,885 | X ±431,808 | 5,077 cm |
| Ingresso | Y −386,885 | Y −382,969 | 3,916 cm |
| Fondo | Y 506,885 | Y 504,904 | 1,981 cm |

### Finiture

Il noce ha vena longitudinale sulle tavole e sull’architrave, verticale sui montanti. I singoli pezzi pescano porzioni diverse del campione da 4096 × 1024. La tela ha mappe da 2048 × 2048. La serie comune `Officina` serve per gomma e metalli. Il taglio su ogni testa di vite è scavato, con fondo ribassato e rondella separata.

## Criteri di accettazione in Blender

1. Dalla stanza si devono distinguere le due fasce di tessuto, l’anta e la finestra, con la stessa posizione del parquet e dei serramenti delle rispettive scene.
2. In luce radente i fili cambiano direzione ai bordi e la fuga resta scura. Nei macro si leggono le fibre, le coste delle tavole, i filetti incassati, le viti e i giunti.
3. Il profilo prosegue fra i lati anche dove cambiano profondità. Il vano libero della porta e quello della finestra devono rimanere aperti in tutti e nove i volumi di collisione.
4. La proprietà intera **Tinta** di `SM_ParetiStudio` pilota soltanto il nodo `Tint` del tessuto. 0 blu, 1 petrolio, 2 vino, 3 sabbia, 4 prugna. Gli stessi valori lineari di `SetPaint` sono verificati dopo la riapertura del file.
5. Le scene si devono riaprire con tutte le immagini incorporate. Il controllo dell’FBX confronta ingombri, slot, UV, triangoli e aperture con la scena isolata.

## Collegamento successivo alla stanza

La consegna 069 riguarda il modello e i render Blender. Il codice della stanza usa ancora i blocchi di `BuildStudio`. Per la futura posa sostituire i blocchi dei rivestimenti, degli zoccoli e del coprifilo d’ingresso con `SM_ParetiStudio` all’origine. Conservare parquet, cornice luminosa, soffitto, nicchia numerata, pannelli, listelli, serramenti e meccanismi come elementi indipendenti. La pianta gestisce già le collisioni.

Per le stanze specchiate mantenere il lato della finestra. Con `Set.Prop` a imbardata zero, la rotazione di 180° applicata da `Facing` nella stanza specchiata richiede la compensazione della scala X a −1. Verificare in integrazione l’allineamento con la porta e con la finestra delle due ali.

Creare `Wall` dallo slot `MI_TramaPareti` con `CreateDynamicMaterialInstance` per far agire `SetPaint` su `Tint`. Le giunzioni hanno geometria propria, quindi il materiale conserva le UV della stoffa. `Tools/modelli.ps1`, `Tools/modelli.py` e `Tools/materiali.py` dichiarano già le serie, i materiali e i nove volumi. La soglia di semplificazione è 36 000 triangoli.

[Consegna, verifiche e comandi di rigenerazione](../../compiti/069-pareti-studio.md)
