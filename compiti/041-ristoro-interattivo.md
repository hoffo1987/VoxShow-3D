# 041 Ristoro interattivo

Di Astra · Consegnato · M1 · 17 dicembre 2026

## Cosa

L'utente ha chiesto di separare bottiglie, cibo e oggetti dagli arredi della sala ristoro
per poterli prendere, spostare e lanciare anche nella partita condivisa.

## Criteri

- Conservare forma, posizione iniziale, finiture e disegno delle superfici. Nessuna copia fissa
  del pezzo rimane sul mobile dopo una presa.
- Mirare al singolo pezzo e sfilarlo rispettando gli ostacoli e la profondità del ripiano.
- Applicare i comandi e le regole del 040, inclusi la contesa e l'ingresso a partita in corso.
- Verificare su due processi distinti che i pezzi si sollevino e volino anche per l'altro giocatore.

## Contratti usati

`CONTRATTI.md`, oggetti della sala prove e rete. Stessa mappa, `AVoxHouse` e `AVoxStudioProp`
del 040. Ramo `astra/041-ristoro-interattivo`. Usare la versione 0.0.5 su tutti i PC.

## Inventario

| Arredo | Pezzi | Esempi |
|---|---:|---|
| Banco | 10 | Bibite, vassoio, apribottiglie, fetta d'arancia |
| Vetrina | 31 | Cornetti, maritozzi, crostatine, torta, vassoi, pinza |
| Macchina del caffè | 16 | Tazzine, lattiera, pressino, dosatore |
| Scorte e lavello | 79 | Bottiglie, sifoni, caffè, frutta, piattini, strofinacci |
| Servizio | 32 | Cantucci, arance, tazzine, bustine di zucchero, matita |
| Distributore | 25 | Una presa per ciascuna bottiglia |
| Divani e poltrone | 10 | Cuscini, plaid, borsa, telecomando, cuffie |
| Tavolino | 26 | Cappuccino, mezzi cornetti, mirtilli, occhiali, registratore |
| Stereo | 45 | 42 custodie, vinile, cuffie e radio con scala delle frequenze |
| Calcetto | 1 | Pallina |
| **Totale** | **275** | **305 con gli altri 30 della casa** |

Gli apparecchi installati e gli arredi restano fissi. Le bevande si muovono con il recipiente,
le guarnizioni con il dolce. Le stoviglie, i dolci e i vassoi sono corpi distinti.

## Fisica

L'host convalida la prima superficie raggiunta dalla mira e assegna una sola presa per pezzo.
Ci sono 323 volumi di collisione per i 275 pezzi. Il collo e il corpo di una bottiglia hanno
volumi distinti. La capsula del giocatore usa ingombri larghi, mentre la mano e gli oggetti
trovano i singoli ripiani. Per 182 pezzi la presa nella posizione iniziale comincia con un
movimento guidato, al massimo 0,7 secondi. Da terra la presa è libera.

I piccoli contatti tra vassoio e dolce possono tenere sveglio un corpo a lungo. Dopo 0,65 secondi
entro 0,6 mm e 0,6 gradi, l'host può segnalarne la quiete anche se il supporto lo risveglia tra
due invii. Una presa o un movimento fuori da questa tolleranza riattivano la replica del moto.

## Rigenerazione

`Modelli/Ristoro/loose.py` separa i vertici contrassegnati dai dodici modelli sorgente e
controlla la somma dei triangoli. Ogni pezzo esporta anche i volumi di collisione UCX.
`Tools/modelli.ps1` rigenera e importa insieme il mobile e i figli. Come per gli altri
modelli, gli FBX e i file Unreal ricostruibili restano locali.

Per modificare l'inventario, esportare i modelli interessati con `-SoloEsportazione`, eseguire
`python -B Tools/ristoro_pezzi.py --scrivi` con i dodici elenchi disponibili, poi importare e
ricompilare. Senza `--scrivi` si confrontano gli elenchi con `VoxLoungeItems.inl`.
L'ordine assegna l'identità di rete, quindi deve coincidere su tutti i PC.

## Prove

- `Tools/prova_oggetti.ps1 -Pacchetto -Ristoro -ConFoto` per chinotto, cornetto, granatina,
  cappuccino e disco nelle posizioni di partenza.
- `Tools/prova_oggetti.ps1 -Pacchetto -Tutti` per controllare la raggiungibilità e poi provare
  sollevamento e lancio di ogni oggetto in una corsia libera. Con `-Da` e `-A` si limita il giro.
- `Tools/prova_oggetti.ps1 -Pacchetto -ConRitardo` per contesa, uscita e rientro con rete simulata.

## Risultati

- Blender e importazione Unreal verificati su 13 arredi e 275 pezzi. I 500.466 triangoli
  dei pezzi risultano anche nella geometria di riserva. Tutti i 323 volumi previsti sono presenti.
- Due processi di gioco locali in editor. Il giro in due intervalli (0–30 e 31–304) ha superato
  37 e 279 controlli. Tutti i 305 oggetti erano puntabili dalla posizione di un giocatore.
  La prova sui cinque mobili ha superato 27 controlli, con uno scarto massimo fra le due
  copie di 0,63 mm dopo il ripristino.
- Pacchetto Windows. La prova in un'unica partita ha superato 311 controlli su 311, con
  tutti i 305 punti di presa accessibili e tutti i 305 lanci riconosciuti per indice e modello
  sia dall'host sia dall'ospite. L'ordine dei 275 pezzi coincide con il catalogo.
- Sui cinque mobili, 32 controlli su 32 con le foto dal punto di vista dell'host.
  Sulle prese contese, uscita e rientro, 21 su 21 con 50 ms di ritardo per direzione e
  perdita del 2% in uscita. Le prove sono su processi separati dello stesso PC.
- Sui cinque mobili con `-Ristoro -ConRitardo`, superati 29 controlli su 29. Dopo il
  ripristino, scarti massimi di 0,63 mm e 0,01 gradi. Superati 53 test automatici su 53.
- `Tools/rete.ps1 -Pacchetto -ConVideo` ha superato 90 controlli su 90 alla seconda
  esecuzione. Nella prima, 89 su 90, lo scarto iniziale del video al cinema era di −201 ms
  rispetto all'audio. Nella seconda, −116 ms e +37 ms nelle due proiezioni, con la stessa
  soglia di 150 ms. Il codice del cinema non è cambiato.

## Consegna

Versione Windows 0.0.5 in `Saved/Pacchetto/Windows` e `Saved/VoxShow-3D-0.0.5.zip`.
Verificati i 769 riferimenti del gioco con la sola mappa `L_Casa`, inclusi i 275 pezzi nuovi.
Tutti i 49 file dello ZIP coincidono per dimensione e CRC con l'installazione di prova.
La 0.0.4 resta in `Saved/Pacchetto-0.0.4`.

La mano usa la posa di presa del 040. Con la tazza e il cornetto alcune dita possono
intersecare leggermente la superficie. Il contenuto si sposta insieme al recipiente.
Da provare con i giocatori su PC diversi via Steam.
