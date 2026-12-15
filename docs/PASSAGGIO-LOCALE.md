# Passare a una sessione sul PC

Da qui il lavoro continua in una sessione di Claude Code sul PC dell'utente, che può compilare e avviare Unreal Engine.
Dalla sessione nel cloud non resta niente da portare: tutto è su GitHub, in `voxshow-3d` (`main`) e in `voxshow`
(`main`, 0.9.6).

## Prima di aprire la sessione

1. **Git LFS.** In un terminale: `git lfs install` (una volta sola sul PC; se dice che non esiste, installa Git LFS
   da git-lfs.com).
2. **Il repository.** Clona `voxshow-3d` accanto alla cartella di `voxshow`, così la sessione trova il 2D in
   `..\voxshow`:
   `git clone https://github.com/hoffo1987/voxshow-3d.git`
3. **La sessione.** Apri Claude Code sulla cartella `voxshow-3d`: nell'app desktop, una nuova sessione sulla cartella
   locale; oppure `claude` in un terminale aperto lì.
4. **Il messaggio.** Incolla quello qui sotto, sostituendo il percorso di Unreal se è diverso.

Non serve installare altro prima: Visual Studio e gli strumenti per compilare li controlla la sessione al primo passo, e
ti dice cosa manca.

## Il messaggio da incollare

> Questo è il repository di VoxShow 3D. Prima leggi CLAUDE.md, AGENTS.md, BRIEF.md, COLLABORAZIONE.md, CONTRATTI.md,
> STATO.md, DECISIONI.md e i compiti in compiti/. Il VoxShow 2D da cui si porta la logica è in ..\voxshow, sul main
> (0.9.6).
>
> Sei sul mio PC Windows: i5-14400F, RX 9060 XT 16 GB, 16 GB di RAM DDR5, 175 GB liberi. Unreal Engine 5.8.4 è in
> C:\Program Files\Epic Games\UE_5.8.
>
> Comincia dal compito 001. Per prima cosa controlla che ci siano Visual Studio e gli strumenti che UE 5.8 vuole per il
> C++, e dimmi cosa installare se manca qualcosa. Poi crea il progetto, compilalo e aggiorna il compito e STATO.md.
> Subito dopo fai il 003 (build e test automatici), così da lì in poi compili e provi da solo. Chiedimi solo quello che
> non puoi scoprire da solo, e niente giri di prove infiniti.
