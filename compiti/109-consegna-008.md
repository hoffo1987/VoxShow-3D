# 109 · Unione dei lavori e consegna Windows 0.0.8

Di Astra · ramo `astra/109-consegna-008` · [richiesta di unione 52](https://github.com/hoffo1987/VoxShow-3D/pull/52)

## Domande

Nessuna. L’utente ha richiesto la consegna su `main` e la versione Windows pronta da aprire. Ha scelto di lasciare il gioco chiuso.

## Consegna

La richiesta riunisce i lavori fino al [portone del 108](108-corona-portone.md). Il ramo include i commit delle richieste 41, 42 e 47–51. La revisione ha confrontato i file dei modelli dei rami 042–071 con la consegna integrata. I sorgenti di gioco e gli script corrispondono al commit `fa63b4a`. Gli asset generati, gli archivi di Windows e le fotografie restano locali.

## Verifiche

- `Tools/pacchetto.ps1 -Configurazione Development -SenzaModelli` ha preparato VoxShow 3D 0.0.8 per Win64 con i modelli già verificati. La preparazione dei contenuti ha completato 1.796 pacchetti con zero errori e zero avvisi. BuildCookRun concluso con codice 0.
- Il manifesto include `L_Casa` e tutte le 21 voci dell’[inventario del foyer](../docs/arte/inventario-ingresso.md). Risultano presenti anche gli asset locali delle ali, dei personaggi, delle stanze e del ristoro, oltre ai 763 file della cartella dei materiali.
- Sono stati controllati i due eseguibili Windows a 64 bit, le dipendenze elencate nel manifesto, gli archivi dei contenuti e il collegamento. I 49 file della copia autonoma coincidono byte per byte con quelli dello ZIP. I simboli di debug restano nella copia di compilazione.
- La cartella sul desktop si chiama `VoxShow 3D - 0.0.8`. Il collegamento `VoxShow 3D` punta a `VoxShow.exe` e usa quella cartella come directory di lavoro. Lo ZIP è in `Saved/VoxShow-3D-0.0.8.zip`. La versione precedente è conservata separatamente.
- Nessun avvio della nuova build. Le ultime prove in Unreal e in partita sono quelle del 108.
