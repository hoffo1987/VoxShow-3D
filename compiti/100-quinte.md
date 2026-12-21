# 100 · Boiserie, pareti e isole laterali

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/100-quinte`

## Domande

Nessuna aperta.

## Perimetro

[Inventario 18](../docs/arte/inventario-ingresso.md). 21 unici e 23 istanze, 13 arredi e 8 strutture. Per la coppia richiesta la sottosessione di Astra segue solo `SM_Quinte`. Leggere AGENTS e documenti iniziali in ordine. Usare il browser integrato per osservare foto reali d’insieme e di dettaglio, prima di modellare scrivere il brief in `docs/arte/100-quinte.md`. Coprire tutte le pareti e i rilievi, le due applique, le quattro isole con i relativi supporti, i montanti del bivio e la luce del marchio. Verificare anche la posa con le quote effettive della mappa, gli arredi, le decorazioni, i soffitti e i raccordi. L’imbotte resta entro ±268,5 cm rispetto all’asse, ±16 cm in profondità e Z 0–273 cm. I pannelli e i filetti di VoxFoyer rimangono in posizione. Non intervenire sui modelli precedenti.

Conservare le scene esistenti, operare in scene isolate tramite Blender MCP interattivo, ripristinare ogni volta scena e percorsi in finally, materiali privati. Salvare script in `Modelli/Ingresso`, rapporti di verifica, FBX reimportato, .blend e render Cycles numerati (insieme, retro, particolari leggibili su telefono) in `Saved/100`. Riesaminare le immagini e correggere i difetti. Conservare in `Saved/100/set.json` l’elenco delle scene, seconda la scena dell’FBX per la verifica di insieme, e in `Saved/100/didascalie.json` le coppie percorso senza estensione e didascalia come in 098. Documentare esiti e percorsi qui e nel brief. Nessuna integrazione UE. La sessione principale gestisce i rami, i commit, STATO, galleria e inventario e farà una posa con l’imbotte. Coordinamento solo nei file del progetto.

## Riscontro in Blender

[Brief e riferimenti](../docs/arte/100-quinte.md) · [modello](../Modelli/Ingresso/SM_Quinte.py) · [controlli](../Modelli/Ingresso/controllo_quinte.py) · [studio](../Modelli/Ingresso/quinte_blender.py)

Il modello e l’FBX reimportato sono pronti per la posa in `Saved/100/set.json`. Mantengono l’origine del seminato a X −784 cm e la scala unitaria. Tutte le 1.549 parti si collegano alle 49 battute su pareti e soffitti. Superati i controlli su 1.530 impronte, 89 ingombri fissi e 17 istanze delle voci 1–16. Corrette le quattro prese delle applique e le due testate delle boiserie ai lati del portone. Le 16 staffe delle quattro isole hanno altezze adatte alla rispettiva distanza dal controsoffitto.

Le scene `100 · Quinte.002` e `100 · Ritorno FBX` si trovano in `Saved/100/Quinte.blend`. La cartella contiene anche `SM_Quinte.fbx`, `esportazione.json`, rapporti delle impronte e degli ingombri e `didascalie.json`. Completate e riviste le sedici viste Cycles sull’FBX. Rifatte 08, 13 e 14 per togliere il taglio diagonale della luce di studio. Per la galleria consiglio 03, 04, 07, 08, 10 e 11 oltre alle due viste generali e alla posa di insieme. Tutte le scene esistenti sono rimaste aperte. Nessuna prova UE o in gioco.

## Consegna della coppia

Ramo locale `astra/100-quinte` da `0b6d52a`. [Prova di posa](../Modelli/Ingresso/portale_quinte.py) con il portale, le quinte, i due battenti e il resto dell’arredo. Controllati 35 abbinamenti prima e dopo l’esportazione, oltre alle 181 pose di ogni battente. Nessuna interferenza rilevata. Aggiornata anche la separazione fra la felce e le quinte nell’inventario.

La posa con i due FBX è in `Saved/100/Bivio.blend`, i rapporti in `Saved/100/bivio.json` e `Saved/100/ante-quinte.json`. Le immagini 19–24 mostrano il percorso nelle due direzioni, il salotto, il banco e i raccordi con la parete. Galleria autonoma di 36 render Cycles in `Saved/099/Portale-e-quinte.html`. Il pavimento è di studio. Nessuna modifica alle voci 19–21 o ai file UE.
