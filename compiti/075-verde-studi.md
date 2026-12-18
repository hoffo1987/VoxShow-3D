# 075 Verde e disposizione degli otto studi

Di Astra · M1 · ramo locale `astra/075-verde-studi` da `5b811e0`

## Domande
Nessuna. L'utente chiede di rivedere la disposizione e di aggiungere almeno quattro specie basate su piante vere allo stesso livello della strelitzia 042.

## Direzione
Prima gli ingombri della stanza. Lato regia libero, seduta al centro del piano, tavolino a portata di mano. Quattro vasi in ogni stanza, alternando le specie fra le ali senza ostacolare i passaggi. Chiome modellate anche sul rovescio, terra adattata alle radici, gres del 042. Render di dettaglio in Blender. Astra cura la regia generale, l'integrazione, la sansevieria e tutte le prove.

## Metodo e riferimenti

Usare sempre Blender tramite MCP e riferimenti reali per ciascun modello. Raccogliere le fonti e gli aspetti da riprodurre nel [brief di lavorazione](../docs/arte/verde-studi.md). La scena iniziale dell'utente resta separata.

## Consegne

Astra ha rivisto le pose degli arredi, costruito la sansevieria e integrato i contributi delle tre sottosessioni per [Monstera](../docs/arte/075-monstera.md), [ficus](../docs/arte/075-ficus.md) e [palma](../docs/arte/075-palma.md). Modellazione congiunta, materiali, controlli delle superfici e render in Blender tramite MCP. Due set, uno per il confronto botanico e uno per l'angolo lettura degli studi 02 e 03.

Le 32 pose usano la stessa tabella in visita e in partita. Le piante in corridoio e nell'atrio restano invariate. Ogni stanza conserva quattro vasi e ha una sequenza diversa. Le coordinate del tavolino e del divano trascinano anche gli oggetti appoggiati. La seconda ala mantiene le coordinate speculari.

## Verifiche

- Blender, quattro mesh chiuse, 18 gruppi di flessione su ciascuna e un solo volume di collisione per vaso. Le immagini e il file con le texture incorporate sono in `Saved/075`.
- Compilati VoxShowEditor e VoxShow Development. Importate quattro mesh Nanite, due slot ciascuna, tre mappe per chioma e gres comune. Confermati i 24 file generati. Nessuna modifica alle mappe.
- 72 test automatici del progetto e 20 test dell'importatore superati. Il controllo in lettura di Casa e Bivio trova 68 mesh, 516 slot e otto studi su ciascuna mappa. I 24 blocchi LFS sono stati liberati dopo la verifica.
- La prova `VoxShow.Studio.Piante` ha contato 2.304 sonde sul ficus, 2.926 sulla Monstera, 4.439 sulla palma, 1.701 sulla sansevieria e 2.887 sulla strelitzia. Ciascuna usa la propria geometria.
- Le misure sui file FBX danno almeno 105 cm fra il volume del vaso e il davanzale. Fra tavolino e divano ci sono 56 cm e fra sedia e scrivania 28 cm, misurati sul piano orizzontale. Le viste sono di Blender. Nessuna partita avviata.
