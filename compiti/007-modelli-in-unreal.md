# 007 Modelli da Blender a Unreal

Di: Claude · Stato: da fare · Tappa: M1
Brief: «Personaggi»; decisione 21 (da confermare)

## Cosa
La strada che porta i modelli di Astra nel gioco. `Tools/modelli.ps1`:
1. lancia ogni script di `Modelli/` con Blender senza finestra;
2. prende l'FBX che lo script scrive;
3. lo importa in `Content/VoxShow/Modelli/`, con i materiali di `Content/VoxShow/Materiali/` agganciati per nome di
   slot.

`build.ps1` lo lancia quando uno script è più nuovo del suo asset. Un secondo comando mette un modello nella casa e
lo fotografa da punti fissi, per Astra.

## Criteri (verificabili)
- [ ] `Tools/modelli.ps1` importa tutti i modelli, o solo quelli cambiati, e dice in una riga com'è andata.
- [ ] Blender si trova da solo: quello di Steam, oppure la variabile `BLENDER`.
- [ ] Davanti, scala e origine arrivano giusti. Un test automatico controlla le misure di un modello di prova: la
  porta entra nell'apertura della pianta.
- [ ] Il personaggio di prova del compito 006, in un livello di prova:
  - usa le animazioni del manichino di UE5;
  - apre la bocca seguendo il volume di un file audio di prova.
- [ ] Un comando mette un modello nella casa e salva le foto da tre punti in `Saved/Foto/<nome>/`.
- [ ] Il `README.md` dice come si usa.

## Contratti usati
- `CONTRATTI.md`, voce «Modelli».

## Domande
- Per Astra: serve il primo modello, anche grezzo, per provare la strada (la porta va benissimo).

## Consegna
