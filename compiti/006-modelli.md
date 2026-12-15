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
- [ ] Nomi, orientamento, origine, slot dei materiali e numero di triangoli come in `CONTRATTI.md`; nella consegna,
  una tabella con i triangoli di ogni modello.
- [ ] Una foto di ogni modello dentro la casa, fatta in Unreal, in `docs/arte/modelli/`.
- [ ] Il personaggio di prova, in Unreal:
  - cammina e corre con le animazioni del manichino di UE5, senza ritocchi;
  - apre la bocca con la forma `BoccaAperta`.
  Nella consegna c'è scritto se regge e cosa non va.
- [ ] `docs/arte/asset.md`: una tabella delle cose prese pronte, con nome, link, licenza, prezzo e cosa coprono.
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
| [SM_Porta](../Modelli/Stanze/SM_Porta.py) | 440 | 1 scatola `UCX_SM_Porta_00`, 12 triangoli | `MI_Legno`, `MI_Metallo` |
| [SM_Telaio](../Modelli/Stanze/SM_Telaio.py) | 132 | 3 scatole `UCX_SM_Telaio_00` … `02`, 36 triangoli | `MI_Metallo` |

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
La vista 10 potrà ancora servire per rifinire l'anta.

### Primo giro di modelli in Blender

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
| [SK_Persona](../Modelli/Personaggi/SK_Persona.py) | 145556 | 0 | `MI_Pelle`, `MI_Labbra`, `MI_Bocca`, `MI_Avorio`, `MI_Capelli`, `MI_Ocra`, `MI_Tela`, `MI_Noce`, `MI_Camoscio`, `MI_Suola`, `MI_Risvolto`, `MI_Toppa`, `MI_Legno` |
| [SM_Computer](../Modelli/Stanze/SM_Computer.py) | 844 | 0 | `MI_Metallo`, `MI_Schermo`, `MI_Ottone`, `MI_Alluminio` |
| [SM_Divano](../Modelli/Stanze/SM_Divano.py) | 2884 | 4 | `MI_Metallo`, `MI_Ocra` |
| [SM_Lampada](../Modelli/Stanze/SM_Lampada.py) | 920 | 0 | `MI_Metallo`, `MI_Opale`, `MI_LED` |
| [SM_Leggio](../Modelli/Stanze/SM_Leggio.py) | 1488 | 2 | `MI_Metallo`, `MI_Alluminio`, `MI_Ottone`, `MI_Legno`, `MI_Avorio`, `MI_Opale` |
| [SM_Microfono](../Modelli/Stanze/SM_Microfono.py) | 960 | 0 | `MI_Metallo`, `MI_Alluminio`, `MI_Ottone` |
| [SM_OnAir](../Modelli/Stanze/SM_OnAir.py) | 640 | 0 | `MI_Metallo`, `MI_InOnda`, `MI_Avorio` |
| [SM_Pannello](../Modelli/Stanze/SM_Pannello.py) | 320 | 0 | `MI_Metallo`, `MI_Parete`, `MI_LED` |
| [SM_Poltrona](../Modelli/Stanze/SM_Poltrona.py) | 2884 | 4 | `MI_Metallo`, `MI_Petrolio`, `MI_Legno`, `MI_Ottone` |
| [SM_Proiettore](../Modelli/Stanze/SM_Proiettore.py) | 3476 | 3 | `MI_Metallo`, `MI_Petrolio`, `MI_Legno`, `MI_Ottone`, `MI_Schermo` |
| [SM_Rullo](../Modelli/Stanze/SM_Rullo.py) | 948 | 0 | `MI_Alluminio`, `MI_Metallo`, `MI_Ottone` |
| [SM_Schermo](../Modelli/Stanze/SM_Schermo.py) | 388 | 0 | `MI_Metallo`, `MI_Schermo`, `MI_Ottone` |
| [SM_Scrivania](../Modelli/Stanze/SM_Scrivania.py) | 1668 | 3 | `MI_Legno`, `MI_Metallo`, `MI_LED`, `MI_Ottone` |
| [SM_Sedia](../Modelli/Stanze/SM_Sedia.py) | 2800 | 2 | `MI_Metallo`, `MI_Alluminio`, `MI_Petrolio` |
| [SM_Targhetta](../Modelli/Stanze/SM_Targhetta.py) | 492 | 0 | `MI_Metallo`, `MI_Ottone`, `MI_Avorio` |
| [SM_TV](../Modelli/Stanze/SM_TV.py) | 880 | 0 | `MI_Avorio`, `MI_Metallo`, `MI_Schermo`, `MI_Ottone`, `MI_Alluminio` |

**Prova di montaggio per il 007** in cm, assi locali Blender (X / Y / Z), quote di prova per lo studio.
La pianta specifica solo il corridoio e le aperture.

- Il punto di registrazione è a (0 / 0) con lo sguardo verso +Y. Posare lo schermo a (0 / 303,625 / 95)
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
Nella seconda prova lo scalfo segue la pendenza della spalla. Sezioni più fitte sulle maniche
modellano le pieghe sul lato interno del gomito e sopra il polsino. Le gomitiere seguono la superficie
della manica. Sono pieghe della forma di riposo che si muovono con lo scheletro, senza simulazione
del tessuto durante il gioco.

I pantaloni hanno passanti, patta, tasche, toppe cucite e risvolti. Le pieghe si raccolgono dietro
le ginocchia e alla caviglia. Le scarpe hanno tomaia in tela avorio, rinforzi in camoscio sabbia,
bande senape, occhielli e cuciture lungo la suola.

- L’FBX ha **145.556 triangoli** prima di qualsiasi semplificazione, senza bordi aperti o vertici isolati.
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
  6.540.020 triangoli in Blender, verificati dopo la riapertura del file in entrambe le pose.
  La posa seduta del vecchio prototipo va ricontrollata con questo cardigan.

Con Blender 5.3.1, dalla radice del progetto, per il file locale e le viste in `Saved/ProveAstra/`

```powershell
blender -b --factory-startup -t 2 --python-exit-code 1 --python Tools/ritratto.py -- --foto Saluto
foreach ($vista in "Viste", "Cardigan", "Pantaloni", "Scarpe") {
    blender -b --factory-startup -t 2 --python-exit-code 1 --python Tools/ritratto.py -- --apri --foto $vista
}
```

**Forme del viso per il 007**

- `BoccaAperta` muove 195 vertici, comprese mandibola e labbra. È l'unico canale da pilotare con la voce.
- `OcchiChiusi` muove 464 vertici. Le palpebre scorrono davanti alle iridi, che rimangono ferme.
  È facoltativa e indipendente. Il valore 0 lascia le palpebre
  nella posizione di riposo della tavola 03, il valore 1 le chiude.
- Entrambe le forme partono da 0 e si riferiscono a `Basis`. Verificati i due insiemi disgiunti di vertici
  e 15 combinazioni dopo l'esportazione e la reimportazione. Tre aperture della bocca (0, 0,5 e 1)
  per cinque posizioni delle palpebre (dallo 0 al 100% a passi del 25%).

**Resta da provare in Unreal**

Lo scheletro ridotto di 26 ossa è provvisorio. Per ora provare l'importazione del personaggio separatamente
dal manichino del gioco. Restano da verificare gerarchia, posa di riposo, deformazione di spalle, polsi e bacino
durante camminata e corsa e apertura della bocca guidata dalla voce. La decisione 21 richiede questa prova
prima di estendere il lavoro agli altri personaggi.

**Controlli.** Due esportazioni e due reimportazioni per ognuno dei 18 modelli. Confrontati vertici,
facce, slot, assi e unità. Controllati anche UV video, pesi delle ossa e forma della bocca. Nessun triangolo
di area nulla. Gli oggetti piccoli restano sotto 1.000 triangoli, quelli grandi sotto 5.000 e il doppiatore
03 supera la quota iniziale con l’autorizzazione dell’utente. Le immagini di Blender sono anteprime locali.
Restano aperti il collaudo del 007 in Unreal, le foto nella casa e la tabella degli asset pronti. Nessun acquisto.
