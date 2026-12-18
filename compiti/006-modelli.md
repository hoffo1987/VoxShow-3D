# 006 Modelli: stanze, oggetti, personaggi

Di: Astra · Stato: in corso · Tappa: M0–M1
Brief: «Personaggi», «Rischi» punto 4, decisione 21 confermata il 15 dicembre 2026

## Cosa
Astra fa i modelli della casa in Blender, guardandoli con Blender MCP, a partire dalle tavole del compito 005.
Ogni modello nasce da uno script Python di Blender in `Modelli/`, che lo costruisce e lo esporta (regole in
`CONTRATTI.md`, voce «Modelli»). Le animazioni vengono da asset pronti.

Primo giro, per la prima serata (M1):
- **Casa.** Porta con telaio e anta, targhetta, lampada del corridoio.
- **Stanza di doppiaggio.** Scrivania, computer, sedia, leggio, microfono, schermo.
- **Proiettore e cinema.** Proiettore, rullo, poltrona del cinema.
- **Ristoro.** Divano e TV.
- **Un personaggio di prova.** Stilizzato, nel tono di Lockdown Protocol, sullo scheletro del manichino di UE5, con la
  bocca che si apre. È la prova che decide se i personaggi li fa Astra (decisione 21, punto 2).

Le animazioni (Game Animation Sample di Epic, Mixamo) e quello che non conviene modellare si scelgono pronti.

### Dal primo giro di concept del 005

Seguire le [indicazioni di direzione artistica](https://github.com/hoffo1987/VoxShow-3D/blob/2df84b0a610dd64341e85f7835fd32d6b6c2c7d5/docs/arte/direzione.md).
Le immagini sono riferimenti flessibili. Dopo il confronto 07, l’utente ha scelto il doppiatore 03 in stile artigianale.

- Dare ai pannelli acustici uno slot separato dal legno e dalle cornici per poter provare tinte diverse.
- Per la luce soffusa prevedere diffusori schermati con colore e intensità dei LED regolabili indipendentemente
  dal materiale delle pareti. Mantenere separati il rosso ON AIR e la luce calda del leggio.
- Il braccio del microfono deve lasciare libero l'intero schermo dalla posizione di registrazione.

## Criteri (verificabili)
- [x] Ogni modello del primo giro ha il suo script in `Modelli/Stanze/` o `Modelli/Personaggi/`. Lanciato con Blender
  senza finestra, scrive l'FBX; rilanciato, dà lo stesso modello.
- [x] Le misure tornano con `Data/pianta.json`: la porta entra nell'apertura (110 × 220 cm) e una persona è alta circa
  180 cm.
- [x] Nomi, orientamento, origine, slot dei materiali e numero di triangoli come in `CONTRATTI.md`; nella consegna,
  una tabella con i triangoli di ogni modello.
- [ ] Una foto di ogni modello dentro la casa, fatta in Unreal, in `docs/arte/modelli/`.
- [x] Il personaggio di prova, in Unreal (007, 011 e 017, con scheletro originale e movimento della decisione 24):
  - cammina e corre con le animazioni del manichino di UE5, senza ritocchi;
  - apre la bocca con la forma `BoccaAperta`.
  Nella consegna c'è scritto se regge e cosa non va.
- [x] [Inventario](../docs/arte/asset.md): una tabella delle cose prese pronte, con nome, link, licenza, prezzo e cosa coprono.
  - Ogni licenza deve permettere un gioco venduto su Steam; quelle incerte si escludono, non si segnalano.
  - In fondo, una proposta di spesa totale, anche zero, con le alternative gratuite.

## Contratti usati
- `CONTRATTI.md`, voce «Modelli»; misure da `Data/pianta.json`.
- L'importazione in Unreal la fa Claude con il compito 007.

## Domande
- Per l'utente: c'è un budget per gli asset pronti (animazioni, eventuali basi), o tutto gratuito?
- Per Astra: il primo modello pronto, anche grezzo, serve a Claude per provare la strada fino a Unreal (compito 007).
  La porta va benissimo.
  Risposto (Astra) con i due script dell'anta e del telaio su `astra/006-modelli`. Vedi la prova qui sotto.

- Per Claude: per completare la prova del personaggio nel 007, qual è il manichino UE5 usato per le animazioni?
  Serve un riferimento alla gerarchia completa e alle trasformazioni di riposo in scala, disponibile anche
  nella copia Astra. Indicare il percorso o il comando per generarlo localmente, evitando di versionare il modello.

## Consegna

### Prima prova per il 007

Ramo `astra/006-modelli`, dalla decisione 21. Per il primo test basta `SM_Porta`. Il telaio ha un suo script
per restare fermo quando ruota l'anta. Entrambi leggono [la pianta](../Data/pianta.json) tramite
[`Modelli/comune.py`](../Modelli/comune.py). Se cambia uno di questi due file vanno rigenerati entrambi gli FBX.

Con Blender nel PATH, dalla radice della copia di lavoro, eseguire in PowerShell

```powershell
blender -b --python-exit-code 1 --python Modelli/Stanze/SM_Porta.py -- --esporta Saved/Modelli
blender -b --python-exit-code 1 --python Modelli/Stanze/SM_Telaio.py -- --esporta Saved/Modelli
```

Il nome di ogni FBX coincide con quello dello script. I triangoli sono contati dopo la reimportazione in Blender.

| Modello | Triangoli visibili | Collisioni | Slot |
|---|---:|---|---|
| [SM_Porta](../Modelli/Stanze/SM_Porta.py) | 3904 | 1 scatola `UCX_SM_Porta_00`, 12 triangoli | `MI_Legno`, `MI_Metallo` |
| [SM_Telaio](../Modelli/Stanze/SM_Telaio.py) | 1308 | 3 scatole `UCX_SM_Telaio_00` … `02`, 36 triangoli | `MI_Metallo` |

**Montaggio in centimetri, negli assi locali di Blender** (Z in alto, fronte verso −Y).

- Al centro del vano, sul pavimento, mettere l'origine del telaio. Ingombro esterno 110 × 220 cm, profondo 20 cm.
  Conservare le tre collisioni separate per lasciare libero il passaggio.
- Il pannello misura 106 × 219 × 4 cm, come l'anta provvisoria di `Tools/genera_mappa.py`. Per misurarne lo
  spessore usare la collisione. L'ingombro visivo, incluse le due maniglie, è profondo 17,6 cm.
- Posizionare il cardine dell'anta a **(−53, +2, 0)** rispetto al telaio. Il gioco a pavimento di 0,5 cm è già
  nella mesh. Vista dal corridoio, la maniglia è a destra, i tre inserti sono sul davanti. L'anta si apre verso
  la stanza con una rotazione da 0° a +90° intorno a Z. Convertire anche questo spostamento e la rotazione
  negli assi scelti dall'importatore. Nell'apertura di prova togliere il cubo della porta provvisoria.

**Verificato in Blender 5.3.1** con due esportazioni senza finestra per modello. Al rientro dagli FBX coincidono
vertici, facce e indici degli slot. Fronte −Y, Z in alto, 100 cm per unità. Controllate le misure sulle nove
aperture con anta della pianta e il movimento a passi di 1° da chiusa ad aperta, senza contatti con il telaio.

**Nel 007** restano da verificare scala, cardine, collisioni e materiali in Unreal e da scattare le foto nella casa.
L’anta comprende la ferramenta sui due lati, la piastra sul bordo e gli intarsi.

### Modelli in Blender

Nel 006 ci sono **17 modelli statici e un personaggio di prova**. I due della porta sono descritti sopra.
Per generare tutto usare Blender 5.3.1 dalla radice della copia di lavoro. Se Blender non è nel PATH,
sostituire `blender` con il percorso dell'eseguibile.

```powershell
Get-ChildItem Modelli/Stanze/SM_*.py,Modelli/Personaggi/SK_*.py | ForEach-Object {
    & blender -b --factory-startup --python-exit-code 1 --python $_.FullName -- --esporta Saved/Modelli
    if ($LASTEXITCODE -ne 0) { throw "Errore con $($_.Name)" }
}
```

Numero di triangoli della superficie visibile dopo la reimportazione. UCX indica il numero di scatole
separate. Per gli elementi montati su una parete o sulla scrivania mantenere la collisione del supporto.
Per il rullo la presa e la rotazione si riferiscono al centro del foro.

| Script | Triangoli | UCX | Slot nell'ordine dell'FBX |
|---|---:|---:|---|
| [SK_Persona](../Modelli/Personaggi/SK_Persona.py) | 182322 | 0 | `MI_Pelle`, `MI_Labbra`, `MI_Bocca`, `MI_Avorio`, `MI_Capelli`, `MI_Ocra`, `MI_Tela`, `MI_Noce`, `MI_Camoscio`, `MI_Suola`, `MI_Risvolto`, `MI_Toppa`, `MI_Legno` |
| [SM_Computer](../Modelli/Stanze/SM_Computer.py) | 4564 | 0 | `MI_Metallo`, `MI_Schermo`, `MI_Ottone`, `MI_Alluminio` |
| [SM_Divano](../Modelli/Stanze/SM_Divano.py) | 4820 | 4 | `MI_Metallo`, `MI_Ocra` |
| [SM_Lampada](../Modelli/Stanze/SM_Lampada.py) | 984 | 0 | `MI_Metallo`, `MI_Opale`, `MI_LED` |
| [SM_Leggio](../Modelli/Stanze/SM_Leggio.py) | 3828 | 2 | `MI_Metallo`, `MI_Alluminio`, `MI_Ottone`, `MI_Legno`, `MI_Avorio`, `MI_Opale` |
| [SM_Microfono](../Modelli/Stanze/SM_Microfono.py) | 992 | 0 | `MI_Metallo`, `MI_Alluminio`, `MI_Ottone` |
| [SM_OnAir](../Modelli/Stanze/SM_OnAir.py) | 912 | 0 | `MI_Metallo`, `MI_InOnda`, `MI_Avorio` |
| [SM_Pannello](../Modelli/Stanze/SM_Pannello.py) | 968 | 0 | `MI_Metallo`, `MI_Parete`, `MI_LED` |
| [SM_Poltrona](../Modelli/Stanze/SM_Poltrona.py) | 4892 | 4 | `MI_Metallo`, `MI_Petrolio`, `MI_Legno`, `MI_Ottone` |
| [SM_Proiettore](../Modelli/Stanze/SM_Proiettore.py) | 4964 | 3 | `MI_Metallo`, `MI_Petrolio`, `MI_Legno`, `MI_Ottone`, `MI_Schermo` |
| [SM_Rullo](../Modelli/Stanze/SM_Rullo.py) | 996 | 0 | `MI_Alluminio`, `MI_Metallo`, `MI_Ottone` |
| [SM_Schermo](../Modelli/Stanze/SM_Schermo.py) | 2448 | 0 | `MI_Metallo`, `MI_Schermo`, `MI_Ottone` |
| [SM_Scrivania](../Modelli/Stanze/SM_Scrivania.py) | 4340 | 3 | `MI_Legno`, `MI_Metallo`, `MI_LED`, `MI_Ottone` |
| [SM_Sedia](../Modelli/Stanze/SM_Sedia.py) | 4680 | 2 | `MI_Metallo`, `MI_Alluminio`, `MI_Petrolio` |
| [SM_Targhetta](../Modelli/Stanze/SM_Targhetta.py) | 992 | 0 | `MI_Metallo`, `MI_Ottone`, `MI_Avorio` |
| [SM_TV](../Modelli/Stanze/SM_TV.py) | 4240 | 0 | `MI_Avorio`, `MI_Metallo`, `MI_Schermo`, `MI_Ottone`, `MI_Alluminio` |

**Aggiornamento degli statici.** Conservati i nomi degli slot, il loro ordine e il numero delle collisioni
UCX per ciascun modello. Per confrontare i nuovi profili rigenerare tutti e 17 gli FBX.

- **Corridoio.** Cornice e ferramenta della porta, lettere della spia con aperture, targhetta, diffusori
  schermati e rivestimento del pannello. Porta e telaio hanno 2 mm di margine minimo durante l'apertura.
- **Studio.** Tastiera e mouse fanno parte di `SM_Computer`. L’origine resta alla base del monitor.
  L'ingombro arriva a 25,71 cm verso chi scrive e a 10,5 cm dietro. Il terminale completo è conteggiato
  fra gli oggetti grandi. Rivisti anche braccioli, piano di lavoro, mollette e luce del leggio, sospensione
  del microfono e bordi dello schermo.
- **Cinema e ristoro.** Flange traforate della bobina, obiettivo e corpo del proiettore, poltrona avvolgente
  con portabicchieri, trapuntatura del divano e cornice del televisore con comandi e diffusori.

**Prova di montaggio per il 007** in cm, assi locali Blender (X / Y / Z), quote di prova per lo studio.
La pianta specifica solo il corridoio e le aperture.

- Il punto di registrazione è a (0 / 0) con lo sguardo verso +Y. Posare lo schermo a (0 / 303,57 / 95)
  con la superficie video a 300 cm dagli occhi. Il centro dell'immagine è a 165 cm di altezza.
- Posare il leggio a (−22 / 60 / 0), la scrivania a (160 / 55 / 0) e il computer a (160 / 64 / 75).
  Stringere il morsetto al bordo sinistro del piano con l'origine del microfono a (57,1 / 28 / 67,8).
  A 155, 160 e 165 cm dal pavimento il leggio resta sotto il bordo inferiore del video, il filtro e il braccio
  restano a destra. Controllo geometrico sui vertici degli FBX, da ripetere con la camera del gioco.
- Per il rullo, rispetto alla base del proiettore, usare (27,5 / 0 / 119) e +90° su Z.
  Il centro del foro sale a 137 cm. Il foro da 34 mm accoglie il perno da 30 mm.
- Schermo, TV e computer hanno coordinate UV da 0 a 1 per il video 16:9. Lasciare indipendenti i singoli schermi.
  La lente del proiettore usa lo slot scuro come finitura. Sul leggio i due fogli sono in formato A4.
- Nel corridoio posare la plafoniera a 307,75 cm per arrivare al soffitto a 320 cm. Sul pannello da 60 × 100 cm
  regolare separatamente `MI_Parete` e `MI_LED`. L'emissione dei LED, della spia `MI_InOnda` e del diffusore
  caldo `MI_Opale` va impostata in Unreal. I colori dello script sono per Blender.

**Doppiatore 03 in Blender** (15 dicembre). L’utente ha scelto la variante artigianale e autorizzato
il superamento di 20.000 triangoli per questa prova. Il personaggio misura 180,04 cm. Le maniche e il busto
condividono i vertici dello scalfo. Le mani proseguono dal polso fino alle cinque dita. Il cardigan ha collo
a scialle, quattro bottoni di legno, due tasche applicate, trecce sul davanti, sul dorso e sulle maniche.
Prima di applicare i pesi delle ossa lo script assesta la maglia su sezioni di busto e bacino.
Il taglio lascia più spazio davanti e dietro al busto senza allargare le spalle. L'orlo risale sul retro
e il risvolto si abbassa alla gola. Il polsino accompagna l'avambraccio. Le tasche hanno un risvolto interno.
Nel saluto la mano tende il bordo della tasca sinistra. La forma `Tasca` dei fili segue la forma `Saluto`
della mesh tramite un driver. Sezioni più fitte sulle maniche
modellano le pieghe sul lato interno del gomito e sopra il polsino. Le gomitiere seguono la superficie
della manica. Le trecce seguono le stesse sezioni del capo. Il fondo della maglia rientra sotto gli incroci.
Le pieghe di riposo seguono lo scheletro. All’orlo il peso si distribuisce sulle due cosce.

I pantaloni hanno passanti, patta, tasche, toppe cucite e risvolti. Le pieghe si raccolgono dietro
le ginocchia e alla caviglia. Le scarpe hanno tomaia in tela avorio, rinforzi in camoscio sabbia,
bande senape, occhielli e cuciture lungo la suola. La calza sale sotto il risvolto. Il tallone ruota con il
piede, la punta si piega sul metatarso. La posizione delle ginocchia tiene conto della distanza fra le caviglie.

**Aggiornamento per il 007.** Rispetto a `77cbcea` basta rigenerare e reimportare `SK_Persona` con tutte
le forme del viso. È cambiata la disposizione dei vertici. Nomi e gerarchia delle ossa, nomi delle forme
e ordine dei materiali sono invariati. I 17 modelli statici restano identici.

Collo e testa condividono l’anello sotto la mandibola. Le palpebre hanno una piega superiore e un bordo
inferiore che seguono lo sguardo. L’iride ha un contorno scuro. Nel ritratto di Blender il colore interno
è dato dall’attributo `Iride`. I padiglioni hanno il bordo ripiegato e la conca scavata. Il verso delle
ciocche cambia fra tempie, sommità e nuca. Unghie e nocche fanno parte della superficie delle dita.

Le labbra rientrano nella cavità orale. L'arcata superiore prosegue nel palato e la lingua scende con
la mandibola. Rispetto a `279f374` gli incisivi sono più arretrati e il labbro inferiore ha un profilo
più arrotondato. La guancia si raccorda direttamente al sorriso sul lato sinistro del personaggio
(a destra per chi guarda). Rimossa la fossetta separata. In Blender l'attributo `Vermiglio` sfuma il
colore delle labbra agli angoli e il materiale locale `Palato` schiarisce il fondo della bocca.
L'FBX conserva gli slot precedenti.

- L’FBX ha **182.322 triangoli** prima di qualsiasi semplificazione, senza bordi aperti o vertici isolati.
  Comprende le toppe, le cuciture, i bottoni e i lacci. Per il 007 importarlo separatamente e misurare il costo di
  geometria e slot prima di decidere i livelli di dettaglio. Il riferimento da 20.000 resta per gli altri personaggi.
- [Tools/ritratto.py](../Tools/ritratto.py) ricostruisce il file Blender locale a partire dalla stessa mesh.
  I materiali procedurali distinguono la grana fine dalle variazioni di tintura, che seguono i vertici.
  Geometry Nodes dà spessore ai fili della maglia avorio, alle trecce, alle fibre di lana e alle coste
  del velluto. I fili ereditano i pesi dei pannelli sottostanti. Le fibre si rigenerano sempre negli stessi
  punti con il seme 3121. Questi dettagli restano in Blender. Per il 007 valutare il trasferimento
  su mappe di normali e rilievo.
- Nella timeline di `Doppiatore-03.blend`, 1 mostra il saluto a V con la mano opposta in tasca,
  2 la figura a riposo. La forma `Saluto` esiste solo nel file Blender. Per alleggerire la vista si possono
  nascondere `Lana`, `Girocollo` e `Coste`. Con tutti i modificatori attivi il personaggio arriva a
  7.347.080 triangoli in Blender, verificati dopo la riapertura del file in entrambe le pose.
  La posa seduta del vecchio prototipo va ricontrollata con questo cardigan.

**Movimento e controlli**

- [Tools/movimento.py](../Tools/movimento.py) anima la figura a 24 fotogrammi al secondo. Riprodurre
  dal 2 al 74. Il doppiatore flette le ginocchia, ruota il busto, saluta a mano aperta, chiude le dita
  e si rilassa. Le suole restano a terra durante l'intera prova.
- Le 30 ossa delle dita sono in catene di tre per ciascun dito. `_l` e `_r` indicano i lati del personaggio.
  La rotazione locale positiva su X chiude le dita. `grip` regola presa e apertura. Quando si usa la forma
  `Saluto` per la V del fotogramma 1 lasciare neutre le dita della mano destra.
- Il modificatore Cloth di Blender agisce su `Caduta della lana`, una maglia leggera ricavata dai pannelli
  del cardigan. Tiene fermi attacchi e polsini. `Effetto lana` trasferisce al capo e ai fili lo scarto dalla
  posa dello scheletro, fino a 23 mm. Il calcolo dei 73 fotogrammi è salvato nel file Blender. Se cambia
  l'animazione, rendere visibile `Caduta della lana`, liberare la cache di Cloth e ricalcolarla.
  `Corpo sotto la lana` contiene tre volumi chiusi per busto, bacino e braccia, animati con gli stessi
  pesi dei pannelli. Tenerlo attivo durante il ricalcolo. Cloth usa 4 mm di spessore esterno sul corpo
  e 3 mm di distanza sul telo. Dopo la riapertura, il controllo geometrico verifica che le facce del telo
  e del manichino non si intersechino nelle due pose e durante tutta la prova. Il primo fotogramma
  è una posa statica. La verifica riguarda il telo semplificato, non ogni fibra o ogni contatto tra capi.
  L'FBX non porta in Unreal la simulazione, la sequenza di prova o i fili.

Con Blender 5.3.1, dalla radice del progetto, per il file locale e le viste in `Saved/ProveAstra/`

```powershell
blender -b --factory-startup -t 2 --python-exit-code 1 --python Tools/ritratto.py -- --foto Saluto
blender -b --factory-startup -t 2 --python-exit-code 1 --python Tools/movimento.py
# Dopo aver esportato SK_Persona.fbx in Saved/Modelli
blender -b --factory-startup -t 2 --python-exit-code 1 --python Tools/verifica_volto.py
foreach ($vista in "Viste", "Volto", "Profilo", "Nuca", "Cardigan", "Pantaloni", "Scarpe") {
    blender -b --factory-startup -t 2 --python-exit-code 1 --python Tools/ritratto.py -- --apri --foto $vista
}
```

**Forme del viso per il 007**

- `BoccaAperta` muove 653 vertici, comprese mandibola, gola, labbra e lingua. È l'unico canale da pilotare con la voce.
- `OcchiChiusi` muove 1.108 vertici. Le palpebre scorrono davanti alle iridi, che rimangono ferme.
  È facoltativa e indipendente. Il valore 0 lascia le palpebre
  nella posizione di riposo della tavola 03, il valore 1 le chiude.
- Entrambe le forme partono da 0 e si riferiscono a `Basis`. Verificati i due insiemi disgiunti di vertici
  e 15 combinazioni dopo l'esportazione e la reimportazione. Tre aperture della bocca (0, 0,5 e 1)
  per cinque posizioni delle palpebre (dallo 0 al 100% a passi del 25%).

**Altre forme facciali**

L'FBX contiene in tutto 32 forme. Sono disponibili sopracciglia, palpebre indipendenti, sguardo, naso,
guance, zigomi, sorriso, tristezza, labbra, mandibola e visemi. I canali `_L` e `_R` seguono i lati
anatomici. Usare `OcchiChiusi` oppure `OcchioChiuso_L` e `OcchioChiuso_R` separatamente.
Sfumare a zero lo sguardo verticale e l'apertura degli occhi durante la chiusura. Per parlare si può usare
`BoccaAperta` per A e sfumare verso `VisemaE`, `VisemaI`, `VisemaO`, `VisemaU`, `VisemaFV` e `VisemaMBP`.
Mantenere la somma dei sette pesi entro 1. Per il parlato l'utente preferisce l'articolazione per suoni.
La prova in Blender usa chiavi manuali. Nel 007 il volume della voce pilota ancora solo `BoccaAperta`.

[Il controllo del viso](../Tools/verifica_volto.py) cerca incroci tra triangoli della superficie di testa
e collo e fra quella superficie e la lingua sull'FBX reimportato. Le 234 configurazioni comprendono
il riposo, 32 canali a quattro intensità, 42 coppie di suono ed espressione e 63 passaggi tra suoni.
Per `VisemaMBP` a pieno peso verifica anche la chiusura dei margini centrali entro 0,15 mm.
Per il confronto visivo, `--foto Profilo` mostra la bocca aperta con gli occhi chiusi da quattro angoli,
`--foto Volto` mostra il viso a riposo.

Sulle mani isolate controllate 49 pose per ognuno dei tre casi, con conservazione del volume, pesi
lineari e suddivisione della superficie. Il comando con `Tools/movimento.py` riapre il file locale,
controlla la gerarchia delle dita, le forme, la cache, l'appoggio e l'assestamento della lana.

**Resta da provare in Unreal**

Lo scheletro di 56 ossa è provvisorio. Per ora provare l'importazione del personaggio separatamente
dal manichino del gioco. Restano da verificare gerarchia, posa di riposo, deformazione di spalle, polsi e bacino
durante camminata e corsa e apertura della bocca guidata dalla voce. La decisione 21 richiede questa prova
prima di estendere il lavoro agli altri personaggi.

**Controlli.** Due esportazioni e due reimportazioni per ognuno dei 18 modelli. Confrontati vertici,
facce, slot, assi e unità. Controllati anche UV video, pesi delle ossa e forma della bocca. Nessun triangolo
di area nulla. Gli oggetti piccoli restano sotto 1.000 triangoli, quelli grandi sotto 5.000 e il doppiatore
03 supera la quota iniziale con l’autorizzazione dell’utente. Le immagini di Blender sono anteprime locali.
Restano aperti il collaudo del 007 in Unreal, le foto nella casa e la tabella degli asset pronti. Nessun acquisto.

### Verifica del 18 dicembre 2026

Il [007](007-modelli-in-unreal.md) e il [017](017-movimento-03.md) documentano
le prove del personaggio, la bocca e le deroghe alla prima richiesta. Le tabelle sopra
descrivono il primo giro. Per le revisioni successive valgono i conteggi del
[014](014-studio.md) e dei relativi compiti. La [ricognizione](../docs/arte/asset.md)
propone zero euro di acquisti per M1. La scelta del budget resta dell'utente.

La [galleria locale](../docs/arte/modelli/index.html) mostra le versioni attuali
in Unreal. La priorità dell'utente è passata alle revisioni 042–055. Plafoniera,
targa e TV del primo prototipo hanno lasciato il posto ai modelli delle ali e del
ristoro. Le immagini restano in `Saved` e vengono richiamate dalla galleria,
senza caricare nuovi binari su Git LFS.
