# 007 Modelli da Blender a Unreal

Di: Claude, poi Astra (decisione 23) · Stato: in corso, da Astra · Tappa: M1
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

**Passato ad Astra il 15 dicembre 2026**, su decisione di Michele: l'integrazione di modelli e personaggio in Unreal la
continua lei. Questo ramo è il punto di partenza. Build, `test.ps1` (24 su 24) e `build.ps1 -Gioco` passano.

Cosa c'è e funziona:
- `Tools/modelli.ps1` (`-Modello X`, `-Tutti`, `-SeServe`).
  - Blender si trova da solo: la variabile `BLENDER`, altrimenti Steam, altrimenti Program Files.
  - Esporta quattro modelli alla volta, poi li importa tutti in un solo giro dell'editor (`Tools/modelli.py`).
  - Rifà un modello quando cambiano il suo script, `comune.py`, `pianta.json`, `modelli.py` o la versione di Blender
    (impronte in `Saved/Modelli/impronte.json`).
  - `build.ps1` lo lancia da solo; `-SenzaModelli` lo salta.
  - Esito per modello in `Saved/Modelli/esito.json`: triangoli, collisioni, misure, slot.
- Porta e telaio veri nella mappa, al posto dei provvisori.
  - Solo per le porte d'ingresso da 110 × 220 cm (`genera_mappa.py`); `AVoxDoor` ha `LeafModel` e `FrameModel`, con
    yaw 90.
  - Test `VoxShow.Modelli.Porta`: vano, lato della maniglia, anta a 90° senza toccare il telaio.
- Personaggio.
  - Le animazioni del manichino di UE5 (ferma, cammina, corre) sono riportate su `SK_Persona` con un IK Retargeter
    fatto da Unreal.
  - Il manichino si copia dal motore in `Content/Characters/Mannequins`, che non va nel repo.
  - Confronto degli scheletri in `Saved/Modelli/scheletri.json`. Mancano metacarpi, ossa di torsione e ossa IK. Le
    prime falangi sono figlie di `hand_*`.
  - `AVoxPuppet` mostra il personaggio con la sua animazione, e la bocca (`UVoxMouthComponent`, forma `BoccaAperta`)
    segue il volume della voce.
  - Livello di prova `/Game/VoxShow/Modelli/Prova/L_ProvaPersonaggio`, con una voce finta in loop.
  - Test `VoxShow.Modelli.Bocca` e `VoxShow.Modelli.Personaggio`: bacino 73–83 cm, piedi a terra, passo alternato.
- Foto: `Tools/foto.ps1 -Modello SM_Leggio` (o `SK_Persona -Animazione Cammina -Tempo 0.5 -Bocca 0.8`) mette il
  modello nel foyer e salva tre foto in `Saved/Foto/<nome>/`.
  - `-Livello <mappa> -ConSuono` fa una foto della mappa e dice quanto si sono aperte le bocche.
  - Con l'audio, nel livello di prova la bocca arriva a 0,97.

Da vedere per Astra:
- **`Modelli/comune.py`.** Ho aggiunto `_bones_in_centimetres()`, chiamata solo per i personaggi. Prima l'osso root
  aveva scala 100 con le ossa in metri, e le animazioni riportate uscivano 100 volte più grandi. Ora la radice ha
  scala 1 e il bacino sta a 85 cm.
- **Materiali.**
  - `Content/VoxShow/Materiali/` è ancora vuota: i modelli usano le istanze fatte dall'importazione col colore di
    Blender.
  - Sui personaggi un materiale senza «Used with Skeletal Mesh» e «Used with Morph Targets» in gioco diventa grigio
    appena la bocca si apre. `modelli.py` riattacca le istanze a una copia del materiale di base in
    `Modelli/Materiali/` coi flag accesi; il test della bocca lo controlla.
  - I materiali veri di `Materiali/` per i personaggi vogliono gli stessi due flag.
- **Bocca e volume.** Unreal misura l'inviluppo dopo il volume del suono. Se la finestra non è davanti, o se un
  giocatore abbassa le voci, la bocca si chiude. L'inviluppo del mixer è anche lento a chiudersi tra le sillabe:
  aperta l'83% del tempo, contro il 20–90% della voce misurata a parte.
  - Per le take, di cui abbiamo il PCM, conviene seguire l'inviluppo calcolato da noi (`FVoxMouthFollower::Envelope`)
    al tempo della riproduzione.
- **Non fatto:** la sezione del `README.md` sull'uso di `modelli.ps1` e `foto.ps1` (oltre alle due opzioni di
  `build.ps1`), le voci di `CONTRATTI.md` su Interchange e conteggio delle collisioni, la riga in `STATO.md`.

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

