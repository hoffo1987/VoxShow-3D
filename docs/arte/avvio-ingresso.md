# Sala d'ingresso · Avvio in una sessione pulita

**Prima l'inventario numerato con i totali. Poi un modello alla volta, fotografie reali, brief e Blender
tramite MCP. Qualità da primo piano anche per gli accessori. Test in Unreal e in gioco solo alla fine
e solo su richiesta esplicita dell'utente.**
Il metodo completo è in testa ad [AGENTS.md](../../AGENTS.md).

## Prompt da incollare

> Sei Astra e lavori su VoxShow 3D in `C:\Users\miche\Desktop\VoxShow-3D-astra`. Leggi per prima cosa
> `AGENTS.md` e segui le letture iniziali nell'ordine indicato. Poi usa `docs/arte/avvio-ingresso.md` come
> consegna. Riprendiamo il remaster dalla sala d'ingresso, il foyer comune alle due ali.
>
> Prima di modellare, prepara l'elenco numerato completo di tutto ciò che va rifatto nel foyer.
> Salvalo in `docs/arte/inventario-ingresso.md` e mandamelo in chat. Separa oggetti e arredi dalle strutture
> della mappa, che lasciamo per ultime. Dammi i due subtotali e il totale dei modelli unici. Indica a parte
> le copie e gli accessori inclusi. Dopo ogni modello aggiorna lo stesso elenco e dimmi quanti ne abbiamo
> completati, quanti ne mancano e quale viene dopo.
>
> Dopo avermi mostrato l'inventario comincia subito dal solo **banco d'accoglienza** (`SM_BancoIngresso`).
> Cura anche retro, ante, cassetti, registro, penna, campanello, audiocassetta, portabiglietti e biglietti.
> La lampada è il modello successivo. Oggi controlla solo il suo appoggio.
>
> Prima di modellare guarda foto reali d'insieme e macro dei singoli elementi. Scrivi un brief con link,
> dettagli da riprendere, concept e criteri di qualità. Usa sempre Blender tramite MCP, anche per le varianti.
> Conserva le scene aperte. Porta ogni parte al livello dei migliori modelli della sala di registrazione.
> Verifica tutti gli attacchi, gli appoggi e gli ingombri da più lati, anche sull'esportazione. Correggi
> gli eventuali difetti sull'intero modello.
>
> Mandami qui i render Cycles del banco intero, del retro e dei dettagli, leggibili anche da telefono.
> Concludi il banco prima di passare a un altro modello. Per risparmiare tempo fai le verifiche di ogni
> modello in Blender tramite MCP. Lascia i test in Unreal e la prova in gioco per ultimi, a foyer completato,
> e avviali solo quando te lo chiederò esplicitamente. Anche se ti chiedo di integrare i modelli in UE,
> aspetta una mia richiesta esplicita per testarli.

## Punti di partenza verificati nel progetto

- [VoxFoyer.cpp](../../Source/VoxShow/Private/Character/VoxFoyer.cpp) contiene il montaggio effettivo in
  `DressVoxFoyer`. Confrontalo con [la pianta](../../Data/pianta.json) e la decisione 25 in
  [DECISIONI.md](../../DECISIONI.md). La cartella degli asset comprende anche pezzi condivisi con le ali.
  Conta separatamente i modelli unici e le loro istanze.
- [Banco](../../Modelli/Ingresso/SM_BancoIngresso.py). Il piano è a 104 cm dal pavimento. Conserva il
  passaggio sul retro e verifica i due volumi di collisione. Il mobile e gli oggetti scenografici sono
  costruiti dallo stesso script. Controlla in particolare gli angoli delle doghe, i raccordi fra legno,
  ottone e pietra, la curva delle pagine, il contatto fra penna e piano, il battente del campanello,
  le bobine dell'audiocassetta e il bordo dei biglietti.
- [Lampada](../../Modelli/Ingresso/SM_LampadaIngresso.py). Ha un'origine separata e poggia sul banco.
  Nella prima consegna usala come riferimento per verificare lo spazio disponibile.
- Per proseguire dopo il banco e la lampada, valuta la seduta `SM_Salotto`, il tavolino
  `SM_TavoloLettura`, la felce e il ficus del foyer. Il [ficus del foyer](../../Modelli/Ingresso/SM_Ficus.py)
  e il [ficus degli studi](../../Modelli/Stanze/SM_PiantaFicus.py) hanno nomi e script distinti.
  Lascia infine portone, ante, rivestimenti, pavimento, soffitto e illuminazione d'ambiente.

## Come valutare la consegna

Usa i lavori degli studi per calibrare la cura dei dettagli. Per forma e materiali del nuovo soggetto cerca
fonti reali pertinenti e registra le osservazioni prima della costruzione.

| Esempio del progetto | Cosa verificare sul nuovo modello |
|---|---|
| [Microfono](microfono.md) | Gli elementi minuti restano riconoscibili in controluce e nei primi piani. |
| [Divano](divano.md) | Il materiale segue la costruzione dell'oggetto anche sui bordi e nelle zone meno visibili. |
| [Ficus](076-ficus.md) | Un singolo distacco richiede il controllo di tutti gli innesti equivalenti. |
| [Palma](079-palma.md) e [vaso](079-vaso.md) | Supporti, contenuti e superfici di appoggio ricevono la stessa cura del soggetto principale. |

Alla fine del singolo modello annota nella consegna i file, le verifiche realmente eseguite, eventuali limiti
e il prossimo oggetto. Distingui sempre lo stato del modello Blender, dell'esportazione e dell'integrazione UE.
