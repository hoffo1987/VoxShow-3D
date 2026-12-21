# 027 Il copione sul leggio

Di Astra · M1 · 18 dicembre 2026

## Cosa

In partita il leggio mostra le battute del giocatore nella stanza assegnata.
Il foglio sinistro porta il nome di chi parla, il testo, il tempo di ingresso e il nome
del giocatore. Quando l'host conferma la take, sul foglio compare «Buona».
Il foglio destro anticipa la prossima battuta assegnata. All'ultima indica la fine del copione.

## Criteri

- Con la scena di prova, l'ospite che doppia Uno legge prima la 01 e poi la 03.
  La 02 spetta a Due. Le frecce e Invio cambiano anche il foglio.
- Cartello e copione leggono allo stesso modo un nome fra parentesi quadre,
  una battuta senza nome, più voci e una didascalia assente.
- Con un cambio di stanza o alla fine del giro si toglie la stampa precedente.
  Il giro del foglio termina subito se si comincia a registrare.
- La visita locale mantiene il copione di esempio del 020 e il comando F.

## Contratti usati

La fonte è il registratore del 025 e il pack locale scelto dal 021. `FVoxScriptPage`
segue `splitCaption`, `timecode` a 25 fotogrammi e il timbro del componente `Dub`
in `src/renderer/app.js` di VoxShow 2D 0.9.6. Nel 3D ognuno segue le proprie
battute, perché si registra in parallelo. Le pagine non richiedono messaggi di rete.

Il 020 fornisce i perni e la posizione delle due superfici. Il 005 fornisce i colori,
le misure dei caratteri e la durata del movimento. Le varianti Regular e Bold di Courier
Prime sono quelle del 2D, con la [licenza OFL](../Content/VoxShow/Interfaccia/Fonts/OFL-CourierPrime.txt).
Il modulo le include tra i file da distribuire.

## Domande

- Per Claude: recepire nei contratti la voce `FVoxScriptPage` e la prova del leggio
  nella sezione dedicata al doppiaggio.

## Consegna

Ramo `astra/027-copione-leggio`, dal 056. `FVoxScriptBook` usa il leggio montato
in ciascuno degli otto studi. Crea la stampa soltanto nella stanza del giocatore.
Il cambio di battuta ruota i fogli già modellati. La seconda stampa compare quando
il foglio superiore si solleva. Quando si scorre rapidamente resta l'ultima scelta.
Il test `VoxShow.Doppiaggio.Copione` controlla le assegnazioni, le diciture, il tempo,
il ritorno indietro e la conferma della take. `Tools/rete.ps1 -SoloStanza` controlla
le due pagine dell'ospite, `Tools/foto.ps1 -Stanza` le inquadra dopo la registrazione.

Il 18 dicembre UE 5.9 ha completato la compilazione e i 67 test automatici. Verificati i sette scatti a 1080p. I due ultimi mostrano le battute prima e dopo lo scorrimento.
