# 066 La vetrata fra sala e regia
Di Astra · M1 · 18 dicembre 2026

## Cosa
Ricostruire il divisorio nei due sensi, a quota di sguardo e di mano.
Il [brief e le fonti](../docs/arte/vetrata.md) distinguono l'elemento fisso dalla numerazione e dalla lastra.

## Criteri
- 452 × 26 × 320 cm massimi, lastra 424 × 153 × 1,4 cm centrata a quota 177.
- Nessun traverso in campo, passaggi laterali invariati, legno orientato pezzo per pezzo.
- Posa della guarnizione, tenuta d'angolo, bordo della luce e risvolti visibili in macro.
- Modelli sorgente e galleria interna di fotografie in Blender. Integrazione e collaudo di gioco rinviati.

## Domande
Nessuna.

## Consegna

Ramo locale `astra/066-vetrata`. I [criteri e la costruzione](../docs/arte/vetrata.md)
riportano i riferimenti reali, il verso di montaggio e il trattamento dei materiali.
I file di lavoro e le fotografie rimangono in `Saved/066` nella copia di questo ramo.

| File | Contenuto |
|---|---|
| vetrata.blend | Divisorio su set neutro, parti separabili, 15 mappe incorporate. |
| regia.blend | Punto di vista dalla sala. Il fondale con gli arredi locali comprende 670 oggetti in tutto e 198 mappe incorporate. |
| esploso.blend | Cornici, pressori, viti, guarnizioni e vetro si separano fra i fotogrammi 1 e 61. |
| Modello/SM_Vetrata.fbx | 90.064 triangoli, 658 solidi, 10 materiali e 7 volumi di collisione. |
| Modello/SM_LastraRegia.fbx | 428 triangoli, 1 solido e 1 volume di collisione. |

I due FBX sono stati riletti in Blender. Verificati ingombri, orientamento, chiusura di ogni
corpo e UV prive di triangoli degeneri. Gli unici contatti della lastra a riposo cadono
sugli otto appoggi elastici. L'esploso mostra la composizione e non simula un'operazione
di officina. Le diciture e il numero si cambiano direttamente nelle due curve di testo.
Nove prove del catalogo Python con importatore simulato. Nessun avvio di Unreal.

L'album `galleria.blend` raccoglie 25 viste e accoglie anche i due controcampi
quando sono presenti. `studio.blend` aggiunge le 18 fotografie della porta del 067.
Si aprono nell'editor delle immagini di Blender. Tutti i render sono Cycles.

## Rigenerazione

Da PowerShell nella radice di questa copia, con Blender nel percorso dei comandi.

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Vetrata.py -- --esporta Saved/066/Modello
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Vetrata.py -- --esporta Saved/066/Modello --lastra
blender -b --factory-startup --python-exit-code 1 --python Modelli/vetrata_blender.py -- hip all
blender -b --factory-startup --python-exit-code 1 --python Modelli/vetrata_blender.py -- hip set all
blender -b --factory-startup --python-exit-code 1 --python Modelli/verifica_vetrata.py -- --scene
blender -b --factory-startup --python-exit-code 1 --python Modelli/album_vetrata.py
```

Per i primi tre comandi bastano i sorgenti del ramo. Il set arredato si rigenera con
le copie delle scene elencate nella funzione `assets` di `Modelli/vetrata_blender.py`.
L'opzione `fonti` seguita dal percorso della cartella che contiene queste copie ne modifica
la radice. Le scene già salvate sono autonome. Il parametro `prova` salva esclusivamente
nella sottocartella `Provini`. Per una foto singola sostituire `all` con il nome senza estensione.

Per aggiungere le due viste con la porta e l'album comune, eseguire dopo i comandi
precedenti. Qui le copie dei due rami sono affiancate nelle cartelle di lavoro locali.

```powershell
$porta = (Resolve-Path '../../porta067/VoxShow-3D-astra/Saved/067').Path
blender -b --factory-startup --python-exit-code 1 --python Modelli/vetrata_blender.py -- hip set porta "$porta/porta.blend" dialogo soglia
blender -b --factory-startup --python-exit-code 1 --python Modelli/album_vetrata.py
blender -b --factory-startup --python-exit-code 1 --python Modelli/album_vetrata.py -- "$porta/galleria.blend"
```
