# 034 Integrazione dei rami Astra

Di: Astra · Stato: integrato in `main` · Tappa: M1

## Cosa

Portare in `main` le tredici consegne Astra aperte al momento della richiesta del 16 dicembre,
comprese le correzioni della revisione di Claude. Conservare la pianta della casa del 031.

## Criteri

- [x] I commit dei rami pubblicati dal 007 al 031, compreso il ramo parallelo 017, sono nella storia della consegna.
- [x] `Data/pianta.json` coincide con il file di `253fd68`. La regia vetrata rimane nella Stanza 1.
- [x] Compilazione di editor e gioco per Windows.
- [x] Rigenerazione dei 54 modelli statici, conteggi della geometria di riserva e mappa.
- [x] Test automatici di Unreal e prova della sala nei due profili.

## Contratti usati

Decisioni 23 e 24. I contenuti generati restano locali. Per preparare da zero una copia con Blender
e Unreal 5.9 si usa `Tools\build.ps1 -Gioco` con i blocchi LFS sui file da generare.

## Domande

Nessuna.

## Consegna

Ramo `astra/034-integrazione`. Le dodici consegne della casa arrivano fino a `253fd68`.
Il movimento del 03 arriva fino a `ebe6766`. La base dei sistemi di gioco è `012f703`.
Le PR #28, #29 e #30 erano prive di una revisione registrata al momento della richiesta.
Il cinema 032 e i corridoi 033 sono lavori distinti ancora in corso.

- [007](007-modelli-in-unreal.md) e [011](011-personaggio-in-gioco.md). Chiusura della bocca allo stop,
  visibilità del giocatore anche senza modello, scheletro a 56 ossa documentato.
- [013](013-prova-sala.md) e [014](014-studio.md). Generazione indipendente delle finiture,
  conteggio delle facce per modello e pannelli visibili anche in assenza del materiale trasparente.
- [017](017-movimento-03.md). Ripresa della posa al rientro in vista e appoggi nelle rotazioni lente.
- [018](018-postazione-doppiaggio.md), [019](019-braccio-microfono.md) e [020](020-leggio.md).
  Filtro antipop facoltativo, verifica di snodi e cavo, testo fornito al leggio da chi lo usa.
- [022](022-cuffie.md) e [023](023-luci-studio.md). Deformazione dell'archetto disattivata a riposo,
  raggio delle luci senza ombre limitato alle pareti dello studio.

Restano da verificare la GPU di riferimento con otto giocatori e due voci reali su PC diversi.
La misura della voce decodificata per giocatore e la replica dei comandi della stanza
restano nei compiti di rete. La prova locale usa ancora le proprie interazioni.

### Verifiche sulla copia integrata

- `Tools\build.ps1 -Gioco -SenzaModelli -SenzaMappa` ha compilato editor e gioco.
  La generazione separata ha riutilizzato i materiali e il personaggio già prodotti
  dal 031 e dal 017. Verificate le impronte delle 124 risorse riutilizzate.
  Rigenerati tutti i 54 statici e la mappa. Controllati ancora i quattro modelli con UV video.
- `python Tools/prova_pianta.py` ha superato 64 controlli su 64.
  `python Tools/prova_modelli.py` ha superato 3 prove su 3.
- `Tools\test.ps1 -SenzaBuild` ha superato 51 test su 51. Ripetuto dopo aver generato
  la voce sintetica con `modelli.fake_voice` per includere anche il controllo su WAV.
  I 14 messaggi «Condition failed» nel registro precedono l'inizializzazione del motore
  e l'avvio dei test VoxShow. Restano da isolare, così come le normali quasi nulle del 013.
- `Tools\demo.ps1 -Verifica` e la variante `-Leggera` hanno completato entrambe il percorso
  con 53 schermate per profilo. La prova copre anche tenda, presa, lancio, imbottiture,
  riordino, copione, cuffie e foglie. Il difetto intermittente della tenda non si è
  ripresentato in queste due esecuzioni.
- Anche la prova del microfono, della mira e della voce simulata ha dato esito positivo
  in entrambi i profili. Le misure a 1080p sono nel [023](023-luci-studio.md).
- `Tools\rete.ps1 -SoloVoce -SenzaBuild` ha superato 12 controlli su 12 con host e ospite
  sullo stesso PC. Nei registri di entrambi compaiono il corpo remoto `SK_Persona`, il nome
  e le animazioni direzionali. Questa prova verifica chi può sentire chi, senza microfono vero.
