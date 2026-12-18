# Il soffitto della sala di registrazione
## Intento
Dalla porta si deve leggere una sola linea di luce che accompagna la stanza e risale sul soffitto.
In primo piano il noce segue il profilo senza stirarsi sui risvolti. Gli angoli devono chiudere
anche a luce spenta. I binari servono i dieci adattatori del 061 e le dodici isole del 065
trovano appoggio su quarantotto distanziali. Mantenere quote, palette e funzioni di BuildStudio.

## Riferimenti osservati
- [Berkeley Hills Recording Studio, Eluminations](https://www.eluminations.com/berkeley-hills-recording-studio).
  Alternanza di campi assorbenti, binari a vista e luce puntuale nei vuoti fra isole.
- [Knauf Cleaneo SK 8/18 R](https://knauf.com/de-DE/p/produkt/cleaneo-sk-8-18-r-12-5-11490_0010).
  Foratura tonda da 8 mm a passo 18 mm con bordo pieno. Campiture adattate alla sala.
- [LED-Studien AL67](https://shop.led-studien.de/en/accessories/aluminium-profiles/2m-led-light-cove-profile-for-indirect-lighting/al67bund).
  Labbro che scherma il nastro, coperchio opale e luce riflessa verso l'alto.
- [GLOBAL Trac Pro](https://kesko-onninen-pim-resources-production.s3-eu-west-1.amazonaws.com/pimdocuments/AST_MISC_18541096.pdf#page=4).
  Sezione a canale aperto, polarizzatore, conduttori isolati e alimentazione di testa.
  Sezione e contatti adattati al campione del faro 061, in scala VoxShow.

## Vincoli
Origine della stanza. X invariata, Y ribaltata rispetto a BuildStudio, quote in centimetri.
Intradosso 316,5, sommità 319,5. Centro della linea opale a 307. Lavanda, Laguna e Tramonto.
Lavoro locale. Nessun avvio di Unreal, pacchetto di gioco o pubblicazione.

## Costruzione

- Il velo scuro chiude le fughe fra 64 moduli da 108 cm. Ogni lastra in Blender ha 58 × 58
  fori con un invito da 0,22 mm sul raggio, uno sviluppo di 12,5 mm e un bordo pieno.
  Una sola mesh condivisa permette alla camera di salire tra il solaio e le isole.
  L'FBX mantiene i bordi e le fughe. Il motivo in scala passa a tre mappe ripetute ogni 18 cm,
  con la normale in convenzione DirectX e il centro dei fori allineato alla versione fotografica.
- Il noce si interrompe in quattro spezzoni per lato. I risvolti usano la lunghezza reale del
  profilo per lo sviluppo delle UV. La faccia e il filetto metallico aggirano gli angoli con
  tagli obliqui calcolati sulle due diverse sporgenze. I risalti del profilo trattengono il diffusore.
  Sotto il tratto centrale da 76 cm sono leggibili i singoli componenti. Il resto del nastro è continuo.
- L'emissione frontale è distinta dalla sorgente indiretta schermata sulla sommità.
  La radice `SM_SoffittoStudio` controlla entrambe con `Luce` da 0 a 2 e `Intensità` da 0 a 3.
  I riflessi aggiuntivi nel set di sala seguono gli stessi comandi. I faretti e le isole
  mantengono la loro luce calda. Le potenze di posa sono destinate alla fotografia Cycles.
- I due canali sono aperti inferiormente, con labbri, testate e conduttori incassati negli isolatori.
  La battuta entra di 5 mm nel binario, con luce centrale per il pattino del 061.
  I rosoni e i passacavi del 065 salgono fino a 316. Sessanta appoggi raccordano i 5 mm residui.

## Integrazione successiva
Sostituire in BuildStudio lastra, fasce alte, profili LED e due barre provvisorie.
Conservare la collisione del solaio una sola volta e gli attuali piazzamenti dei fari e delle isole.
Collegare entrambe le emissioni alla tinta di studio. Il set fotografico lavora in coordinate locali,
con la nicchia 071 centrata sulla parete sinistra. Gli arredi di contesto sono quelli delle viste
verso l'ingresso e il divano. Il file di posa è autonomo anche senza le copie di provenienza.
