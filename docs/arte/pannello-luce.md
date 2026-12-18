# Il regolatore di studio

## Brief

Un oggetto che potrebbe stare sul banco del fonico. Anche guardandolo dal leggio devono distinguersi il disco, la tinta e le tacche accese. Da vicino sono visibili le lavorazioni del tornio, il bordo dei tasti e la venatura del legno. Il riflesso radente dell'ottone accompagna lo spostamento dell'indice.

La cassa si monta sul feltro alla sinistra del numero della stanza 01, sul lato opposto nelle sale 05–08. L'asse di lettura guarda sempre +X. Il centro della piastra è a 145 cm dal pavimento e quello della manopola a 144,5 cm. La cornice larga 26,8 cm lascia 3,1 cm prima della nicchia larga 112 cm.

## Riferimenti reali

- [Buster + Punch, dimmer Cross in ottone](https://uk.busterandpunch.com/products/1-dimmer-120w-cross). La presa ha due ordini di tagli incrociati e gole fresate alle estremità. I rombi della nostra ghiera sono costruiti in geometria e riflettono la luce anche dalla porta.
- [Ruark R1S, scheda fotografica](https://www.ruarkaudio.com/user-guides/Ruark-R1S-specifications.pdf). Il noce scalda il bordo della cassa. Il raccordo esterno è più largo di quello del quadro fumé, con un sottile profilo metallico fra le superfici.
- [Basalte, tastiera Fibonacci](https://www.basalte.be/assets/front/pdfs/products/basalte-brochure-basalte-switches-sockets-etc-1.pdf#page=9). Ogni comando ha una cornice e una legenda leggibile con poca luce. La lettera del tasto è separata dal nome della funzione.
- [Lutron Sunnata](https://support.lutron.com/us/en/product/homeworks/article/dimmers-and-keypads/app-note-734-sunnata-dimmer-mylevel-personalization) e [Philips Hue](https://www.philips-hue.com/en-au/support/release-notes/android). Sullo schermo si agisce direttamente sul livello e sulla ruota. Lo stesso profilo petrolio e ottone, la scala, l'indicatore e le cinque barre collegano le due viste.

## Modello e resa

Il corpo incorpora retro di servizio, contatti, guarnizioni, presa, fessure, fissaggi, bordo di noce a vena verticale, lamiera smaltata, schermo, due tasti e diffusore a dieci finestre. La manopola separata ha un mozzo cilindrico, uno zigrino incrociato, due spallamenti, il piatto centrale, la lente e l'indice. L'angolo va da −135° a +135° a passi di 30°. Lo spostamento segue la stessa dissolvenza delle luci in 420 ms. Le scritte e la percentuale sono indipendenti dalla rotazione.

I due FBX condividono asse, unità e materiali con gli arredi. Il centro del perno è il riferimento di `SM_ManopolaLuce`. Si monta mezzo centimetro sotto il riferimento di `SM_PannelloLuce`. In Unreal il materiale attivo sostituisce soltanto `MI_LuceNicchia` sul corpo e sulla ghiera. Il display, le legende e la lunghezza della barra sono gestiti da `FVoxStudioLighting`. La mira ha lo stesso margine del 073. Le collisioni dei due modelli restano disattivate in partita.

## Criteri di accettazione

1. Parti chiuse, volumi positivi, nessuna autointersezione interna al singolo pezzo e nessun triangolo UV collassato. Una UCX per FBX.
2. La tacca principale e il bordo dell'indice coincidono a ogni passo. Le cifre restano in orizzontale. A 10% il display e la legenda si vedono ancora.
3. Il quadro a schermo mantiene la vista sulla stanza. Colore e intensità rispondono in anteprima. Annulla riprende l'ultimo stato ricevuto. La conferma manda insieme i due valori, conservando quello dell'altro giocatore se il relativo comando è rimasto fermo.
4. Si confrontano inquadratura frontale, vista di tre quarti, macro di zigrino, scala e pulsanti e vista posteriore. In gioco si controllano la sala 01 e la 05, con la stessa lettura dei tasti.
