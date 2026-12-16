# 013 Sala prove locale

Di: Astra · Stato: integrato in `main` · Tappa: M1

## Cosa

Prova richiesta da Michele dopo il 007 e il 011. Usare il personaggio in una stanza arredata e interagire con
gli oggetti. Le interazioni sono dimostrative. La prima persona della partita resta invariata.

## Criteri

- [x] Avvio locale dalla copia di sviluppo con un doppio clic e senza apertura dell'editor grafico.
- [x] Avvio e rientro in prima persona. Visuale esterna facoltativa per ispezionare il personaggio.
- [x] Computer con tre luci, schermo commutabile, microfono con voce sintetica e spia.
- [x] Prova automatica del percorso con foto e senza scritture negli asset di gioco.
- [ ] Verifica manuale dei tasti fisici e ascolto della voce sintetica. La prova automatica gira senza audio.
- [x] Ricontrollare la costruzione delle tangenti dopo la rigenerazione.
- [ ] Isolare e correggere le normali e le binormali quasi nulle segnalate dal motore.

## Contratti usati

Modelli del 006, materiali e traccia del 007, personaggio del 011. La decisione 23 lascia stanza di gioco,
registrazione e take ai sistemi di Claude.

## Domande

Nessuna. Per questa prova non servono cambiamenti ai sistemi.

## Consegna

La prova si avvia con `Prova-Sala.cmd`. I comandi sono nel README. Si attiva soltanto nella partita locale
di sviluppo con `-VoxDemo`. Gli arredi, il cambio di visuale e la spia rimangono nella sessione corrente.
Il microfono riproduce il suono sintetico del 007. Il componente della bocca usa la stessa traccia ricavata
dal PCM che si impiega nel livello di prova.

Con `Tools/demo.ps1 -Verifica` Unreal riceve i tasti simulati tramite il controller di gioco. La verifica
parte dall'ingresso e cammina verso il microfono. Per gli altri due oggetti posiziona il personaggio davanti
al bersaglio. Controlla l'apertura della bocca, l'arresto della voce, le due visuali, i cambi di luce, lo
spegnimento e la riaccensione dello schermo, la guida e il ritorno al punto di partenza. La prova del computer
si svolge dove si può raggiungere anche il microfono, per controllare la scelta in base alla direzione dello
sguardo. Il registro è in `Saved/Logs/demo.log`.

### Controlli ravvicinati

I dieci scatti in `Saved/Foto/Sala/` restano locali. I primi quattro documentano ingresso, microfono, computer
e ritorno. Il quinto e il sesto mostrano il copione e il filtro antipop in prima persona. Gli ultimi quattro
inquadrano dal basso mento, nuca, cavallo e orlo da davanti e da dietro, sotto le luci Tramonto della stanza.

- Il risvolto della maglia si richiude dentro il bacino. La cucitura del cavallo segue entrambe le cosce.
  La nuca ha pesi progressivi fra collo e testa. Le ciocche terminano con una punta arrotondata.
- `Tools/verifica_volto.py` legge le misure locali in centimetri dopo la conversione FBX. Con Blender in
  background ha controllato 234 configurazioni di testa, collo e lingua, incluse le transizioni fra visemi.
- La venatura del legno e la trama del tessuto degli arredi hanno mappe di tinta e rilievo ripetibili. La
  postazione comprende scrivania, tastiera, leggio e microfono con filtro, sospensione e cavo. Il microfono
  con braccio completo usa il budget di un arredo grande (4.964 triangoli).
- La luce principale arriva di tre quarti. Le sorgenti di riempimento sono fisse nella stanza. La camera
  di ispezione usa la stessa esposizione della prima persona.

### Movimento

Le dodici clip sono provvisorie, adattate dal manichino di Unreal. Il passo viene miscelato in base alla
velocità locale e alla direzione. Le clip hanno due o tre cicli completi. Per ricalibrare gli sfasamenti dopo
una sostituzione, misurare la quota di piede e avampiede per lato, sottrarre le due serie e confrontare la fase
del ciclo dominante con `Cammina`. La transizione fra caduta e atterraggio tiene conto del tempo in aria.
`VoxShow.Giocatori.Corpo` confronta le rotazioni di cosce e polpacci con le clip attese, anche attraversando i
180 gradi di direzione. Restano da realizzare le animazioni originali e da verificare gli appoggi in curva.

### Verifiche

Il 16 dicembre 2026 le compilazioni Editor e Gioco sono riuscite, il percorso automatico ha dato esito
positivo e sono passati tutti i 27 test di `Tools/test.ps1`. La prova automatica gira senza uscita audio.
La pressione fisica dei tasti e l’ascolto della voce nella stanza restano da verificare a mano.

### Controllo delle superfici nel 034

La proiezione video XZ sui fianchi dello schermo, della TV e delle stampe schiacciava le UV
su una linea. Ora i fianchi mantengono le coordinate sul loro piano. Dopo il nuovo import
dei tre modelli e del computer, i conteggi sono invariati e non compare più il messaggio
di MikkTSpace sulle basi tangenti degeneri.

Il controllo separato di Unreal sui vertici costruiti (`StaticMeshBuild.cpp`, `HasBadNTB`)
segnala ancora alcune normali e binormali quasi nulle con tolleranza 0,0001.
Nell’FBX le normali sono unitarie. Il controllo geometrico dei vertici e delle UV ha trovato triangoli molto
piccoli sui dettagli, senza aree nulle nella triangolazione controllata. L’origine precisa del messaggio del
motore rimane da isolare.
