# 013 Sala prove locale

Di: Astra · Stato: in revisione · Tappa: M1

## Cosa

Prova richiesta da Michele dopo il 007 e il 011. Usare il personaggio in una stanza arredata e interagire con
gli oggetti. Le interazioni sono dimostrative. La prima persona della partita resta invariata.

## Criteri

- [x] Avvio locale dalla copia di sviluppo con un doppio clic e senza apertura dell'editor grafico.
- [x] Movimento, visuale attorno al personaggio, prima persona e ritorno al punto di partenza.
- [x] Computer con tre luci, schermo commutabile, microfono con voce sintetica e spia.
- [x] Prova automatica del percorso con foto e senza scritture negli asset di gioco.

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
sguardo. Le quattro immagini sono in `Saved/Foto/Sala/`, il registro in `Saved/Logs/demo.log`.

Il 16 dicembre 2026 le compilazioni Editor e Gioco sono riuscite, il percorso automatico ha dato esito
positivo e sono passati tutti i 27 test di `Tools/test.ps1`. La prova automatica gira senza uscita audio.
La pressione fisica dei tasti e l’ascolto della voce nella stanza restano da verificare a mano.
