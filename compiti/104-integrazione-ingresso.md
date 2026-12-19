# 104 · Integrazione del foyer in Unreal

**Inventario numerato e totali prima della costruzione. Una voce per sessione, fotografie e brief prima di modellare. Sempre Blender MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita per i test.**

Di Astra · M1 · ramo locale `astra/104-integrazione-ingresso` da `9ce7b71`

## Domande

Nessuna. L’utente chiede l’integrazione in gioco di tutto il [foyer](../docs/arte/inventario-ingresso.md). Importazione per il gioco senza collaudi UE, prove in partita o avvio del gioco.

## Perimetro

Portare i 21 modelli già controllati in Blender nelle 23 posizioni del foyer comune. Conservare collisioni, materiali, attacchi, movimento delle ante, luci e perni. Niente cambiamenti alle altre stanze.

## Riscontro indipendente per la sottosessione di Astra

Leggere AGENTS e i documenti iniziali in ordine. Solo lettura di sorgenti, dei rapporti locali e dei brief delle voci 083–103. Confrontare le pose e gli slot richiesti da VoxFoyer.cpp e VoxWings.cpp con la geometria finale, segnalare eventuali interventi necessari nel montaggio per il gioco, compresi rischi di materiali o collisioni in importazione. Scrivere il solo riscontro in `Saved/104/riscontro.md`. Nessun altro file o comando di scrittura, git, UE, avvio di programmi, test o modellazione.

## Montaggio

La partita carica `L_Casa` e passa da [VoxHouse](../Source/VoxShow/Private/Character/VoxHouse.cpp)
a [VoxRoomDresser](../Source/VoxShow/Private/Character/VoxRoomDresser.cpp).
[Le ali](../Source/VoxShow/Private/Character/VoxWings.cpp) e [il foyer](../Source/VoxShow/Private/Character/VoxFoyer.cpp)
usano già gli stessi percorsi della visita. I file aggiornati sono in `/Game/VoxShow/Modelli/Ingresso`.
Il montaggio crea due istanze di `SM_AntaIngresso`, una specchiata, e due di `SM_Plafone`.
Restano invariati le cerniere, le pose, le luci, le aree di passaggio e la lista delle cartelle da cuocere.
Nessuna modifica ai livelli, al codice della partita o alla copia di Claude.

## Importazione ripetibile

[modelli.ps1](../Tools/modelli.ps1) accetta `-FbxIngresso` con `-RiusaMateriali` e una selezione esplicita
`-Modello`. [Il lettore](../Tools/fbx_ingresso.ps1) collega le voci dell’inventario ai file in `Saved/083`–`Saved/103`.
Richiede i blocchi LFS dell’utenza, i materiali e il rapporto Blender dell’esportazione con scarto inferiore
a 0,001 mm. Usa direttamente gli FBX già rientrati in Blender tramite MCP. Il percorso ordinario dai sorgenti
rimane disponibile per una copia priva delle esportazioni locali. Le impronte includono i moduli condivisi
dai rilievi, dai serramenti e dai rivestimenti del foyer.

[modelli.py](../Tools/modelli.py) conserva le normali di Blender e la riserva integrale con tangenti esplicite.
Per il lotto controllato confronta gli slot con quelli dei rapporti FBX e registra anche i nomi delle istanze
di materiale assegnate. Il gioco applica le sue finiture dinamiche agli stessi slot.

- Per i particolari ambra di `SM_Caffe` e `SM_Pellicola` lo slot `MI_Ocra` riceve `MI_Miele`. Il panno resta sul divano.
- L’atlante della voce 088 ha tinta e rugosità diverse da quelle del ficus degli studi. [materiali.py](../Tools/materiali.py)
  riserva alla chioma del foyer `M_VoxFicusIngresso`, `MI_FicusIngresso` e tre texture per tinta, rilievo e rugosità.
  La chioma resta statica. Il vaso e la terra mantengono le proprie finiture.
- [prepara_bivio.ps1](../Tools/prepara_bivio.ps1) include anche questi cinque blocchi quando rigenera il ficus.
  I binari generati rimangono nella copia locale secondo i contratti del progetto.

## Consegna locale

Tutti i lotti si sono conclusi con codice zero. I tre rapporti finali in `Saved/104` sono
`83-95-esito.json` (11 arredi escluse le piante), `87-88-esito.json` (2 piante) e
`finale-96-103-esito.json` (8 strutture). `riepilogo.json` raccoglie gli esiti e le impronte dei file.
Le versioni precedenti delle mesh sono in `Saved/104/precedenti`.

| Ambito | Modelli | Triangoli di sorgente | Triangoli in riserva | Slot | Volumi UCX dei solidi |
|---|---:|---:|---:|---:|---:|
| Unici importati, Nanite attivo | 21 | 4 163 972 | 4 163 972 | 168 | 13 |
| Istanze previste dal codice | 23 | 4 471 728 | 4 471 728 | 176 | 14 |

I 13 volumi dei sei modelli solidi sono ripartiti fra banco (2), divano (4), tavolino (3),
felce (2), ficus (1) e anta (1). La seconda anta porta il conteggio a 14. Le collisioni automatiche
degli elementi decorativi sono escluse dal conteggio perché il montaggio le disabilita.
Le 23 pose sono desunte dai sorgenti. Nessuna misurazione delle prestazioni o verifica visiva in partita.

## Messaggi da riprendere al collaudo

Durante la prima compilazione delle mesh, UE ha segnalato normali e binormali quasi nulle con tolleranza 0,0001
su banco, tavolino, Accordo, caffè, partitura, pellicola, tramonto, marchio, anta, nuvola, plafoniera, portone
e seminato. I passaggi finali non hanno ripetuto i messaggi. Il riuso della cache non dimostra l’assenza
di difetti sui file salvati. Al collaudo controllare le basi tangenti e le superfici in luce radente.
All’avvio dell’importatore si ripresentano anche i 14 messaggi `LogAutomationTest: Error: Condition failed`
già documentati nel [034](034-integrazione.md). Precedono l’importazione.

Non sono stati lanciati test UE, la visita o la partita. Servirà una richiesta esplicita per il collaudo.
