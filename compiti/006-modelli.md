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

Seguire le [indicazioni di direzione artistica](https://github.com/hoffo1987/VoxShow-3D/blob/14f9b1b56d32ddb41e534bddff81833da108760e/docs/arte/direzione.md).
Le immagini sono riferimenti flessibili. Il personaggio della prima tavola rimane esplorativo.

- Dare ai pannelli acustici uno slot separato dal legno e dalle cornici per poter provare tinte diverse.
- Per la luce soffusa prevedere diffusori schermati con colore e intensità dei LED regolabili indipendentemente
  dal materiale delle pareti. Mantenere separati il rosso ON AIR e la luce calda del leggio.
- Il braccio del microfono deve lasciare libero l'intero schermo dalla posizione di registrazione.

## Criteri (verificabili)
- [ ] Ogni modello del primo giro ha il suo script in `Modelli/Stanze/` o `Modelli/Personaggi/`. Lanciato con Blender
  senza finestra, scrive l'FBX; rilanciato, dà lo stesso modello.
- [ ] Le misure tornano con `Data/pianta.json`: la porta entra nell'apertura (110 × 220 cm) e una persona è alta circa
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
La forma e le finiture sono provvisorie in attesa della vista 10 della porta. Restano aperti gli altri modelli,
il personaggio di prova e la tabella degli asset pronti.
