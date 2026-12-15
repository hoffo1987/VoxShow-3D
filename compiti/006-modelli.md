# 006 Modelli: stanze, oggetti, personaggi

Di: Astra · Stato: da fare · Tappa: M0–M1
Brief: «Personaggi», «Rischi» punto 4; decisione 21 (da confermare)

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

## Consegna
