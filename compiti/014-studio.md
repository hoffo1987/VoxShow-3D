# 014 Studio di doppiaggio

Di: Astra · Stato: integrato in `main` · Tappa: M1

## Cosa

Ampliare la Stanza 1 e rifinire la sala prove del 013 per l'osservazione ravvicinata in prima persona.
Rendere interattivi la tenda, gli oggetti della sala e le postazioni della prova locale.
Lasciare le animazioni del personaggio a un compito successivo.
Conservare il percorso grafico leggero.

## Criteri

- [x] Stanza 1 profonda 9 m, con porta e corridoio alle coordinate precedenti.
- [x] Percorso libero sui due lati della regia. Leggio e microfono di fronte allo schermo.
- [x] Arredi con Nanite e alternativa senza Nanite, confronto della stessa scena con e senza Lumen.
- [ ] Verificare il profilo leggero a 1080p sulla scheda di riferimento con otto giocatori.
- [x] Controllo in Unreal da vicino su copione, microfono, mixer, rack, seduta, illuminazione e vetro.
- [x] In prima persona F aziona la tenda dal lato interno. Una seconda pressione inverte
  il movimento anche in corsa. Le altre sette tende restano ferme.
- [x] Si possono prendere e lanciare cuscini e riviste, spostare gli accessori, prendere un
  oggetto anche da seduti e riordinare la sala senza riavviare.
- [x] I comandi del leggio, della piantana e della regia reagiscono alla mira in prima persona.

## Contratti usati

Modelli del 006, generazione del 007, stanza del 013, decisione 23.
La pianta usa la profondità già prevista per la singola stanza. La richiesta dell'utente del 16 dicembre
estende il dettaglio degli statici della prova. Le geometrie fini superano il budget indicativo del 006.

## Domande

Nessuna.

## Consegna

### Integrazione con `main`

Con la pianta del 031, la Stanza 1 rimane profonda 9 m e le altre sette 6 m.
La casa generata contiene 12 luoghi, 11 passaggi e 8 finestre. Se manca il materiale
del vetro, il pannello che blocca il passaggio resta visibile.

**Geometrie di riserva del profilo leggero.** Una copia di ognuno dei 54 statici
richiede il 62,6% di triangoli in meno rispetto alle sorgenti. Le 32 pieghe delle
otto tende scendono da 416.896 a 112.000 triangoli, le sei strelitzie da 1.748.100
a 262.212. Il banco e il rack insieme passano da 220.276 a 48.000.

Conteggio della sorgente alla fine dell'esportazione da Blender senza i corpi di
collisione UCX. La colonna «Obiettivo» usa la frazione di riduzione di `Tools/modelli.py`.
La riserva riporta i triangoli effettivi al livello 0 rilevati con `get_num_triangles(0)`
dopo la costruzione in Unreal 5.9. I tre valori si leggono per ogni modello in
`Saved/Modelli/esito.json` dopo la rigenerazione. Il totale somma un esemplare per tipo.
Il carico in gioco dipende anche dalle istanze visibili, dalle ombre e dai materiali.
Le misure dei tempi sono nel [023](023-luci-studio.md).

| Modello | Sorgente | Obiettivo | Riserva in Unreal |
|---|---:|---:|---:|
| `SM_Archivio` | 38.972 | 12.000 | 12.000 |
| `SM_Asta` | 18.832 | 5.000 | 5.000 |
| `SM_Avambraccio` | 10.088 | 5.000 | 5.000 |
| `SM_Banco` | 107.408 | 24.000 | 24.000 |
| `SM_BaseLeggio` | 5.420 | 3.500 | 3.500 |
| `SM_Bilanciere` | 11.632 | 5.000 | 5.000 |
| `SM_Bobina` | 17.068 | 17.068 | 17.068 |
| `SM_Computer` | 21.024 | 9.000 | 9.000 |
| `SM_Cuffie` | 65.530 | 32.000 | 32.000 |
| `SM_Cursore` | 852 | 852 | 852 |
| `SM_Cuscino` | 19.740 | 19.740 | 19.740 |
| `SM_Diffrazione` | 23.504 | 5.000 | 5.000 |
| `SM_Diffusore` | 25.476 | 15.795 | 15.794 |
| `SM_Divano` | 53.332 | 16.000 | 16.000 |
| `SM_Faro` | 8.644 | 8.644 | 8.644 |
| `SM_Finestra` | 9.168 | 5.000 | 5.000 |
| `SM_Fogli` | 9.148 | 5.000 | 5.000 |
| `SM_Frollino` | 2.736 | 1.696 | 1.696 |
| `SM_Guanciale` | 13.584 | 13.584 | 13.584 |
| `SM_Lampada` | 984 | 610 | 610 |
| `SM_Leggio` | 19.736 | 5.000 | 5.000 |
| `SM_Lettura` | 61.296 | 12.000 | 12.000 |
| `SM_Libro` | 18.076 | 18.076 | 18.076 |
| `SM_Listelli` | 3.344 | 3.344 | 3.344 |
| `SM_Microfono` | 87.392 | 65.544 | 65.544 |
| `SM_Morsetto` | 7.164 | 4.000 | 4.000 |
| `SM_Mouse` | 9.104 | 5.644 | 5.644 |
| `SM_Nuvola` | 11.752 | 5.000 | 5.000 |
| `SM_Occhiali` | 8.424 | 8.424 | 8.424 |
| `SM_OnAir` | 8.332 | 4.800 | 4.800 |
| `SM_Pannello` | 13.394 | 5.000 | 5.000 |
| `SM_Pianta` | 291.350 | 43.702 | 43.702 |
| `SM_Piattino` | 7.980 | 4.948 | 4.946 |
| `SM_Piega` | 13.028 | 3.500 | 3.500 |
| `SM_Poltrona` | 4.892 | 3.033 | 3.032 |
| `SM_Porta` | 5.368 | 5.000 | 5.000 |
| `SM_Proiettore` | 4.964 | 3.078 | 3.076 |
| `SM_Rack` | 112.868 | 24.000 | 24.000 |
| `SM_Rivista` | 14.476 | 14.476 | 14.476 |
| `SM_Rullo` | 996 | 618 | 616 |
| `SM_Schermo` | 13.760 | 5.000 | 5.000 |
| `SM_Scrivania` | 51.300 | 9.000 | 9.000 |
| `SM_Sedia` | 34.372 | 9.000 | 9.000 |
| `SM_Seduta` | 12.476 | 12.476 | 12.476 |
| `SM_Stampe` | 1.160 | 1.160 | 1.160 |
| `SM_SteloLeggio` | 2.460 | 2.460 | 2.460 |
| `SM_Tappeto` | 70.386 | 8.000 | 8.000 |
| `SM_Targhetta` | 992 | 615 | 614 |
| `SM_Tastiera` | 18.324 | 18.324 | 18.324 |
| `SM_Tavolino` | 21.016 | 5.000 | 5.000 |
| `SM_Tazza` | 17.968 | 4.500 | 4.500 |
| `SM_Telaio` | 1.556 | 1.556 | 1.556 |
| `SM_Tenda` | 28.816 | 17.866 | 17.864 |
| `SM_TV` | 4.240 | 2.629 | 2.628 |
| **Totale** | **1.445.904** | **541.262** | **541.250** |

### Prove precedenti sul ramo di sviluppo

Ramo `astra/014-studio` sopra `astra/013-prova-sala`, [richiesta di merge 17](https://github.com/hoffo1987/VoxShow-3D/pull/17).

La pianta porta la prima stanza da 52,8 a 79,2 m². L'allestimento nasce in `FVoxDemoRoom` all'avvio
locale con `-VoxDemo`. Il resto degli studi mantiene le dimensioni originali. Come riferimento per la disposizione di
schermo, postazione del doppiatore e banco ho usato le [foto di Studio 1 di krADR](https://www.kradr.co.uk/studios/studio1).
I modelli e il fotogramma del porto sono originali. Il copione sul leggio racconta la scena proiettata.

I primi 29 modelli comprendono undici revisioni e diciotto aggiunte. In quella versione se ne vedono 28,
compresi la finestra, la porta e il telaio. Il tendaggio verticale resta disponibile nella libreria.
Per riprodurre la verifica
su un'altra copia, preparare la mappa e i modelli con `Tools/build.ps1 -Gioco`. I binari generati
rimangono locali.

Nella seconda passata ho rifinito l'intero insieme per la vista in prima persona.

- In cabina il morsetto si aggancia al piatto dell'asta. La spia accanto alla manopola segue la
  prova di voce. Il leggio ha fermagli, segno di lettura e lampada. La griglia del microfono,
  la sospensione e le molle del braccio si distinguono anche dal lato del copione.
- In regia il monitor mostra l'atmosfera selezionata sopra una forma d'onda illustrata.
  Ho aggiunto manopole, cablaggi, indicatori, finiture delle cuffie e due stampe originali.
  I comandi attivi di mixer e rack sono descritti sotto.
- Il salotto ha un plaid a frange, cuscini profilati e una piantana con paralume plissettato.
  Per la sala ho rifinito tende, pannelli, diffusori, faretti e isole sospese a soffitto.
- Ogni studio ha una sola finestra sul corridoio (brief, q27). Sopra il divano, al posto dei tre
  pannelli, un unico vano largo 262 cm e alto 122 cm parte da quota 117 cm. Il vetro blocca
  il passaggio anche quando la tenda è raccolta in alto.
  La mappa genera le otto finestre. Le finiture del corridoio visibili dal divano sono locali alla prova.
- I materiali opachi degli arredi dichiarano l'uso con Nanite già durante la generazione
  senza renderer. La verifica intercetta nei registri l'avviso di utilizzo mancante o di
  compilazione fallita per i materiali di VoxShow.

- Il profilo alto usa DX12, SM6, Lumen, ombre virtuali e Nanite sugli arredi. Il profilo leggero
  disattiva questi ultimi tre effetti e abbassa la risoluzione interna. I due profili sono avvii
  dedicati della prova. Le preferenze di una serata restano separate.
- Il [modello di riserva di Nanite](https://dev.epicgames.com/documentation/unreal-engine/nanite-technical-details)
  conserva il 100% dei triangoli di 23 oggetti con dettagli fini. Il valore automatico faceva
  sparire fili del filtro, scale del mixer e parti del tappeto. Gli altri statici di Stanze
  hanno un obiettivo del 62%.
- `Tools/demo.ps1 -Verifica` prova i comandi e fa scorrere una capsula delle dimensioni del
  giocatore lungo i due varchi e contro il divisorio. Le foto 11–18 documentano studio, mixer,
  divano, ingresso, regia, rack, archivio e cabina vista attraverso il vetro.
  Le foto 19–23 mostrano asta, stampe, soffitto, tavolino e ingresso. Le foto 24 e 25 guardano
  attraverso la finestra dai due lati. Ripetere con `-Leggera` per confrontare le stesse inquadrature.
- La voce rimane sintetica. Registrazione, rete, animazioni del personaggio e opzioni permanenti
  sono fuori da questa prova.

### Tenda e arredi da vicino

Nella prova locale avvicinati al divano, inquadra la finestra in prima persona e premi F.
La distanza massima lungo la mira è di 245 cm. Si può puntare anche il vetro scoperto o il
cordino. Il suggerimento cambia da «Abbassa la tenda» ad «Alza la tenda» appena parte la discesa.

`AVoxStudioWindow` separa il telaio e il tirante fissi da quattro istanze della falda in lino.
Le pieghe cambiano altezza e profondità in successione. La corsa dura 1,45 secondi, si inverte
con F e a fine corsa il calcolo si ferma. Lo stato è locale a ogni finestra e si azzera al riavvio.
La mappa genera il serramento anche in partita. Il comando è riservato a `-VoxDemo`.

Le foto 26–29 mostrano la finestra aperta, in movimento, chiusa e vista dal corridoio.
`Tools/demo.ps1 -Verifica -FilmTenda` salva 145 fotogrammi a passo fisso in
`Saved/Foto/Tenda/`. Il percorso verifica anche la distanza, il lato del cordino, la corsa
invertita, le quote del bordo e l'indipendenza delle otto tende.

Ho rifinito altri nove arredi. In cabina il selettore rimane libero accanto al filtro,
i cavi seguono l'asta e gli angoli dei fogli si sollevano dal leggio. In regia si distinguono
gli strumenti, i cursori, le prese del rack e gli snodi delle cuffie. Nel salotto il plaid
segue il bracciolo. Gli accessori sul tavolino ora sono oggetti indipendenti.
Le foglie hanno nervature e inclinazioni diverse.

### Verifica del 16 dicembre

Build Development di gioco ed editor riuscita. Dopo i primi 28 modelli ho importato la falda,
il telaio modificato e i nove arredi rifiniti. Tutti gli 11 modelli di questo passaggio hanno
dati Nanite e materiali assegnati. Il profilo alto riporta `Nanite=26/26 SM6=1` per le mesh
controllate all'avvio, incluse le due della finestra.

Il controllo geometrico in 201 posizioni, con 183 sezioni della falda, ha dato un sormonto
verticale minimo di 2,6 mm fra pieghe e un margine minimo di 5,6 mm sul davanzale.
La battuta in noce dietro l'orlo intercetta la luce radente dal corridoio.

Le due prove automatiche hanno prodotto 29 immagini ciascuna a 1600 × 900. Nel profilo
leggero risultano disattivati Nanite, le ombre virtuali, la luce indiretta e i riflessi
di Lumen. Verificati anche i 145 fotogrammi della corsa in prima persona con il profilo alto.
Superati 64 controlli sulla pianta e 27 test VoxShow. Le prove usano lo stesso PC con DX12.
Restano da misurare le prestazioni su altre GPU.

### Oggetti in prima persona

Per la richiesta successiva dell'utente ho separato gli oggetti dagli arredi. Ho rigenerato
20 modelli, con 12 aggiunte e 8 revisioni. Il tavolino in noce ha intarsi lungo il bordo,
la rivista «Rullo» riprende la scena del traghetto e il cuscino ha impunture, profilo e
bottone su entrambe le facce. Ho lasciato la tazza vuota per poterla capovolgere.

| Dove | Cosa si può prendere |
| --- | --- |
| Divano | Cuscino quadrato e guanciale cilindrico |
| Tavolino | Rivista, libro, tazza, piattino e due biscotti separati |
| Regia | Cuffie, mouse, tastiera, seconda rivista e occhiali |
| Archivi | Tre bobine per scaffale, estraibili dal ripiano |

La mira si ferma alla prima superficie solida entro 225 cm. F prende o lascia, la rotella
regola la distanza, Z e X ruotano. Tenere premuto il sinistro fino a 0,82 secondi e rilasciarlo
per tirare. Il destro lascia cadere. Backspace riporta i 19 corpi alla posa di partenza.
I comandi della seduta e delle postazioni sono nel [README](../README.md#sala-prove-locale).

La presa usa un vincolo elastico di Chaos. Massa, attrito, smorzamento e rimbalzo dipendono
dall'oggetto. Il lancio eredita la velocità del giocatore. La carta offre resistenza secondo
l'inclinazione. La capsula del giocatore ignora i piccoli oggetti. La seduta sposta la visuale.
Presa e seduta non aggiungono animazioni al personaggio. Gli urti sono silenziosi su richiesta
dell'utente. In futuro usare registrazioni reali con licenza libera verificata e crediti dove previsti.

Il banco ha due cursori stereo collegati e un indicatore del segnale. Il rack cambia filtro
alla voce di prova. Il leggio passa a una seconda scena. Piantana e quadri permettono di
cambiare luce locale e pareti. Tutto rimane nella prova locale, senza stato replicato.

Per ripetere i controlli si usa `Tools/demo.ps1 -Verifica`. Aggiungere `-SoloOggetti` per
saltare le verifiche precedenti o `-FilmOggetti` per catturare i lanci dei due cuscini e della rivista
al posto delle foto 30–33 e 41–44. Le foto successive mostrano lampada, copione, banco, seduta, piattino, cuffie e bobina.

Ho compilato gioco ed editor e verificato i 20 modelli rigenerati. Il primo import manteneva
una collisione automatica di troppo su computer, cuffie e microfono. Dopo la correzione sono
rimasti rispettivamente 6, 3 e 19 volumi, tutti quelli previsti. In Unreal la prova completa
è riuscita sia con Lumen e Nanite (38 mesh su 38 con dati Nanite), sia con il profilo leggero.
Ho verificato 338 fotogrammi a 30 fps dei lanci e 40 immagini del percorso leggero.

### Fodere e dettagli ravvicinati

In questa passata ho ripreso i 38 modelli dello studio. Nella cabina ci sono il selettore del
microfono, il pressacavo del faretto, le molle delle pinze, le cuciture dei pannelli, i tiranti
e le guide della tenda. In regia si vedono prese, scale dei canali, impunture della sedia e tasti.
In salotto ho rivisto l'orlo del plaid, le cerniere degli occhiali, le copertine e le stoviglie.

Il cuscino quadrato usa 405 nodi elastici, il cilindro 225. La presa si calcola dal punto colpito
dalla mira. Le molle lavorano lungo gli assi e sulle diagonali con passi di al massimo 1/144 s.
La gravità, l’accelerazione e la rotazione agiscono sulla rete. L'impulso di un urto si distribuisce
attorno al contatto e la fodera recupera la forma. Il bottone e le cuciture seguono lo stesso campo
di spostamenti. La superficie aggiorna posizioni, normali e tangenti. A riposo il calcolo si ferma.

Per il volo, la presa e gli urti fra oggetti resta un nucleo rigido Chaos con rilevamento continuo.
Quando la fodera avanza contro un ostacolo, le sonde applicano una resistenza al nucleo
nel punto di contatto. Il profilo di collisione è semplificato,
quindi non si può schiacciare il cuscino fino a farlo passare attraverso un varco stretto.
Nanite resta attivo sulle risorse statiche. I due rivestimenti mobili usano sezioni dinamiche
del modulo `ProceduralMeshComponent`. Restano esclusi strappi, rotture e simulazione delle singole pagine.

Ho rigenerato i 38 modelli con Blender e Unreal. L'importazione ha collegato 211 slot di materiale
e contato 97 volumi di collisione. La ripresa completa con Lumen e Nanite ha prodotto 513 fotogrammi
a 30 fps. Il controllo misura l’incavo lungo l’asse della presa e lo spostamento massimo dei vertici
rispetto alla forma di riposo nei 160 ms successivi all’impatto. Valori della ripresa in centimetri.

| Oggetto | Incavo alla presa | Incavo in carica | Spostamento all’urto | Spostamento in appoggio |
| --- | ---: | ---: | ---: | ---: |
| Cuscino | 3,18 | 4,35 | 4,49 | 0,68 |
| Guanciale | 4,79 | 6,04 | 3,93 | 0,69 |

Il test controlla la scala unitaria dei rivestimenti e conta solo gli urti successivi al rilascio.
Dopo Backspace lo scarto dalla forma originale deve essere inferiore a 0,1 mm.
Il percorso completo è riuscito anche in modalità leggera con 44 foto. Le due build Development,
i 27 test VoxShow e i 64 controlli della pianta sono passati. Nella ripresa, a scorrimento lento,
si nota in qualche fotogramma una scia sottile sopra il cordoncino chiaro durante la carica.

## Movimento delle fodere e caduta di piatto

La prova locale usa `M_VoxFodera` per tutti gli slot dei due cuscini, cordoncini e bottoni
compresi. Il filtro temporale riceve il movimento della stoffa rispetto al nucleo grazie alle due
posizioni ricostruite nel materiale. UV0 rimane riservato alla trama. Lo stesso vertice viene
seguito anche durante la rotazione dell'oggetto. Quando il cuscino si ferma o viene riordinato,
gli scarti si azzerano. La prova usa
`r.TSR.ShadingRejection.Mode 0` e `r.TSR.ShadingRejection.SampleCount 1` per scartare più
rapidamente i campioni nelle zone appena scoperte. Si applicano soltanto alla sessione avviata
da `Tools/demo.ps1`. I profili conservano le proprie risoluzioni e le opzioni Lumen e Nanite.

Chaos arresta il nucleo. Il ripieno continua verso il piano d'impatto, si espande lateralmente
e perde velocità per attrito. Il primo contatto è meno smorzato del ritorno. Il peso di ciascun
nodo dipende dalla distanza dal contatto e dalla profondità nella stoffa. La zona coinvolta
si allarga sulla faccia del quadrato e lungo l'asse del cilindro. Il limite di collisione UCX
rimane quello descritto sopra.

Nella prova automatica dopo i tre lanci la camera scende al livello del pavimento. Il quadrato
parte orizzontale, con il centro a 95 cm. La prova misura la distanza tra gli estremi locali
della fodera lungo Y, richiede un contatto nuovo, uno spessore minimo entro 16,9 cm e almeno
5 mm di recupero. Backspace riporta la rete a riposo. Nel filmato a 30 fps lo spessore passa
da 18 cm a 14,20 cm e si assesta a 17,10 cm. Lo spostamento massimo dei vertici nei primi
180 ms dopo gli urti dei due lanci è di 6,59 cm per il quadrato e 5,66 cm per il cilindro.

Per il confronto ho usato i PNG della carica (da `presa-095` a `presa-104`, 1600 × 900,
30 fps). Nella fascia da x 890 a 1055, y 395–499, conto i pixel chiari almeno tre righe sopra
il bordo. Soglia RGB su 8 bit con R > 110, G > 75, R > G + 9 e G > B. Il bordo è il primo pixel
di quel colore seguito da verde (G > 65 e G > 1,08 × R) fra 3 e 9 righe più sotto.
Sui dieci fotogrammi ho contato 299 pixel nella versione `70f7f92`, 9 dopo la correzione
del moto, 7 nella versione finale. Al forte ingrandimento resta una traccia tenue sulla piega.
Questa misura riguarda la piega superiore del quadrato in quella sequenza
e lascia fuori gli aloni sotto soglia.

Ho ricostruito i 38 modelli della prova, con 211 slot di materiale e 97 volumi di collisione.
In salotto ho rivisto il passo delle impunture, la fascia del guanciale, la trama del plaid,
gli intarsi e le ceramiche. In cabina ho rifinito la sospensione del microfono, la piega dei
fogli, i diffusori, la tenda, il tappeto e le cornici. In regia i 16 segmenti del misuratore si
affacciano nelle aperture del banco. Le bobine hanno asole passanti e l'archivio ha dorsi numerati.

Ho verificato la sequenza completa di 568 fotogrammi, la presa e la caduta in tempo reale con
`-SoloOggetti`, le due build Development e i 64 controlli della pianta.
Il percorso leggero ha prodotto 45 foto e ha superato la prova di caduta con uno spessore
minimo di 14,64 cm e 17,09 cm in appoggio. Gli stessi valori sono stati misurati nella prova
breve in tempo reale con Lumen. I 27 test VoxShow sono passati.

### Strelitzie e finiture della casa

Ho ricostruito la strelitzia in Blender. Ogni picciolo si allarga nella guaina,
emerge dalla propria conca nel terriccio e curva nella nervatura della foglia.
Sopra e sotto la lamina le venature seguono i lembi, anche dove si aprono i tagli.
Il germoglio è ancora avvolto. Le due infiorescenze hanno una brattea a barca.
Il vaso tornito ha un piede, un sottovaso, smalto e fregio in rilievo.
Le zolle al piede di ciascun gambo dipendono dalla sua posizione e dal suo diametro.
Fibre, perlite e corteccia spezzano la superficie anche viste di taglio.

La prova locale usa sei esemplari. F a mani libere sfiora un getto visibile
entro 160 cm. I 19 oggetti della stanza possono spostare la vegetazione.
Il vaso è rigido, con un volume UCX. La chioma lascia passare l'oggetto e ne
frena il moto al contatto. La forza dipende da massa, velocità e punto colpito.
Ogni stelo ha una risposta elastica smorzata. Il piede rimane ancorato e la
torsione aumenta verso i bordi della foglia. Backspace azzera anche queste oscillazioni.

Il controllo usa la traiettoria del centro dell'oggetto con un ingombro ellissoidale
orientato. Le sonde seguono la stessa deformazione dei vertici di `M_VoxLamina`.
È un'approssimazione locale, senza urti tra foglie, simulazione dei singoli
triangoli o replica in rete. Il materiale fornisce al motore anche lo spostamento
del fotogramma precedente.

Le dieci serie di tinta, normale e ruvidità includono i materiali di foglie, terra
e ceramica. Ho rivisto anche la venatura delle doghe, i tessuti, il metallo satinato
e i raccordi delle finiture in `L_Casa`, inclusi il foyer e la passatoia del corridoio.
Per aggiornare una copia precedente, seguire la sezione «Modelli, materiali e foto»
del README. La verifica con `-FilmFoglie` conserva la vista di gioco durante il lancio.

Durante un'esportazione da Blender è partito un altro editor a riga di comando.
Il nostro importatore si è avviato mentre l'altro era ancora aperto. L'avvio del listener MCP ha segnalato la porta 8000
occupata. Lo script ora ricontrolla la disponibilità di Unreal subito prima di importare.
L'ultima importazione della pianta e delle tre mappe è riuscita senza l'errore di porta.
Ho riservato 128 texel su 1.024 della texture alle fibre che proseguono dal gambo nella
costa. Così la sfumatura all'innesto resta continua anche a distanza ravvicinata.

La strelitzia ha 291.350 triangoli alla fonte, 180.636 sul modello di riserva,
15 materiali, una collisione rigida e 4.993 sonde condivise. Questo livello di dettaglio
è destinato alla prova in prima persona. Rimane da misurarne il costo sul PC meno potente.

Ho ricompilato i due target Development. Con Lumen e Nanite la rivista inclinata
ha prodotto 0 contatti a vuoto, 8 nella chioma e un picco di 15,459 cm.
Dopo 3,27 s lo scarto era nullo. La pressione simulata di F ha prodotto 8,76 cm.
Ho conservato 53 inquadrature e 97 fotogrammi del lancio a 30 fps.
La prima sequenza con la rivista orizzontale è passata anche in modalità leggera
con 8 contatti, un picco di 16,151 cm e ritorno a zero dopo 3,25 s.
Dopo il ritocco alle fibre una prova leggera si è fermata sulla verifica
del comando della tenda davanti al divano, prima dei lanci. Lo stesso controllo è
passato alla ripetizione senza modifiche. La causa intermittente resta da isolare.
Con la rivista inclinata nel profilo leggero in tempo reale si sono registrati
0 contatti a vuoto, 7 nella chioma, 20,779 cm di picco e scarto nullo dopo 3,25 s.
La pressione di F ha prodotto 7,77 cm. Anche qui sono state verificate tutte le 53 foto.
La risposta dipende dal passo di Chaos e dall'orientamento dell'oggetto nel singolo
fotogramma. Il test richiede un urto e il ritorno a riposo, senza imporre un conteggio fisso.
Sono passati i 64 controlli della pianta e i 27 test VoxShow. All’avvio di Unreal
restano le 14 righe «Condition failed» già segnalate.
