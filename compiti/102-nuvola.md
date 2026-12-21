# 102 · Nuvola luminosa centrale

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/102-nuvola`

## Domande

Nessuna aperta.

## Perimetro

[Inventario 20](../docs/arte/inventario-ingresso.md). 21 unici e 23 istanze, 13 arredi e 8 strutture. Per la coppia richiesta la sottosessione di Astra segue solo `SM_NuvolaIngresso`. Leggere AGENTS e i documenti iniziali in ordine. Usare il browser integrato per osservare foto reali d’insieme e di dettaglio. Scrivere il brief in `docs/arte/102-nuvola.md` prima di modellare. Verificare su sorgente e FBX tutti i raccordi, il retro, le doghe, i diffusori, la ferramenta e i supporti. Curare l’innesto al soffitto a 316,1 cm e l’intervallo con le isole delle quinte in posa. Conservare posizione del perno e materiali previsti da VoxFoyer. Non modificare altri modelli.

Scene separate tramite Blender MCP interattivo, conservare tutte le altre e ripristinare scena e percorsi in finally. Se il trasporto integrato è chiuso si può inizializzare il medesimo server Blender MCP locale tramite il client Python MCP da una copia adattata in Saved/102 di Saved/099/client_blender.py. Nessun Blender da riga di comando. Conservare script in `Modelli/Ingresso`, rapporti di verifica, FBX reimportato, .blend e render Cycles numerati (insieme, retro, particolari leggibili su telefono) in `Saved/102`. Riesaminare le immagini e correggere i difetti. Conservare in `Saved/102/set.json` l’elenco delle scene, seconda la scena dell’FBX per la verifica di insieme, e in `Saved/102/didascalie.json` le coppie percorso senza estensione e didascalia come in 100. Documentare esiti e percorsi qui e nel brief. Nessuna integrazione UE. La sessione principale gestisce i rami, i commit, STATO, galleria e inventario e farà la posa con il seminato. Coordinamento solo nei file del progetto.

## Riscontro in Blender

[Brief e riferimenti](../docs/arte/102-nuvola.md) · [modello](../Modelli/Ingresso/SM_NuvolaIngresso.py) · [controlli](../Modelli/Ingresso/controllo_nuvola.py) · [studio](../Modelli/Ingresso/nuvola_blender.py)

Origine locale in metri (0,38 m, 0 m, 3,15 m) rispetto al centro del seminato, rotazione nulla, scala unitaria. I nove ancoraggi chiudono sul soffitto a 316,1 cm e le quattro isole hanno 20,5 cm di gioco. Le 583 impronte delle 564 parti e i 38 appoggi delle doghe rispettano le sedi anche sull’FBX reimportato.

Corrette le UV delle 19 doghe dopo aver notato uno stacco nella vena sulla curva. Una sola coppia UV per ciascuno dei 4 560 vertici del legno. La nuova esportazione ha 138 679 combinazioni vertice, materiale e UV corrispondenti, con ingombri e appoggi invariati. `set.json` punta alle due scene definitive. Anche i riferimenti già aperti hanno ricevuto la correzione UV. La posa resta valida.

## Consegna della voce 20

Completata in Blender MCP. Nella cartella locale `Saved/102/` ci sono `Nuvola.blend`, `SM_NuvolaIngresso.fbx`, `set.json`, `esportazione.json`, i rapporti per corpo e per sede, `didascalie.json` e 15 render Cycles del rientro FBX. Ho ripreso le viste del legno dopo la correzione e verificato anche le immagini a 400 pixel di larghezza. La vista 07 documenta la boccola dal piano del giunto, la 10 le coste e la 13 il retro traforato. Le scene precedenti sono conservate. La scena attiva è di nuovo `079 · Palma Elegans`. Nessun avvio di Unreal o del gioco.

## Consegna della coppia

Ramo locale `astra/102-nuvola` da `b88dc0f`. La [prova di posa](../Modelli/Ingresso/onda_foyer.py) usa una copia della sala arredata del compito 100. Comprende i due FBX più recenti, la coppia di ante e gli altri modelli già verificati. Le 21 istanze presenti corrispondono a 20 modelli unici. I 39 confronti di pavimento e nuvola con la sala hanno dato lo stesso esito prima e dopo l’esportazione. Nessuna interferenza. Rimangono 296,4149 cm fra il colmo dell’ottone nel salone e il punto più basso della nuvola.

`Saved/102/Onda.blend` conserva la posa, `Saved/102/onda.json` i risultati. Le viste 16–21 coprono ingresso, ritorno, base del tavolino, soffitto, curva verso il ristoro e distacco laterale. La galleria autonoma `Saved/101/Pavimento-e-nuvola.html` riunisce 35 render Cycles. Le due istanze della plafoniera quadrata del bivio restano escluse. [Inventario](../docs/arte/inventario-ingresso.md) a 20 su 21. Nessuna integrazione UE o prova in gioco.
