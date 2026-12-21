# 080 · Cinque specie in tutti gli studi

Di Astra · M1 · ramo locale `astra/080-verde-in-gioco` da `6794160`

## Domande
Nessuna. Portare nel gioco tutte e cinque le piante e variare la composizione fra gli otto studi.

## Criteri
Una Strelitzia, un Ficus, una Sansevieria, una Monstera e una Palma per studio, ognuna con il proprio vaso e la propria terra. Pose fisse condivise fra partita e visita. Verificare appoggi, passaggi e materiali, compilare gioco ed editor e provare senza avviare partite. Per i modelli usare sempre riferimenti reali e Blender tramite MCP. Qui si riusano i modelli dei compiti 042 e 076–079.

## Disposizione

| Studio | Vetrata | Angolo | Regia, lato banco | Lampada | Quinto vaso |
|---|---|---|---|---|---|
| 01 | Ficus | Palma | Sansevieria | Strelitzia | Monstera ai pannelli |
| 02 | Sansevieria | Strelitzia | Ficus | Monstera | Palma al rack |
| 03 | Monstera | Ficus | Strelitzia | Palma | Sansevieria al rack |
| 04 | Strelitzia | Monstera | Palma | Sansevieria | Ficus ai pannelli |
| 05 | Palma | Sansevieria | Monstera | Ficus | Strelitzia al rack |
| 06 | Monstera | Palma | Strelitzia | Sansevieria | Ficus ai pannelli |
| 07 | Strelitzia | Sansevieria | Monstera | Ficus | Palma ai pannelli |
| 08 | Palma | Ficus | Sansevieria | Strelitzia | Monstera al rack |

Nella sala con due vasi sul lato dei pannelli, uno avanza rispetto all'altro. Nelle altre quattro sale le piante incorniciano il banco e il rack. La Strelitzia accanto alla lampada in 01 conserva la posa della prova di contatto, come le quattro pose fotografate in 02, 03, 05 e 06.

La [tabella comune](../Source/VoxShow/Private/Character/VoxStudioPlants.h) sostituisce le 32 pose del 075. Per ogni specie cambiano otto volte posizione, scala uniforme e orientamento. Il parametro `Tint` dell'istanza della chioma porta i piccoli esemplari verso il giallo verde, le chiome grandi verso verdi più cupi. Vaso e terra restano sul proprio materiale. Host, ospiti e visita costruiscono le stesse pose all'avvio senza estrazioni casuali.

## Consegna

La verifica indipendente ha individuato i conteggi fissi nei test e nel controllo delle foto, insieme ai materiali della Strelitzia da controllare come le altre specie. I modelli aggiornati erano già presenti e inclusi nelle cartelle di cottura. La partita carica gli arredi in `AVoxHouse` da `L_Casa`. La visita usa lo stesso montaggio.

In Blender tramite MCP, verifica delle mesh triangolate degli FBX alle 40 pose finali contro le altre piante e 38 elementi per studio, comprese le due librerie, la piantana, i pannelli, le pareti e la vetrata. Nessuna intersezione a riposo. Tra la spalla della vetrata e il volume di collisione del vaso passano almeno 103,70 cm. La proiezione delle foglie lascia almeno 74,68 cm. Misure per stanza in `Saved/080/distanze.json`.

Compilati `VoxShowEditor` e `VoxShow` in Development. Superati i 20 test di `Tools/prova_modelli.py` e i 72 di `Tools/test.ps1 -SenzaBuild`. La prova `VoxShow.Studio.Piante` ha montato le 40 piante in un mondo temporaneo con la funzione della partita e controllato posa, collisione, materiali, tinta e indipendenza delle chiome. La prova della flessione ha ritrovato i 18 gruppi su ogni specie.

Con `Tools/verifica_studi.py` in lettura risultano 68 modelli, 516 slot e otto studi per mappa sia su `L_Casa` sia su `L_Bivio`. Controllati anche i dieci materiali delle cinque specie, i collegamenti alle 30 texture e le collisioni dei vasi. Registro in `Saved/080/studi-ue.log`.

Per entrare nella copia di sviluppo usare [Gioca-VoxShow.cmd](../Gioca-VoxShow.cmd). Verificato con `Tools/gioca.ps1 -Controlla`. Nessuna partita avviata. Gli archivi Windows già distribuiti restano separati.
