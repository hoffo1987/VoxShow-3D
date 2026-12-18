# 074 Pannello di regolazione della luce

Di Astra · M1 · ramo locale `astra/074-pannello-luce` da `058071e`

## Domande
Nessuna. Il giocatore chiede di portare il pannello di selezione di tinta e intensità allo stesso livello degli arredi della sala e di avere gli stessi modelli e comandi in tutte e otto le stanze di registrazione.

## Direzione
Uno strumento da regia in miniatura. Cassa di noce oliato, piastra petrolio scuro, ottone lavorato, indice chiaro. Gli elementi luminosi obbediscono alla stessa regolazione della sala. Leggibilità al buio sia da vicino che a distanza. Astra segue il modello Blender, le verifiche di geometria e resa, l’integrazione UE, il controller e le prove.

[Brief, riferimenti fotografici, posizionamento e criteri di accettazione](../docs/arte/pannello-luce.md).

## Interfaccia

Il selettore **Luce ambiente** riunisce ruota e intensità sulla stessa piastra. Profilo noce e ottone, fondo petrolio, fregio a cinque barre, ghiera con 36 tacche, spia della tinta e sette campioni. Il punto sul campione segnala una scelta rapida anche senza distinguere i colori. Vicino al centro del disco è più facile agganciare il bianco. I colori e gli spazi seguono `FVoxUiTokens`, con il contrasto fra ambra e fondo scuro della «Sala buia» 2D.

Il riferimento per la pista a segmenti è la [barra tattile Sunnata di Lutron](https://support.lutron.com/us/en/product/homeworks/article/dimmers-and-keypads/app-note-734-sunnata-dimmer-mylevel-personalization). Il clic, il trascinamento, la rotella e PagSu o PagGiù usano tutti `SVoxLightPicker::SetLevel`. Il valore iniziale `Percent` è una percentuale. La funzione `OnLevel` riceve soltanto le variazioni di posizione da 1 a 10. Restano attivi i comandi della tinta, Invio ed Esc.

La formula delle posizioni è stata controllata su 180 punti distribuiti su sei risoluzioni. Nella selezione combinata lo zero identifica un parametro non modificato. La conferma è atomica, l’host convalida i due parametri prima di applicare le variazioni. Il quadrante conserva la percentuale orizzontale a tutte le posizioni.

## Consegna

- In Blender 5.3.1 la sorgente della cassa ha 25.264 vertici, 49.840 triangoli, 195 solidi e otto materiali. La manopola ha 5.108 vertici, 10.176 triangoli, dodici solidi e quattro materiali. Il controllo dei singoli solidi non ha rilevato volumi rovesciati, autointersezioni fra triangoli disgiunti o triangoli UV collassati.
- Riaperti i due FBX e verificati ingombri, origini, materiali, triangoli, UV e una UCX per oggetto. Importati con Nanite e blocco Git LFS su entrambi i nuovi file locali. La riserva della cassa ha 26.000 triangoli, quella della ghiera è integrale. I dodici slot sono associati ai materiali di sala. Nessuna modifica alle mappe.
- In `Saved/074` si trovano la scena autonoma `pannello.blend`, con proprietà Livello da 1 a 10, e `galleria.blend` con sei render Cycles incorporati. Il set contiene luci e parete destinate alle fotografie. I soli due oggetti del gioco entrano nell’esportazione tramite `Modelli/Stanze`.
- Superate le 19 prove di `Tools/prova_modelli.py`, fra cui la verifica che il riuso delle finiture lasci intatti i materiali già presenti.
- Compilati editor e gioco Windows Development con UE 5.9. Superati tutti i 71 test di VoxShow, inclusa la prova del pannello con anteprima, regolazione combinata, rifiuto di valori non validi e annullamento dopo una variazione esterna. Rilasciati i blocchi Git LFS al termine del lavoro sui due file.

In partita locale il controllo ha verificato l’anteprima, una conferma combinata, la regolazione della sola intensità, l’annullamento e il ritorno a Tramonto. Con lo studio 01 al 10% lo studio 05 è rimasto al 50%. Nel confronto finale si leggono le legende anche a specchio. Undici catture 2560 × 1440 nel profilo Epic e sei render Blender sono in `Saved/074/Pannello-Luce.zip`. La verifica usa il tasto C simulato e i metodi del selettore. Il collaudo con un secondo giocatore è descritto nella sezione «Multiplayer».

## Estensione agli otto studi

Gli otto studi usano lo stesso allestimento di `FVoxDemoRoom::BuildStudio`. Ogni regia ha il proprio numero. Gli studi 05–08 hanno la pianta a specchio, con il fronte della nicchia e del dimmer verso +X e i comandi leggibili nello stesso ordine.

Il sottosistema di casa sostituiva i punti di servizio degli studi 02–08 con quattordici sorgenti rettangolari fuori dal controllo delle manopole. Ora lascia l’illuminazione di tutti gli studi arredati alle sorgenti locali. La luce di riempimento conserva lo stesso contributo indiretto della 01 e le sorgenti sfumano alla stessa distanza nelle due ali.

In `L_Casa` il confronto ha contato in ciascuno studio 52 modelli comuni della cartella `Stanze`, distribuiti su 114 istanze, più la numerazione specifica. Ha verificato anche gli 80 agganci di regia, leggio, microfono, schermo, nicchia e pannello, inclusa la manopola. I 19 oggetti mobili per sala sono compresi nell’allestimento.

La prova locale apre il selettore con C in ogni sala. Con la 01 al minimo, assegna alle altre una tinta diversa e un livello dal 20% all’80%. A ogni passaggio confronta gli otto stati con quelli attesi. Tutte le verifiche sono passate. Le 18 immagini UE a 2560 × 1440 nel profilo Epic sono in `Saved/074/Otto-studi-UE.zip`. Ogni nuova partita inizia con Tramonto al 50% in tutte le sale.

Compilati editor e gioco Windows Development e superati i 71 test di VoxShow. In lettura `Tools/verifica_studi.py` ha controllato 64 mesh di catalogo e 508 slot di materiali. Sia in `L_Casa` sia in `L_Bivio` ha confermato otto porte con telaio, otto finestre e 32 falde di tenda. Nessuna riscrittura di asset o mappe.

## Multiplayer

`Tools/prova_luci_rete.ps1` avvia un host e un ospite su 127.0.0.1. Dopo il primo giro chiude il processo dell’ospite e ne avvia uno nuovo a partita in corso. Il comando di sviluppo `Vox.ProvaLuciRete` richiede esplicitamente la rete locale, l’indirizzo di loopback e Steam disattivato. Non introduce messaggi di rete per trasferire le luci.

1. L’ospite si posiziona davanti al pannello 01 e richiede una modifica della 02. La richiesta deve essere respinta. Prova e annulla una tinta blu, poi sceglie una tinta e un livello per ciascuna delle otto sale.
2. Il nuovo ospite deve ritrovare le otto regolazioni. L’host cambia di nuovo ogni sala, varia la sola intensità dell’ultima con la rotella e torna a Tramonto con E.
3. Ogni processo controlla a ogni passaggio che le altre sette impostazioni siano invariate. Dopo la dissolvenza legge colore e intensità dei componenti luce di ogni stanza. Lo script confronta gli otto stati e le impronte delle sorgenti ordinate per posizione. Con `-nullrhi` si confrontano i valori della scena, senza disegnare i fotogrammi.

### Esito del 18 dicembre 2026

- Rete locale senza simulazione. 20 confronti su 20 superati. Risultati in `Saved/luci-rete-report.txt`.
- Ritardo di 50 ms e perdita del 2% in uscita, confermati dai registri dei tre processi. 20 confronti su 20 superati. Risultati in `Saved/luci-rete-ritardo-report.txt`.
- Ogni confronto copre gli otto studi con 31 sorgenti regolate per studio. Ogni giro comprende 18 cambi, lo stato iniziale e l’ingresso tardivo. In tutti i cambi le altre sette stanze mantengono le stesse regolazioni e gli stessi valori delle sorgenti.
- L’anteprima è locale fino ad Applica. La verifica riguarda i valori dopo la dissolvenza su due processi di gioco contemporanei sullo stesso PC. Restano fuori il confronto dei fotogrammi, Steam e le partite con otto giocatori simultanei.

## Riproduzione

Dalla radice del progetto, con Blender nel percorso dei comandi. L’importazione selettiva usa i materiali della sala 072 già disponibili. Per una copia senza i materiali si usa la costruzione completa del progetto.

```powershell
blender -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/pannello_luce_blender.py -- hip
./Tools/modelli.ps1 -Modello SM_PannelloLuce,SM_ManopolaLuce -EsportazioniParallele 1 -RiusaMateriali
blender -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/album_pannello_luce.py
./Tools/foto.ps1 -ColoreStudio -Profilo Epic -Risoluzione 2560x1440
./Tools/prova_luci_rete.ps1
./Tools/prova_luci_rete.ps1 -SenzaBuild -ConRitardo
```
