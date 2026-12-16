# 020 Leggio e voltapagina

Di: Astra · Stato: integrato in `main` · Tappa: M1

## Cosa

Regolare altezza e inclinazione dalla postazione. Seguire le battute con lo sguardo
mentre i fogli ruotano, tenendo separati gli altri comandi.

## Criteri

- [x] Rotella sul tubo per la quota e Z/X per l'inclinazione.
- [x] F sulla carta cambia scena. La stampa resta sul foglio fino al termine del movimento.
- [x] Collisioni, estremi e Backspace verificati in gioco.
- [x] Riprese nei due profili e controlli automatici.

## Contratti usati

Generazione 006 e 007. Stanza 014 e braccio 019. Uso esclusivo nella prova locale.

## Domande

Nessuna.

## Consegna

### Integrazione con `main`

Per il 027 il leggio espone `SetLines` e `BeginTurn`. Entrambi ricevono una pagina
come vista di testi. In caso di righe in eccesso o giro in corso rifiutano il comando.
I posti liberi vengono svuotati. Il testo si trasferisce dal foglio sottostante a quello
superiore a metà del movimento. Le due scene e il tasto F appartengono alla demo.
La prova automatica gira tre pagine e interrompe un giro con il ripristino.

### Prova sul ramo di sviluppo

Ramo `astra/020-leggio`.

Quattro mesh con l'origine nel piede, perno del piano a 113,9 cm dal pavimento.
Le pagine hanno un bordo in rilievo, due pinze e un asse a 12,4 cm dal centro verso la lampada.
L'altezza cambia da −9 a +12 cm rispetto al riposo. Il piano si inclina fra 32° e 56°.
Le due facciate ruotano insieme a 108° e tornano in battuta in 0,95 s.
A metà giro, quando il lettore vede il retro della carta, cambia la stampa sulla coppia mobile.
La stampa di riserva si vede oltre i 2,5° di apertura. Dall'alto si può cogliere il cambio.
Il foglio si comporta come un cartoncino rigido e non si piega.

Blender e Unreal hanno esportato e importato 5.420 triangoli per il piede,
2.460 per lo stelo, 19.736 per il piano e 9.148 per i fogli. Verificati 4, 2, 7 e 2
volumi di collisione. La ripresa a passo fisso comprende 87 fotogrammi a 1920 × 1080
e tre fotografie per profilo. Nella stessa vista della foto 5 del 014 si distinguono
le cerniere, i filetti di pagina, i bordi ripiegati e il segnariga libero a sinistra.

Il controllo di posizione verifica i centri e gli estremi delle 13 righe della copia
mobile e di quella sul piano, proiettandoli di 1 mm lungo la normale. Lo scarto
rispetto alla superficie deve restare sotto 0,1 mm a ogni fotogramma. A 42°, ai fermi,
all'apertura massima e dopo Backspace il registro nei due profili riporta 0,00000 cm
di scarto alla precisione stampata. Verificati anche ritorno alla prima scena,
blocco del doppio comando e ripristino durante il movimento. L'ombra sotto la
carta alzata mostra una grana fine nelle immagini ferme del profilo alto.

Build Development di editor e gioco riuscite. Superati 27 test VoxShow e 64 controlli
della pianta. Restano le 14 righe «Condition failed» all'avvio dei test, già note nel 014.
