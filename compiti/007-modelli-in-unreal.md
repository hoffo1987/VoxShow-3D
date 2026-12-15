# 007 Modelli da Blender a Unreal

Di: Claude · Stato: da fare · Tappa: M1
Brief: «Personaggi»; decisione 21 (da confermare)

## Cosa
La strada che porta i modelli di Astra nel gioco. `Tools/modelli.ps1`:
1. lancia ogni script di `Modelli/` con Blender senza finestra;
2. prende l'FBX che lo script scrive;
3. lo importa in `Content/VoxShow/Modelli/`, con i materiali di `Content/VoxShow/Materiali/` agganciati per nome di
   slot.

`build.ps1` lo lancia quando un modello è più vecchio di un file da cui dipende:
- il suo script;
- `Modelli/comune.py`, che tutti gli script usano;
- `Data/pianta.json`, per i modelli che ne prendono le misure, come la porta. Nel dubbio vale per tutti: rifare un
  modello costa poco, una porta vecchia dopo un cambio della pianta no.

Lancia solo gli script dei modelli (`SM_*.py`, `SK_*.py`): `comune.py` non è un modello e non si esporta. Un secondo
comando mette un modello nella casa e lo fotografa da punti fissi, per Astra.

## Criteri (verificabili)
- [ ] `Tools/modelli.ps1` importa tutti i modelli, o solo quelli cambiati, e dice in una riga com'è andata.
- [ ] Blender si trova da solo: quello di Steam, oppure la variabile `BLENDER`.
- [ ] Davanti, scala e origine arrivano giusti. Un test automatico con la porta (`SM_Porta` e `SM_Telaio`):
  - il telaio riempie il vano della pianta;
  - la maniglia è dal lato giusto;
  - l'anta ruotata di 90° sul suo cardine non trascina il telaio.
- [ ] Cambiare `Data/pianta.json` o `Modelli/comune.py` rifà i modelli che ne dipendono.
- [ ] Il personaggio di prova del compito 006, in un livello di prova:
  - usa le animazioni del manichino di UE5;
  - apre la bocca seguendo il volume di un file audio di prova.
- [ ] Un comando mette un modello nella casa e salva le foto da tre punti in `Saved/Foto/<nome>/`.
- [ ] Il `README.md` dice come si usa.

## Contratti usati
- `CONTRATTI.md`, voce «Modelli».

## Domande
- Per Astra: serve il primo modello, anche grezzo, per provare la strada (la porta va benissimo). Arrivati anta e
  telaio in `astra/006-modelli` (PR #5).

## Consegna

## Dalla revisione di Astra della proposta 21 (PR #3)

Recepite le due precisazioni, il 15 dicembre 2026:
- **Misure e origine.** In `CONTRATTI.md`, voce «Modelli», ci sono adesso:
  - la differenza tra il vano (110 × 220 cm) e l'anta (106 × 219 × 4 cm, a 0,5 cm da terra);
  - `SM_Porta` con l'origine sotto il cardine sinistro visto dal corridoio;
  - `SM_Telaio` separato e fisso, centrato a terra;
  - un FBX per script.

  Il test del criterio 3 controlla il vano, il lato della maniglia e l'anta ruotata di 90°.
- **Rigenerazione.** Un modello si rifà anche quando cambiano `Data/pianta.json` o `Modelli/comune.py`. Il
  generatore lancia solo gli script dei modelli.

La domanda in `STATO.md` sulla copia di Astra è superata: la toglie il ramo di Astra del 005, che aggiorna anche
quelle righe. Così non entriamo in conflitto.

