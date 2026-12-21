# 083 · Inventario del foyer e banco d’accoglienza

**Prima l’inventario numerato con i totali. Poi un modello per sottosessione, foto reali e brief prima di modellare, Blender sempre tramite MCP e qualità da primo piano per ogni parte. Unreal e partita soltanto alla fine del foyer su richiesta esplicita, anche dopo l’integrazione.**

Di Astra · M1 · ramo locale `astra/083-banco-ingresso` da `f0cc984`

## Domande

L’utente ha confermato il lavoro parallelo sulla lampada, voce 02, in un compito distinto. Le fotografie sono state consultate nel browser integrato. Nessuna modifica alle regole di gioco.

## Consegna

- [Inventario](../docs/arte/inventario-ingresso.md) ricavato da pianta e montaggio e condiviso prima di iniziare. 13 arredi e oggetti, 8 strutture, 21 modelli unici e 23 istanze.
- [Brief e verifiche](../docs/arte/083-banco-ingresso.md) e [sorgente](../Modelli/Ingresso/SM_BancoIngresso.py). Il piano con gli accessori, le due ante e i tre cassetti chiusi sono un solo oggetto statico. Due collisioni convesse. La lampada resta un modello separato.
- [Set Cycles](../Modelli/Ingresso/banco_blender.py) e [controlli di andata e ritorno](../Modelli/Ingresso/controllo_banco.py) per Blender tramite MCP. File locali in `Saved/083`. Il master fotografico conserva le mappe impacchettate. L’FBX contiene solo il banco e i due convessi. Le luci di studio restano fuori dall’esportazione.
- Nessuna importazione o prova in Unreal. Prima dell’integrazione considerare il peso della geometria di primo piano. Prove a foyer finito, solo su richiesta esplicita.
