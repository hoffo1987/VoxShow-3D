# VoxShow · Uno studio dopo cena

Prima lettura delle tavole di Nano Banana 3, 15 dicembre 2026. L'utente vuole un posto in cui si resti
volentieri a parlare anche a registrazione finita. Le immagini guidano le proporzioni e i materiali.
La luce deve essere molto più soffusa. La [pianta](../../Data/pianta.json) resta il riferimento per le misure.

## Corridoio

![Corridoio visto dal ristoro, con porte in legno e finestre sulle stanze](concept/01-corridoio.jpg)

**Materiali.** Terrei il rovere caldo, il metallo scuro intorno ai vetri e il feltro a pannelli.
La targhetta deve lasciare spazio al nome del giocatore. La divisione in otto stanze segue la pianta.

**Luce.** Le grandi superfici bianche a soffitto si ripetono fino al fondo e attirano lo sguardo.
Ridurre molto l'emissione dal basso delle plafoniere. Usare le tre asole laterali per far rimbalzare una
luce morbida sul soffitto. Una piccola luce calda radente rende leggibile ogni targa. Dalle finestre
si intravedono i colori scelti dagli amici. Il segnale rosso ON AIR resta riconoscibile anche da lontano.

## Stanza di doppiaggio

![Prima prova dello studio, con leggio, schermo, microfono e finestra](concept/02-stanza.jpg)

**Materiali.** Tenere il piano di legno, i pannelli acustici opachi e la carta avorio. Il petrolio è un punto
di partenza. Prevedere una tinta per i pannelli indipendente da legno, cornici, carta e schermo.

**Luce.** Spegnere il cono di luce diretta al centro. Nascondere i LED in una gola sopra i pannelli e dietro
la scrivania. Lasciare visibile il riflesso del colore sulle superfici. Una lampada bassa e il piccolo fascio
ambrato sul copione mantengono un punto caldo anche quando il giocatore sceglie un colore freddo.

**Postazione.** In questa vista il filtro copre una parte del film. Spostare il braccio sul lato esterno
destro. Dalla posizione di registrazione si devono vedere tutti e quattro gli angoli dello schermo, la bocca
di chi parla nel film, gli eventuali sottotitoli e la battuta sul leggio.

### Prove di colore nella stessa stanza

Proposte di Astra da confrontare a inquadratura e luminosità dello schermo costanti. I valori sRGB sono
campioni per la prova visiva. Andranno verificati in Unreal con l'esposizione del gioco.

| Prova | Pannelli | LED indiretti | Luce sul foglio |
|---|---|---|---|
| Dopo cena | Petrolio `#39696B` | Albicocca `#FFAA69` | Ambra |
| Mezzanotte | Blu ardesia `#465577` | Lilla `#B293FF` | Ambra |
| Tè alla menta | Salvia `#647867` | Menta `#74E6CA` | Ambra |

### Indicazioni per i compiti 006 e 007

- Separare la tinta del rivestimento, il colore dei LED e la loro intensità. Tenere il segnale ON AIR,
  il leggio e gli schermi indipendenti. Anche a LED spenti devono restare leggibili uscita e copione.
- La personalizzazione delle pareti è una preferenza dell'utente. Provarla prima nelle stanze private
  con due stanze adiacenti di colori diversi. Cambiare l'una deve lasciare intatta l'altra, anche per chi visita.
  Quando si salverà la stanza, ripristinare insieme tinta dei pannelli, colore e intensità dei LED.
- Negli spazi comuni provare la stessa luce indiretta. Foyer e ristoro restano più luminosi del corridoio.
  Nel cinema spegnere la luce decorativa durante la proiezione. Restano i segnapasso e il riflesso del film.
- Controllare da entrambi i lati del vetro una clip chiara e una scura. Con una tinta rossa sulle pareti
  si deve ancora capire dalla scritta ON AIR se qualcuno registra.

## Personaggio · Studio aperto

![Prima proposta di figura intera, conservata per confronto](concept/07-persona-studio.jpg)

**Materiali.** La giacca ha una buona separazione dalla maglia. Il dettaglio delle pieghe e dei ricci
si perde alla distanza di una porta. Anche il tono della giacca si confonde con il feltro della stanza.

**Luce e gesto.** La mano aperta si legge bene. Proverei il viso con la luce morbida dello studio e una
bocca che cambi sagoma visibilmente sulle vocali. Valutare la figura anche piccola, come la vedrebbe
un amico dal corridoio.

L'utente non ha scelto questo design. Nel [prompt 07](prompt-concept.md#personaggio) si confrontano tre
modi di semplificare lo stesso adulto. A parità di abito, gesto e posa si può giudicare la forma del volto
senza scegliere in base ai colori. Le viste 08 e 09 e la modellazione del personaggio definitivo aspettano
la scelta. La prova tecnica sul manichino UE5 resta possibile con un modello provvisorio.
