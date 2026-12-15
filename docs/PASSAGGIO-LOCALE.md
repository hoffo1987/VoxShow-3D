# Passare a una sessione sul PC

Da qui il lavoro continua in una sessione di Claude Code sul PC dell'utente, che può compilare e avviare Unreal Engine.
Dalla sessione nel cloud non resta niente da portare: tutto è su GitHub, in `voxshow-3d` (`main`) e in `voxshow`
(`main`, 0.9.6).

## Prima di aprire la sessione

1. **Git LFS.** In un terminale: `git lfs install` (una volta sola sul PC; se dice che non esiste, installa Git LFS
   da git-lfs.com).
2. **Il repository.** Clona `voxshow-3d` accanto alla cartella di `voxshow`, così la sessione trova il 2D in
   `..\voxshow`:
   `git clone https://github.com/hoffo1987/VoxShow-3D.git`
3. **La sessione.** Apri Claude Code sulla cartella `voxshow-3d`: nell'app desktop, una nuova sessione sulla cartella
   locale; oppure `claude` in un terminale aperto lì.
4. **Il messaggio.** Incolla quello di `MESSAGGIO-SESSIONE-LOCALE.md`, sostituendo il percorso di Unreal se è diverso.

Unreal Engine 5.9 va installato dal launcher di Epic, se non l'hai già fatto. Il resto non serve installarlo prima: Visual Studio e gli strumenti per compilare li controlla la sessione al primo passo, e
ti dice cosa manca.

## Il messaggio da incollare

È in `MESSAGGIO-SESSIONE-LOCALE.md`, nella cartella principale del repository: aprilo, copia tutto e incollalo.
