# Modelli e animazioni della prima serata

Ricognizione del [compito 006](../../compiti/006-modelli.md) aggiornata al 18 dicembre 2026.
I prezzi indicano la spesa aggiuntiva per procurarsi modelli e animazioni con gli strumenti
già disponibili sul PC. Nessun acquisto effettuato.

## In partita

| Risorsa e fonte | Uso | Provenienza o licenza | Spesa |
|---|---|---|---:|
| [Ingresso](../../Modelli/Ingresso/), [ali](../../Modelli/Ali/), [stanze](../../Modelli/Stanze/) e [ristoro](../../Modelli/Ristoro/) | Architettura, arredi e oggetti, inclusi i [275 pezzi mobili del ristoro](../../compiti/041-ristoro-interattivo.md) | Modelli originali di VoxShow generati con gli script Blender del progetto | 0 € |
| [Doppiatore 03](../../Modelli/Personaggi/SK_Persona.py) | Corpo, abiti, scheletro a 56 ossa e forme del viso | Modello originale di VoxShow, [compito 007](../../compiti/007-modelli-in-unreal.md) | 0 € |
| [Movimento](../../Source/VoxShow/Private/Character/VoxLocomotion.cpp) e [mimica](../../Source/VoxShow/Private/Character/VoxMouth.cpp) | Passo, corsa, salto, frenata, sguardo e bocca di chi parla | Animazioni originali di VoxShow, [decisione 24](../../DECISIONI.md#24-gesti-e-passo-originali-del-doppiatore-03) | 0 € |
| Forme di base di Unreal [per il personaggio](../../Source/VoxShow/Private/Game/VoxCharacter.cpp) e [per il video](../../Source/VoxShow/Private/Scene/VoxScreen.cpp) | Fondo del nome, segnaposto se manca il corpo e superficie del video | `/Engine/BasicShapes`, incluse in Unreal Engine 5.9, [licenza Epic](https://www.unrealengine.com/eula/unreal) | 0 € |

## Per le prove

| Risorsa e fonte | Uso | Provenienza o licenza | Spesa |
|---|---|---|---:|
| [Manichino Manny](../../Tools/modelli.ps1) e [12 animazioni di riferimento](../../Tools/modelli.py) | Confronto degli scheletri e trasferimento delle pose per il pupazzo di prova, le [foto](../../Source/VoxShow/Private/Character/VoxPhoto.cpp) e i test | Modelli di progetto inclusi in Unreal Engine 5.9, [licenza Epic richiamata nel 017](../../compiti/017-movimento-03.md#contratti-usati) | 0 € |

Gli script leggono `SKM_Manny_Simple` e le clip da `Templates/TemplateResources/High/Characters`.
Le dodici clip comprendono riposo, cammino e corsa in quattro direzioni ciascuno, salto,
caduta e atterraggio. Le copie adattate allo scheletro del 03 finiscono nella cartella
`Personaggi/Animazioni`, inclusa nella [preparazione del pacchetto](../../Config/DefaultGame.ini).
In partita [AVoxCharacter](../../Source/VoxShow/Private/Game/VoxCharacter.cpp) usa
`UVoxLocomotion`, che calcola la posa a partire dal movimento del giocatore.

## Proposta di spesa

**0 € per M1.** Continuare con i modelli del progetto, le pose originali del 03 e i riferimenti
già disponibili in Unreal per le prove. Il budget per eventuali acquisti successivi resta da decidere.
