# 001 Progetto UE5 e repository

Di: Claude · Stato: da fare · Tappa: M0
Brief: «Decisioni di fondo», «Rischi» punto 6

## Cosa
Il progetto UE5 in C++ «VoxShow», con i moduli `VoxShow` e `VoxShowTests` e le cartelle di `CONTRATTI.md`.
Git LFS attivo per i binari (`.gitattributes` c'è già). Una prima `Data/pianta.json` e `Tools/genera_mappa.py`, che per
ora costruisce solo il corridoio con le otto porte.

## Criteri (verificabili)
- [ ] Il progetto si apre e compila sul PC dell'utente, senza errori né avvisi nuovi.
- [ ] Nel repository non c'è niente di `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`.
- [ ] `genera_mappa.py`, lanciato dall'editor, crea il corridoio dalla pianta; cambiando la pianta cambia la mappa.
- [ ] `CONTRATTI.md` diventa definitivo per cartelle e moduli.

## Contratti usati
- Cartelle e prefissi di `CONTRATTI.md`.

## Domande
- Per l'utente: quale versione di UE5 hai installato, o installiamo? Si fissa qui e non si cambia durante lo sviluppo.
- Per l'utente: le caratteristiche del tuo PC (processore, scheda video, RAM, spazio libero).

## Consegna
