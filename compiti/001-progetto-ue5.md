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
- [ ] Provato Unreal MCP di UE 5.9: se Claude può creare e modificare asset e livelli dall'editor, una proposta in
  `DECISIONI.md` su come usarlo (anche per Astra) al posto degli script Python.

## Contratti usati
- Cartelle e prefissi di `CONTRATTI.md`.

## Domande
- Risposto: Unreal Engine 5.9, fissata per tutto lo sviluppo.
- Risposto: i5-14400F, RX 9060 XT 16 GB, 16 GB di RAM DDR5, 175 GB liberi.
- Per Claude: con 16 GB di RAM limita le azioni parallele della compilazione se l'editor è aperto, prima che il PC
  vada in swap.

## Consegna
