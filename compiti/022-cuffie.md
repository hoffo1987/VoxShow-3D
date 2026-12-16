# 022 Cuffie con cavo staccabile

Di: Astra · Stato: integrato in `main` · Tappa: M1

## Cosa

Rifinire le cuffie da 320 g. Flettere l'archetto seguendo le sollecitazioni
e mantenere liberi gli spazi tra i due padiglioni durante la presa e il lancio.

## Criteri

- [x] Pieghe della pelle, cucitura e presa da 3,5 mm.
- [x] Cavo removibile e presa del padiglione solidale all'archetto.
- [x] Presa e lancio da scollegate, appoggio di taglio e ripristino.
- [x] Controlli nei due profili.

## Contratti usati

Modelli e importazione 006 e 007. Oggetti mobili e Chaos del 014, braccio 019 e leggio 020.

## Domande

Nessuna.

## Consegna

### Integrazione con `main`

L'archetto attiva la deformazione sulla GPU alla presa o all'urto.
Dopo il rilascio, spegne il World Position Offset quando la velocità della molla
e le aperture corrente e precedente sono tutte nulle. Il riordino spegne subito
l'effetto. I materiali con suffisso `_Cuffie` restano specifici dell'oggetto.

### Prova sul ramo di sviluppo

Ramo `astra/022-cuffie`.

Sette slot, tre collisioni e nessuna modifica alle finiture comuni.
La molla smorzata sposta le coppe e il punto di innesto. Il materiale usa
l'apertura corrente e la precedente per il calcolo del movimento.
La parte elastica è visiva. I tre volumi Chaos conservano la forma di riposo.

La mesh ha 65.530 triangoli, sette istanze assegnate, tre collisioni e il modello
di riserva completo. La fascia e le due imbottiture hanno coordinate UV proprie.
Lo spostamento dei padiglioni è limitato a −3,5 / +5,5 mm per lato. Il materiale
sposta le forcelle insieme alle coppe. Il cavo usa trenta segmenti sotto gravità
e due connettori torniti, con presa da 3,5 mm sul padiglione destro e adattatore
da 6,35 mm sul rack o sull'asta. La connessione è possibile entro 100 cm
e si apre oltre 130 cm o al momento del lancio.

Il controllo con `-FilmCuffie` percorre presa, sgancio, rotazione, carica, lancio,
riordino, appoggio di taglio, connessione all'asta e sgancio per trazione.
Nei due profili sono stati controllati i centri dei jack e gli anelli del cavo
entro 0,2 mm, con misura sulle sezioni della mesh. Nella ripresa ad alta qualità il
filo misura 147,74 cm al fotogramma 25. Al 50 la semiapertura è cresciuta di
3,7 mm e a riposo torna a zero. La prova salva 105 fotogrammi a 30 fps e due
fotografie per profilo.

Il filo aggira i padiglioni, il supporto in uso e il pavimento con ingombri semplificati.
Le sue anse possono attraversarsi e attraversare altri arredi. Il cavo non esercita
forza sul corpo rigido e il collegamento non modifica la prova audio.

Build Development di editor e gioco riuscite. Superati 27 test VoxShow e 64 controlli
della pianta. Restano le 14 righe «Condition failed» all'avvio dei test, già note nel 014.

Giro completo dopo i compiti 018, 019, 020 e 022, con 53 foto per profilo
e 19 corpi mobili. Superati entrambi i percorsi, inclusi voce, banco, regia,
seduta, tenda, cuscini e foglie. Nessun errore nei due registri della demo.
Per il confronto dell'asta in alta qualità la foto 19 di fcb63ad inquadra il
pavimento. Usata la stessa vista del 014 da dc97c4a. Le altre foto iniziali
della galleria restano quelle archiviate all'avvio del lavoro.
