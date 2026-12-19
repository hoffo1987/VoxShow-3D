# 098 · Vetrata piombata del vestibolo

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/098-bussola`

## Domande

Nessuna aperta.

## Lavorazione

Riferimenti osservati nel browser integrato e [brief](../docs/arte/098-bussola.md) scritto prima di modellare. Scena attiva 079 · Palma Elegans, 154 scene prima di iniziare. Posa conservata, ingombro di 400 × 302 cm, battuta posteriore sulla muratura a Y locale +0,1 cm.

Ho raccordato le basi dei comignoli alle falde e prolungato gli ormeggi fino al bordo del canale. Sul retro ho corretto un ripiegamento locale del piombo alla base di un comignolo. Sulla geometria finale e sull’FBX reimportato ho verificato 650 tessere per faccia, 189 volumi con 188 appoggi, il telaio sul fondo e a terra, i bordi sul lato degli zoccoli e della pedana. Nessun distacco o contatto inatteso rilevato. Le 12 famiglie di materiali e le UV corrispondono. Scarto massimo dei vertici 0 mm.

**Completata in Blender e verificata sull’FBX.** Per la posa usare `Saved/098/set.json`, seconda scena `098 · Ritorno FBX`. Fronte a Y locale −14,54 cm, dorso sul muro a +0,1 cm. La prima scena è `098 · Bussola.002`. Gli script sono [SM_Bussola.py](../Modelli/Ingresso/SM_Bussola.py), [bussola_blender.py](../Modelli/Ingresso/bussola_blender.py) e [controllo_bussola.py](../Modelli/Ingresso/controllo_bussola.py). File locali in `Saved/098` con `Bussola.blend`, `SM_Bussola.fbx`, `sorgente.json`, `ritorno.json`, `parti.json`, `esportazione.json` e `didascalie.json`.

Riesaminati tutti i 14 render Cycles del rientro, dalla vista intera `01-alba.png` all’appoggio `14-base.png`. Per leggere meglio l’attacco del piombo ho ripreso la macro `10-piombo.png` con due luci radenti. Scene precedenti conservate e scena attiva ripristinata. Nessuna integrazione in UE, nessuna prova in Unreal o in gioco. Dopo la coppia 15 e 16 segue il portale `SM_Imbotte`, voce 17.

## Perimetro

[Inventario 16](../docs/arte/inventario-ingresso.md). Su 21 unici e 23 istanze, 13 arredi e 8 strutture. Per la coppia richiesta dall’utente la sottosessione di Astra segue solo `SM_Bussola`. Leggere AGENTS e documenti iniziali in ordine. Usare il browser integrato per osservare foto reali d’insieme e di dettaglio, prima di modellare scrivere il brief in `docs/arte/098-bussola.md`. Portare tutto il disegno al livello del portone, curare tutte le tessere e le legature, innesti e supporti, retro, profili, materiali. Verificare anche la posa nella muratura e i raccordi con la base del vestibolo e la pedana alle quote di mappa. Conservare le scene esistenti, operare in scene isolate tramite Blender MCP interattivo, ripristinare ogni volta scena e percorsi in finally, materiali privati. Salvare script in `Modelli/Ingresso`, rapporti di verifica, FBX reimportato, .blend e render Cycles numerati (insieme, retro, particolari leggibili su telefono) in `Saved/098`. Riesaminare le immagini e correggere i difetti. Conservare in `Saved/098/set.json` l’elenco delle scene, seconda la scena dell’FBX per la verifica di insieme, e in `Saved/098/didascalie.json` le coppie percorso senza estensione e didascalia come in 096. Documentare esiti e percorsi qui e nel brief. Nessuna integrazione UE. La sessione principale gestisce i rami, i commit, STATO, galleria e inventario, e farà una posa con battenti e telaio. Coordinamento solo nei file del progetto.

## Riscontro della sessione principale

Ramo locale da `3efa58f`. Posa dei tre FBX con [vestibolo_blender.py](../Modelli/Ingresso/vestibolo_blender.py) e assegnazione della vetrata a fondo vano. Profondità minima libera fra ingombri delle ante e vetrata di 131,81 cm. In `Saved/098` si aggiungono `Vestibolo.blend`, `vestibolo.json` e tre viste Cycles al passaggio. La galleria locale `Saved/097/Vestibolo.html` riunisce i render delle due voci e il riscontro d’insieme. Inventario a 16 su 21. Segue `SM_Imbotte`.
