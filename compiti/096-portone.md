# 096 · Portone e sopraluce

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/096-portone`

## Domande

Nessuna aperta.

## Perimetro

[Inventario 14](../docs/arte/inventario-ingresso.md). Su 21 unici e 23 istanze, 13 arredi e 8 strutture. Per questa coppia richiesta dall’utente la sottosessione di Astra segue il solo portone fisso `SM_Portone`, senza cambiare l’anta 15. Curare fronte, retro, cornice, fianchi, zoccolo, ferramenta, appoggi, vetri, sopraluce col marchio e soglia. Verificare anche la corsa delle ante attuali, entrambe, e preservare il loro contratto di codice. Controllare i raccordi con la mappa e i passaggi.

## Consegna

[Brief, foto e misure](../docs/arte/096-portone.md). In Blender tramite MCP eseguire `runpy.run_path` su `Modelli/Ingresso/portone_blender.py`, poi la funzione `run(range(1,17))`. Lo studio e il controllo del telaio usano `controllo_telaio.py`. Il controllo analitico del passaggio è in `verifica_vano.py`. Il battente esistente mantiene il proprio script. Verificate le 15 definizioni condivise con il telaio rispetto al commit `7e6ccef`. L’estensione alle misure del telaio lascia invariati i 52 riscontri della tazzina e i 174 della bobina.

In `Saved/096` si trovano `SM_Portone.fbx`, `Portone.blend`, i rapporti JSON e 16 viste Cycles. Il file Blender contiene la sorgente, l’FBX reimportato, l’anta di riscontro e la scena di prova delle due ante attuali. In quest’ultima scorrere i fotogrammi da 1 a 91 per vedere il varco chiuso, il cardine, il passaggio e l’apertura completa. Il file FBX include esclusivamente il telaio fisso. La galleria locale `Saved/095/Cinema-e-portone.html` comprende le 32 immagini della coppia.

Corrette le due calotte dei ventagli e le sei sedi delle cerniere. Le dodici linguette che reggono le boccole sono parte delle rispettive piastre. Verificati 651 volumi, 715 contatti, 15 appoggi. Nessuna interferenza rilevata in 181 pose per ciascuna anta su ciascuna mesh. Gioco minimo calcolato di 2,426 mm fra le ante, 2,645 mm sopra la soglia e 4,50 mm sotto il traverso. Passaggio aperto 162,70 cm. [Inventario](../docs/arte/inventario-ingresso.md) a 14 su 21 dopo la coppia. Segue il battente mobile. Nessuna integrazione UE e nessun collaudo in gioco.
