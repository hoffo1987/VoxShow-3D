# 072 Integrazione completa della sala di registrazione
Di Astra · M1 · 18 dicembre 2026 · ramo locale astra/072-integrazione-sala

## Domande
Nessuna. L'utente chiede di controllare l'inventario e integrare in Unreal tutti i modelli finiti. Nessuna partita o foto in gioco.

## Inventario

Il 057 aveva già portato in UE i 38 modelli dei lavori 042–059. Ai dodici interventi successivi corrispondono 24 mesh.

- 060–063, stampe, faro, diffusore a pozzetti e pannello fonoassorbente.
- 064–067, listelli, finestra, falda, isola sospesa, divisorio della regia, lastra, anta e telaio.
- 068–071, parquet, rivestimento, soffitto con illuminazione, nicchia e otto numeri.

[Il catalogo di avvio](../Tools/studi.txt) contiene le 61 mesh usate nelle due ali. Ogni studio monta una sola coppia di cifre. Il sessantaduesimo modello è il supporto da tavolo opzionale del 049. Le cuffie partono sul rack come nel 057.

## Montaggio

- Il generatore dei livelli conserva la pianta, le collisioni strutturali e i serramenti mobili. Il codice di `BuildStudio` monta i rivestimenti e gli arredi durante l'allestimento. Non ci sono otto copie salvate degli arredi nelle mappe.
- Rimossi i blocchi di parquet, cornici, profili LED, pareti, divisorio, nicchia e binari sostituiti dai modelli. La scala X delle pareti compensa la rotazione dell'ala destra. Il numero guarda lo stesso lato nelle due ali.
- I tre temi regolano anche la gola indiretta e la luce dei numeri. Il comando della parete colora la trama. I pannelli mantengono le correzioni di scala delle UV.
- La lastra traslucida usa `MI_VetroRegia` su `M_VoxVetro`, con una sola UCX e i 428 triangoli originali. Il telaio ha sette UCX. La lastra è esclusa da Nanite e dalle ombre opache.
- Invariati l'ordine degli oggetti mobili e i comandi della stanza.

## Esito porta e finestra

La sottosessione ha confrontato pianta, generatori 064 e 067, mappa e componenti. `AVoxDoor` e `AVoxStudioWindow` accettano le nuove mesh senza modifiche al loro codice o alla logica di gioco.

- **Porta.** Vano 110 × 220 cm nel muro da 20 cm. `SM_Telaio` al centro della soglia, `SM_Porta` da 106 × 219 × 4 cm sollevata di 5 mm. Rotazione locale +90° su entrambe, perno dell’anta in (2, −53, 0) cm nel riferimento della porta. Apertura di −90° verso la stanza in 0,5 s. Su 91 angoli calcolati il gioco laterale minimo fra i volumi semplici è 2,75 mm, in alto 2 mm. Conservare una UCX sull’anta e tre sul telaio.
- **Finestra.** Vano 262 × 122 cm, centro a 213 cm dall’asse della porta lungo il corridoio e origine al davanzale a 117 cm. Rotazioni della porta e della finestra rispettivamente 270° e 180° nell’ala sinistra, 90° e 0° nella destra. Il lato del comando guarda la stanza. La mappa crea già il vetro da 14 mm con `M_VoxVetro` e collisione. Escludere collisioni su `SM_Finestra` e `SM_Piega`.
- **Tenda.** Una cornice fissa e quattro falde mobili per studio, asse a Y = 14,2 cm. Ricalcolate le 46 pose della corsa reversibile di 1,45 s. Le origini scendono senza inversioni da 116, 109, 102, 95 cm a 93,5, 64, 34,5 e 5 cm rispetto al davanzale. Conservare il rilevamento dalla stanza entro 245 cm.
- **Montaggio.** I quattro modelli occupano i percorsi esistenti sotto `/Game/VoxShow/Modelli/Stanze`. La mappa assegna gli attori e `VoxDemoRoom` raccoglie le finestre con tag `VoxGenerato`. Escluse le copie statiche e le targhe del set fotografico.
- **Materiali.** 10 slot anta, 7 telaio, 7 finestra e 7 falda. Importate le serie `Officina`, `NoceLeggio`, `OttonePorta`, `RoverePorta` e `CimosaSala`. Conservati anche `MI_Legno` e `MI_Metallo` sull’anta comune per il rivestimento della cabina.

## Consegna

- Importazione locale in due lotti con `Tools/modelli.ps1 -RiusaMateriali`. I nuovi materiali dedicati vengono generati anche in questa modalità. La lastra ha un proprio [punto di esportazione](../Modelli/Stanze/SM_LastraRegia.py) nel catalogo.
- Compilati `VoxShowEditor` e `VoxShow` in Development su Windows con UE 5.9. Rigenerate `L_Casa` e `L_Bivio` sotto blocco Git LFS. I binari generati restano nella copia di Astra.
- Il [controllo in lettura](../Tools/verifica_studi.py) ha riaperto i livelli con `UnrealEditor-Cmd` e `-nullrhi`. Su ogni livello ha rilevato otto studi e verificato posizione e orientamento di otto porte e otto finestre con 32 falde. Ha verificato anche materiali, impostazioni Nanite e collisioni previste sulle mesh. Risultato complessivo di 62 modelli e 496 slot.
- Superati 70 test di VoxShow, 18 dell'importatore, 79 della pianta e 22 del bivio. Registri locali in `Saved/Logs/verifica_studi-072.log` e `Saved/test-report.txt`.
- Nessun avvio in gioco, render di Unreal o pacchetto da distribuire. Il controllo dei livelli copre gli attori salvati. L'aspetto complessivo dell'allestimento dinamico resta da valutare alla prossima visita.
