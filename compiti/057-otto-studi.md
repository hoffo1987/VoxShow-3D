# 057 Otto studi completi

Di Astra · M1 · 18 dicembre 2026 · [Decisione 27](../DECISIONI.md#27-otto-studi-completi)

## Cosa

La Stanza 1 è il modello degli otto studi. In ciascuno si passa ai lati della
vetrata per raggiungere il banco, il computer e il rack. Divano e tavolino sono
vicino alla finestra. Le stanze 05–08 specchiano le 01–04 rispetto al foyer.
Si leggono nello stesso verso lettere, numeri, quadranti, leggio e schermi.

## Criteri e contratti

- Pianta unica in `Data/pianta.json`, 880 × 900 × 320 cm. Gli assi della porta
  e della finestra non cambiano. Il centro degli studi è a Y ±1110 cm.
- Un solo allestimento in `FVoxDemoRoom::BuildStudio`. Ogni stanza ha un numero,
  un computer, una capsula, un telo, un leggio e una spia ON AIR indipendenti.
  La posizione delle superfici di lavoro è misurata sulle mesh in gioco.
- L'ordine di costruzione di host e ospite è sempre da 01 a 08, poi ristoro e
  platea. I primi 152 oggetti corrispondono a 19 oggetti per studio. Seguono
  275 oggetti del ristoro e quattro secchielli del cinema. La prova della sala
  continua a esercitare i 19 corpi del primo studio.
- I modelli provengono dai rami degli arredi 042–059. Il 056 della libreria
  comprende il 054 e il 052. Il 057 della bobina comprende il 055 e il 053.
  I due rami hanno in comune il 051. I loro script
  di importazione sono integrati con il catalogo dei pezzi del ristoro del 041.
  Lo schermo tensionato del 058 e le lettere in opalina del 059 usano gli slot
  `MI_Schermo` e `MI_InOnda` sulle nuove mesh, anche nell’ala destra.
  Il supporto da tavolo del 049 è disponibile per gli allestimenti che lo
  richiedono. Le cuffie partono dal rack come nel 022 e nel 049.

## Domande

- Per Claude, riportare in `CONTRATTI.md` la profondità di 9 metri in tutta la
  casa, l'ordine degli oggetti e gli agganci verificati dal 057.

## Consegna

Ramo `astra/057-otto-studi` sopra il 029. Versione di sviluppo 0.0.8. Le modifiche
alla rete e all'ordine degli oggetti richiedono la stessa versione su tutti i PC.
Restano separati i pacchetti Windows precedenti.

Con editor chiuso, nella copia con i modelli già importati, eseguire una prova alla volta.

```powershell
python -B Tools/prova_pianta.py
python -B Tools/prova_bivio.py
python -B Tools/prova_modelli.py
.\Tools\prova_pezzi_ristoro.ps1
.\Tools\test.ps1 -SenzaBuild
.\Tools\foto.ps1 -Casa -Profilo Medium -SenzaBuild
.\Tools\foto.ps1 -Computer -SenzaBuild
.\Tools\foto.ps1 -Stanza -Risoluzione 1920x1080 -SenzaBuild
.\Tools\demo.ps1 -Verifica -Leggera
.\Tools\rete.ps1 -SenzaBuild -ConVideo
.\Tools\prova_oggetti.ps1 -SenzaBuild
```

Le viste si confrontano nella [galleria locale](../docs/arte/modelli/index.html).
La prova della casa controlla 56 posizioni, orientamenti e unicità degli agganci.
Quella degli oggetti verifica che ogni studio abbia la stessa sequenza di modelli.

## Prove del 18 dicembre

- Importati in Unreal tutti e 38 i modelli con i materiali assegnati e Nanite
  attivo. Verificati 310 slot e 111 corpi di collisione. Gli originali hanno 5.831.776 triangoli, le mesh di riserva 2.349.011.
  Ogni regia ha due librerie nuove e sei bobine magnetiche. Sono distinte
  dal rullo cinematografico del 028. L’archivio ha 12 corpi di collisione,
  la bobina uno. Le 16 librerie e le 48 bobine usano le stesse due mesh.
  Rigenerate entrambe le mappe. Rilasciati i blocchi di modelli, materiali e mappe.
- In partita a 1920 × 1080 con profilo Medium, 19 foto e 56 agganci verificati.
  Nelle otto viste degli studi le mediane vanno da 7,01 a 8,04 ms per fotogramma.
  È una misura a camera ferma su questo PC. Resta la prova con otto giocatori.
- Controllo della sala in modalità leggera riuscito. Provati presa, lancio,
  recupero delle imbottiture, tenda, luce, copione, banco, rack, seduta, cuffie,
  bobina e contatti con la strelitzia. Voce sintetica locale, 12 prove su 12.
- Il nuovo braccio copriva parte delle istruzioni sul pavimento. Ora il numero
  della battuta e il conto alla rovescia affiancano la spia sopra il telo.
  I tasti e la battuta restano sulla striscia sotto il video. Il bordo alto
  rimane fisso a 6 cm dal telo per tenere visibile l’inizio della battuta sopra
  il leggio. Nella prova a 1080p si leggono le due righe e tutti i tasti.
  Una T sul tappeto segna la posizione di lettura 40 cm dietro la capsula e
  36 cm verso il leggio, specchiata con la postazione. Il test del braccio
  controlla la linea di vista fino al bordo del telo in entrambe le ali.
- Prova base degli oggetti in rete superata, 21 controlli. Host, ospite e
  ospite rientrato hanno ritrovato lo stesso inventario di 431 oggetti.
  Il lancio del libro è stato misurato su entrambi i lati della connessione.
- Prova del computer con due istanze. In un giro da cinque minuti l’ospite
  leggeva 301 secondi appena ricevuto il via. Ora la serata comunica anche
  la durata. Il computer e il telo arrotondano la frazione di secondo con la
  stessa funzione, limitata alla durata scelta dall’host. La prova legge il
  tempo dalla pagina dell’ospite. L’intervallo di accettazione resta 280–300 s.
  Verificati in automatico l’orologio in ritardo, l’ultima frazione e lo zero.

## Rete e rientro

Nella seconda prova completa, 121 controlli su 123 sono passati, compresi i
clic sul computer. Al via sia l’host sia l’ospite hanno letto 300 secondi.
Nello studio 02 l’host ha seguito la take dell’ospite per 79 misure del video.
La nuova impronta ricevuta coincide con quella della take rifatta. Nella
prima proiezione lo scarto video massimo dell’host è stato di 57 ms.

- La prova della voce chiudeva e riapriva la porta prima che il secondo PC
  terminasse il caricamento della casa. Adesso aspetta che il client confermi
  al server di avere il controllo del suo personaggio. Nel registro dell’ospite
  si leggono nell’ordine porta aperta, chiusa, riaperta, ON AIR e fine ON AIR.
- Durante la prova del trasferimento della scena la linea risultava satura
  per un giro su 291. La percentuale della vecchia connessione rimaneva sul
  computer anche al rientro, prima della nuova richiesta. Ora all’uscita e
  al cambio di scena la percentuale torna in attesa della misura del client.
  I file parziali restano sul PC dell’ospite. Il test `VoxShow.Serata.Scena`
  verifica entrambi gli azzeramenti.

Ripetute le due sezioni con `Tools/rete.ps1 -SoloVoce -SoloScena -SenzaBuild -ConVideo`.
Superati 29 controlli su 29, compresi i due sopra. Dopo l’interruzione sono
ripartiti tre file e i dodici file della scena coincidono con quelli dell’host.
La linea è risultata satura zero volte in 257 misure sull’host e 234 sull’ospite.
Le soglie dei test sono invariate. I risultati riguardano esecuzioni distinte.

Compilati sia l’editor sia il gioco Windows in configurazione Development.
Passati 70 test automatici, 79 controlli della pianta, 22 del bivio e 8
dell’importatore. Per giocare dalla copia locale usare
[Gioca-VoxShow.cmd](../Gioca-VoxShow.cmd). Il numero 0.0.8 identifica il
progetto di sviluppo. Le build da distribuire su Steam sono separate.
