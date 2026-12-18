# 062 Diffusori acustici a parete

Di Astra · Pronto in Blender · M1 · 18 dicembre 2026

## Cosa
Rifare SM_Diffrazione per i sei punti della sala. [Brief e riferimenti](../docs/arte/diffrazione.md).

## Criteri
- 225 masselli di tre essenze con fibre orientate lungo il taglio.
- Telaio, intarsi, ferramenta e retro modellati anche per le viste ravvicinate.
- Origine e collisione della stanza conservate. Solo render in Blender.

## Domande
Nessuna.

## Consegna

Ramo locale `astra/062-diffrazione`. Il generatore conserva radice, asse, passo,
sequenza delle profondità e collisione del precedente SM_Diffrazione. Le venature
hanno materiali dedicati e rimangono distinte dalle sostituzioni di tinta del
mobilio in VoxDemoRoom. I 225 pezzi si modificano singolarmente nella scena.

Da PowerShell, con Blender raggiungibile nel PATH e Python con Pillow e NumPy,
eseguire dalla radice del progetto.

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Diffrazione.py -- --esporta Saved/062/Modello
blender -b --factory-startup --python-exit-code 1 --python Modelli/diffrazione_blender.py -- hip all
```

Per la vista comune si carica automaticamente `Saved/063/pannello.blend`
se presente. Se il 063 è su un ramo separato aggiungere il percorso completo
del suo `pannello.blend` dopo `hip all`. La variante `hip scena` ricostruisce
la scena del diffusore e `album` incorpora i render esistenti. In `Saved/062`
si trovano `diffusore.blend` con 15 mappe incorporate, `parete.blend` con
36 mappe e i due pannelli alti 144 cm, `galleria.blend` con 16 viste Cycles.

## Controlli

Rientro in Blender dell'FBX da 63.780 triangoli e 9 materiali. Verificati
385 solidi chiusi, verso delle facce, UV dei triangoli, una collisione e
225 centri di taglio. Ingombro 112 × 19,568 × 112 cm. Riapertura delle scene
con le mappe incorporate e controllo della posizione di ogni perno. Superate
le nove prove Python dell'importatore simulato. La riserva da 22.500 triangoli
andrà controllata all'importazione in Unreal. Solo render Blender come richiesto.
