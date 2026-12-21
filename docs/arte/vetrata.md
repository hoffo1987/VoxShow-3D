# Il vetro della regia

Il primo sguardo passa attraverso il vetro e cade sul banco. Il secondo si ferma sul bordo
del piano d'appoggio e sulle linee dorate che guidano verso la scritta. La luce di taglio
deve lasciare distinguibili il neoprene, il fermavetro e il primo labbro di legno.

## Riferimenti osservati

- Le [due fotografie degli Hidden Track Studios a Folkestone](https://www.curuxacustoms.com/en/hidden-track-studios/)
  mostrano un largo vano accanto al banco. Una cornice calda profonda isola il vetro dal muro
  e l'imbotte scura si continua nella stanza riflessa. Riprendere lo stacco e la larghezza del campo.
- [Studio Line di The Soundproof Windows](https://thesoundproofwindows.co.uk/noise-reduction-products/soundproof-studio-windows/)
  descrive un telaio in legno, un accoppiamento laminato e una guarnizione in neoprene perimetrale.
  Riprendere il contatto elastico. Nella sala di VoxShow ci sono due varchi laterali aperti e una sola
  lastra da 14 mm. Nessuna prestazione acustica del prodotto di riferimento è attribuita al divisorio.
- [KLUŚ PDS-NK](https://www.klusdesign.com/product/pds-nk-extrusion-24555), profilo da incasso 22,2 × 12 mm.
  Riprendere la profondità, le alette sul bordo della fresata e il terminale del canale.

## Disegno

Le quote di partenza vengono da BuildStudio in VoxDemoRoom.cpp. Piano di appoggio largo
452 cm, parete alta 320, centro della lastra a 177 e del cartiglio a 282. Lasciare intatto
il campo libero centrale. La sala vede una coppia di ante impiallacciate a libro,
la regia una serie di pannelli tessili. La zoccolatura rientra tra due piedi fasciati in ottone.
Sopra, due campi di listelli e un cartiglio in smalto verde petrolio. La numerazione resta
sostituibile da 01 a 08. Il motivo di sette barre riprende la finestra della sala.

## Costruzione

L'origine è al centro, a terra. La sala guarda lungo +Y in Blender. Il divisorio si posa in
corrispondenza di (0, −230, 0) nella stanza di riferimento di BuildStudio. Spessore
massimo di 26 cm sul bordo del davanzale. La lastra occupa le quote 100,5–253,5 cm.
Il contatto delle guarnizioni è a 7,01 mm dal piano mediano, lasciando un centesimo
di millimetro rispetto alla faccia. Su ogni lato un pressore sagomato di metallo
con filetto di ottone segue le quattro battute. Otto spessori elastici centrano la lastra.
Sopra il davanzale le sorgenti verticali continuano attraverso i risvolti del bordo.
Le due linee sotto l'architrave hanno lente opalina, alette e tappi separati.

La fascia superiore ha 32 elementi fresati per campo. Sul lato sala le due tavole in
noce utilizzano lo stesso foglio con U opposta e la stessa quota di taglio al centro.
Per questo motivo il disegno a fiamma si apre senza salto. La superficie PiumaNoce
porta colore, rugosità e microprofilo derivati dalla stessa distribuzione dei pori.
I sei cuscinetti sul lato regia hanno un bordo riportato che percorre i quattro raccordi.

## Destinazione

- Il generatore del telaio utilizza il catalogo dei materiali comuni, Officina e PiumaNoce.
  Sette UCX proteggono piedritti, basamento, davanzale, architrave e battute laterali.
  Il valore 24.000 per il modello di riserva è un obiettivo di importazione.
- La lastra separata si esporta con l'opzione `--lastra`. Rimane fuori dal catalogo
  automatico opaco. In fase di integrazione usare il materiale traslucido della regia
  e la sua singola collisione, con ombre opache disabilitate.
- Sostituire in seguito i blocchi di BuildStudio. Evitare di sommare le vecchie fasce o
  una seconda lastra. Mantenere le diciture dinamiche sui due lati, centrando il testo
  a 284,24 cm di quota con 11,86 cm di scostamento dal piano mediano.
  In Blender le diciture sono curve di testo modificabili.
- Pavimento, soffitto, pareti di sfondo e arredi sono scenografia fotografica.
  Fra le viste si spostano il leggio e il microfono per lasciare libero il primo piano.
  Il render dello studio non certifica la collocazione finale degli arredi in gioco.
