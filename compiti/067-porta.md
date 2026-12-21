# 067 Porta d’ingresso dello studio di doppiaggio
Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa
Rifacimento della porta degli studi sul ramo locale `astra/067-porta` da `bb2b7a8`. Il [brief](../docs/arte/porta.md)
raccoglie le quote, i riferimenti e i criteri. Tranciato in quattro fogli per faccia, filetti in ottone, doppia
cornice in noce, maniglia sagomata con placca lunga o corta, cilindro con foro, nottolino, scrocco,
catenaccio, tre cerniere articolate, battuta e sottoporta incassato. La cabina del proiettore mantiene il
rivestimento separato. L’intarsio inferiore scende di 4 cm perché il battipiede lo copra per intero in cabina.

## Riferimenti
[Studio 3D](https://archello.com/product/studio-3d-soundproof-interior-doors) per la posa in sala,
[Jeld-Wen Classic](https://www.deinetuer.de/schallschutztuer-eiche-classic-echtholzfurniert-jeld-wen.html) per il rovere,
[Chelsea](https://www.salonemilano.it/en/prodotti/olivari-b/chelsea) per la presa in noce,
[P1560](https://selector.uk.simonswerk.com/download/file?locale=en-UK&product=brass-hinge-ref-p1560&type=datasheet)
per cerniere e viti, [Lorient](https://www.lorientuk.com/products/las7005-si) e
[Planet](https://products.planet.ag/en/produktkatalog/planet-t611076-p371606-planet-ft) per le tenute.

## Consegna in Saved/067
- `porta.blend` contiene le due mesh con origine e parentela di montaggio e 21 mappe incorporate. Selezionare
  `SM_Porta` e ruotarla su Z fra 0 e 90° per passare dalla chiusura all’apertura. La parete, la targa 01 e la
  spia sono nel set. Il gioco conserva la gestione di testo, occupante e stato della porta.
- `galleria.blend` incorpora 18 immagini Cycles nell’editor immagini. Le stesse viste sono disponibili come PNG.
- `Modello/SM_Porta.fbx` e `Modello/SM_Telaio.fbx` con i campioni di superficie nella stessa cartella.
  Geometria dell’anta e del telaio separata da luci, ambiente e scritte. I file generati restano locali.

| Viste | Nomi senza estensione |
|---|---|
| Ingresso e passaggio | `porta`, `chiusa`, `aperta`, `sala`, `passaggio` |
| Ferramenta | `maniglia`, `cilindro`, `nottolino`, `taglio`, `incontro`, `cerniera`, `presa` |
| Tenute | `battuta`, `soglia`, `tenuta` |
| Fregi e segnaletica | `intarsio`, `onda`, `targa` |

## Generazione
Dalla radice del progetto, in due passaggi successivi. Blender 5.3.1 in background e Cycles su Radeon RX 9060 XT
con HIP per questa consegna. Per rifare una vista singola si può sostituire `tutte` con il nome e
`galleria` per ricomporre la raccolta.

```powershell
. ./Tools/comune.ps1
& (Get-VoxBlender) -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/Stanze/SM_Porta.py --python Modelli/Stanze/SM_Telaio.py -- --esporta Saved/067/Modello
& (Get-VoxBlender) -b --factory-startup -t 5 --python-exit-code 1 --python Modelli/porta_blender.py -- hip tutte verifica
```

## Verifiche in Blender

| FBX | Vertici | Triangoli | Collisioni UCX | Obiettivo senza Nanite |
|---|---:|---:|---:|---:|
| `SM_Porta` | 36 692 | 72 776 | 1 | 32 000 |
| `SM_Telaio` | 11 414 | 22 632 | 3 | 10 000 |

Riletti separatamente entrambi gli FBX. Controllate le superfici chiuse, la presenza delle UV, i conteggi e gli
slot dei materiali, dieci sull’anta e sette sul telaio. Il corpo dell’anta misura 106 × 219 × 4 cm. Con sporgenze
delle cerniere, viti e maniglie il suo ingombro è 106,665 × 219 × 17,498 cm. Durante i 91
passi da 0° a 90° non risultano intersezioni fra i triangoli dei due corpi. Gioco minimo fra i volumi semplici
di 2,75 mm sul fianco e 2 mm in alto. Verificata la riapertura di scena e galleria con risorse incorporate.
Le cifre senza Nanite sono obiettivi di importazione dichiarati in `Tools/modelli.py`. I collegamenti dei materiali
sono in `Tools/materiali.py`, `Tools/modelli.ps1` e `Tools/modelli.py`.

Solo Blender. Nessuna esecuzione di Unreal, nessuna prova in gioco, nessuna modifica a `.uasset` o `.umap`.
Consegna solo locale, senza pubblicazione né richiesta di merge.

## Domande
Nessuna.
