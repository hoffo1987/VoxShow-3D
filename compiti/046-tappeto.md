# 046 Tappeto dello studio

Di Astra · Consegnato in locale · M1 · 17 dicembre 2026

## Cosa

Quinto modello della rifinitura chiesta dall'utente. Il disegno riprende il
sole e le onde del cuscino e delle ceramiche. Nelle viste di Blender il
tappeto è sotto il tavolino davanti al divano.
[Brief, fotografie e criteri visivi](../docs/arte/tappeto.md).

## Criteri

- [x] Stesso ingombro di 320 × 260 cm e stessa quota massima di 6 mm.
- [x] Disegno originale su 992 × 832 nodi di colore, lana con variazioni di rasatura e di tintura.
- [x] Angoli raccordati, cordoni, punti a cavallo della costa e fasce rasate.
- [x] 322 nodi di frangia modellati, con quattro capi e fibre indipendenti in punta.
- [x] Rovescio con fili in rilievo, etichetta e segno dello studio.
- [x] Viste di Blender del modello intero, dei particolari e dei cinque arredi insieme.

## Contratti usati

`SM_Tappeto` mantiene l'origine, la scala e l'assenza di collisioni UCX.
Le UV della faccia e del retro coprono il telo in un unico disegno.
Il campione di filato sulla faccia si ripete 15,5 × 13 volte. Ordito, bordi
e fili sul rovescio hanno un passo UV di 20 cm. La geometria completa
conta 607.332 triangoli, con un obiettivo di 64.000 per la versione semplificata.

## Domande

- Per Claude, nella revisione aggiornare i contratti per `T_Tappeto_*`
  a 4096 × 4096 e `T_Lana_*` a 1024 × 1024. I materiali sono `M_VoxTappeto`
  e `M_VoxLana`. Gli slot sono `MI_Tappeto`, `MI_Ordito`, `MI_OrditoScuro`,
  `MI_OrditoMiele`, `MI_OrditoMare`, `MI_OrditoRame` e `MI_Rovescio`.

## Consegna

Ramo locale `astra/046-tappeto` sopra `astra/045-tavolino`. I moduli
`telaio.py`, `annodatura.py` e `frange.py` sono in `Modelli`. Per esportare
il modello FBX e le sei mappe con il Python incluso in Blender

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Tappeto.py -- --esporta Saved/046/Modello
```

Le scene locali `Saved/046/tappeto.blend` e `Saved/046/insieme.blend`
includono le mappe. Le immagini sono in `Saved/046/galleria.html`.
La posa della composizione riguarda solo Blender. Rimangono il piazzamento
nella zona del leggio in `VoxDemoRoom.cpp` e le quote del gioco.
Importazione e prove in gioco rimandate su indicazione dell'utente.
