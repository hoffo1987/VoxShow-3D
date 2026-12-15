# Stato

Tappa in corso: **M0 Fondamenta** (16–18 dicembre). Prossima: **M1 Prima serata**, entro il 31 dicembre.

| Compito | Di | Stato |
|---|---|---|
| 001 Progetto UE5 e repository | Claude | consegnato: ramo `claude/001-progetto-ue5`, da rivedere |
| 002 Steam in sviluppo e lobby su invito | Claude | da fare |
| 003 Build e test automatici sul PC | Claude, utente | da fare |
| 004 Prototipo della voce spaziale | Claude | da fare |
| 005 Direzione artistica e token dell'interfaccia | Astra | in corso su `astra/005-arte-token` ([#4](https://github.com/hoffo1987/VoxShow-3D/pull/4)), ricevuti i quattro concept iniziali, poi l’utente ha scelto la variante artigianale 03 per il 006 |
| 006 Modelli: stanze, oggetti, personaggi | Astra | in corso su `astra/006-modelli` ([#5](https://github.com/hoffo1987/VoxShow-3D/pull/5)), 17 statici invariati, doppiatore 03 rifinito con collo continuo, palpebre e mani articolate. Per il 007 reimportare solo `SK_Persona` con le 32 forme facciali. La simulazione del cardigan resta in Blender. |
| 007 Modelli da Blender a Unreal | Claude | da fare: parte con il primo modello di Astra |

## Aspetta l'utente

- Il modello del PC più debole del gruppo.
- Il genere della musica per corridoio e ristoro.
- Le proposte 1–11 e 13–18 in `DECISIONI.md`. Confermate la 20 e la 21, che sostituisce la 12.
- Il budget per gli asset pronti, o tutto gratuito (compito 006).
- Facoltativo, Visual Studio 2026: in Visual Studio Installer, «Modifica», «Singoli componenti», aggiungere
  «MSVC v14.50» per x64/x86 e la sua ATL. Toglie l'avviso «compilatore non preferito» di UE 5.9 (la 14.52 che c'è
  compila lo stesso). L'installer segna Visual Studio come incompleto: un «Ripristina» lo sistema.
- Dove stanno i file binari: la quota gratuita di Git LFS su GitHub è piccola per un progetto UE5. Va controllata
  prima di caricare gli asset.
