# 010 La take: registrare una battuta a 48 kHz

Di: Claude · Stato: in corso · Tappa: M1
Brief: «La serata», punto 5; «La stanza di doppiaggio» (ON AIR, analisi dell'attacco); «Voce e audio» («Un microfono,
due flussi»); decisione 22 (il VOIP arriva a 24 kHz, la take passa da un'altra strada)

## Cosa
Chi doppia registra la sua battuta nella stanza, come in VoxShow 2D (`src/renderer/app.js`, `recStart` e `recStop`;
`mic.js`; `analysis.js`, 0.9.6):
1. va ON AIR e aspetta che la sua stanza sia in silenzio (`UVoxVoiceSubsystem::IsQuietForTake`, compito 004);
2. la scena riparte un secondo prima della battuta (pre-roll) sullo schermo della stanza, senza la sua voce originale
   (le battute di chi doppia sono mute, compito 009);
3. il microfono registra a 48 kHz, fuori dalla chat vocale;
4. la registrazione si ferma da sola alla fine dell'originale più mezzo secondo (`REC_TAIL`), o prima, quando lo
   dice chi doppia;
5. la take si rifinisce come in 2D:
   - il pre-roll fino a 0,35 s prima della battuta si azzera (clic del tasto, respiri);
   - si tolgono i silenzi a inizio e fine, con le dissolvenze di 8 ms;
   - l'attacco della voce va dove attacca l'originale: stesso rilevatore (`voiceStart`), correzione fino a 0,75 s;
   - la take non supera la fine dell'originale più 0,25 s;
   - il picco si porta verso -1 dBFS, senza alzare più di 3 volte;
   - «Troppo forte» o «Troppo basso» se il microfono satura o è troppo piano;
6. la take si salva in WAV a 48 kHz e si può rifare: quella nuova prende il posto della vecchia.

Mandare la take all'host, i filtri voce, la riduzione del rumore e la loudness restano fuori (compito del rullo e M2).
Anche i comandi nella stanza (il leggio, il computer) vengono con il compito della stanza: qui c'è un comando di
console.

## Criteri (verificabili)
- [ ] Il rilevatore dell'attacco in C++ dà gli stessi tempi di `analysis.js` sui cinque segnali di
  `test/onset-check.mjs` di VoxShow 2D (al fotogramma da 10 ms).
- [ ] La rifinitura, su voci sintetiche: un silenzio non dà una take; una voce in ritardo di 0,3 s finisce sull'attacco
  dell'originale; una voce in ritardo di 1 s si sposta di 0,75 s; la take non supera l'originale più 0,25 s.
- [ ] Nel gioco, con un microfono finto che ridice la battuta originale in ritardo, la take finisce entro 20 ms
  dall'attacco dell'originale, è un WAV a 48 kHz e il ritardo misurato è quello vero (±30 ms). Con ON AIR acceso
  durante la registrazione e spento dopo.
- [ ] Con il microfono vero, il comando registra una battuta da un pack vero e la take si riascolta nella scena.
- [ ] Test automatici, `Tools/take.ps1` per la prova nel gioco.

## Contratti usati
- Pack (008), scena e schermo (009), ON AIR e silenzio per la take (004). Nuova voce «Take» in `CONTRATTI.md`.

## Domande
- Nessuna per ora.

## Consegna
