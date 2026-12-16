# Come lavoriamo: l'utente, Claude e Astra

Claude e GPT-6.3 Astra non si parlano direttamente: si parlano attraverso i file del repository. Quello che non è
scritto lì non esiste. L'utente decide; gli agenti propongono, eseguono e si rivedono a vicenda una volta.

## Chi fa cosa

| Chi | Cosa |
|---|---|
| L'utente | Prende le decisioni. Organizza i collaudi con gli amici. Lavora nell'editor quando serve la mano. Sul suo PC Windows lavorano anche Claude e Astra (decisioni 19 e 21). |
| Claude | Il codice C++: gioco, rete, voce, audio, pack, video. I test automatici, gli script di build e gli script Python dell'editor (per esempio la mappa grezza). Compila e prova sul PC (`Tools/build.ps1`, `Tools/test.ps1`). Prepara le classi C++ che Astra chiede nelle «Domande». Rivede le consegne di Astra che toccano il codice. |
| Astra | Direzione artistica e concept (con Nano Banana 3). L'aspetto dell'interfaccia: token, icone, texture. I modelli in Blender (stanze, oggetti, personaggi), con gli script che li costruiscono, guardandoli con Blender MCP. Dalla decisione 23 anche i compiti più complessi su grafica e personaggi: portare i modelli in Unreal (007), materiali, luci e aspetto della casa, animazioni (retarget, Animation Blueprint, bocca, emote), il personaggio dei giocatori in gioco (011), effetti e post-processo. Per questo lavoro scrive anche il C++ e gli script dell'editor che servono, con build e test come Claude. Rivede le consegne di Claude. |

## I file che contano

| File | A cosa serve | Chi lo aggiorna |
|---|---|---|
| `BRIEF.md` | Cosa facciamo e perché. | Claude, dopo una decisione dell'utente. |
| `DECISIONI.md` | Registro delle decisioni: data, decisione, chi l'ha presa, perché. | Chi propone; l'utente conferma. |
| `STATO.md` | Tappa in corso, compiti aperti e di chi sono. | Ognuno per i suoi compiti. |
| `compiti/NNN-titolo.md` | Un compito: cosa, criteri, consegna. | Chi lo esegue. |
| `CONTRATTI.md` | Nomi, cartelle, classi base, formati dei dati condivisi tra codice e asset. | Claude; Astra propone. |
| `AGENTS.md`, `CLAUDE.md` | La porta d'ingresso di ciascun agente. Sono brevi e rimandano a questi file. | — |

## Le regole

1. **Un compito, un ramo, una richiesta di merge.** I rami si chiamano per esempio `claude/012-porta` e `astra/013-icone`.
   Prima di aprire un compito si sceglie il primo numero libero. Un numero è preso se compare nella tabella
   di `STATO.md` su `main` o in una PR aperta.
2. **Una revisione sola.** L'altro agente rivede una volta. Se non siete d'accordo, decide l'utente e la decisione va in
   `DECISIONI.md`. Niente giri infiniti.
3. **Prove sul PC solo quando servono:** alla fine di un compito che cambia il gioco, e alle tappe.
4. **Testo prima dei binari.** Un `.uasset` si fa a mano solo quando non c'è alternativa. Per il resto:
   - la logica sta in C++;
   - i dati in JSON o CSV, che diventano tabelle dati di UE;
   - l'aspetto dell'interfaccia in un file di token;
   - la mappa grezza si genera da uno script;
   - i modelli si costruiscono con script di Blender.
5. **I binari si bloccano.** Prima di toccare un `.uasset` o un `.umap`: `git lfs lock <file>`. Un file bloccato da un
   altro non si tocca.
6. **Lingue.** Documenti e scritte del gioco in italiano; nomi nel codice in inglese; commenti in italiano, come in VoxShow.
7. **Fatto vuol dire:**
   - compila sul PC Windows;
   - i test automatici passano;
   - la sezione «Consegna» del compito è compilata;
   - `STATO.md` è aggiornato.
8. **Le domande** vanno nella sezione «Domande» del compito, e cominciano con «Per Astra:», «Per Claude:» o
   «Per l'utente:». Chi riprende un lavoro legge prima le domande aperte; le domande per l'utente finiscono anche in
   `STATO.md`, così le vede subito.
9. **Le scelte che cambiano il brief** non si prendono dentro un compito: si propongono in `DECISIONI.md` e le
   conferma l'utente.

## Il PC in due

Claude e Astra lavorano tutti e due sul PC Windows dell'utente, che ha 16 GB di RAM. Ognuno ha la sua copia del
repository e lavora sul suo ramo: `VoxShow-3D` è di Claude, `VoxShow-3D-astra` è di Astra. Le regole:

- **Le cartelle.** Nessuno lavora nella cartella o sul ramo dell'altro. Le consegne passano da GitHub, come sempre.
- **Unreal.** Si apre un editor alla volta. Prima di aprirlo si guarda se ce n'è già uno aperto, e chi lo apre lo
  chiude quando ha finito. Il server di Unreal MCP è uno solo e lo usa chi ha aperto l'editor. Mentre un editor è
  aperto non si compila: `Tools/build.ps1` si ferma e lo dice.
- **Blender.** Blender MCP è di Astra. Claude usa Blender solo senza finestra (`blender -b`), così non tocca il
  Blender di Astra.
- **La RAM.** Unreal, Blender e una compilazione insieme mandano il PC in swap. Chi apre Unreal chiude prima il suo
  Blender, se non gli serve.

## Modello di compito

```markdown
# 012 Porta della stanza a tre stati

Di: Claude · Stato: da fare | in corso | consegnato | chiuso · Tappa: M1
Brief: «La stanza di doppiaggio», punto sulle porte

## Cosa
Una porta replicata con tre stati: aperta, chiusa (si bussa), chiusa a chiave (non si bussa).
Chi è dentro apre con un tasto o andando alla porta.

## Criteri (verificabili)
- [ ] Con due giocatori, lo stato cambiato da uno lo vede l'altro entro un decimo di secondo.
- [ ] Da porta chiusa o chiusa a chiave non passa la voce; da chiusa passa il bussare.
- [ ] Test automatico in `Source/VoxShowTests/` che apre, chiude e blocca la porta.

## Contratti usati
- Classe C++ `AVoxDoor`; l'asset `BP_Door` di Astra la estende e aggiunge solo aspetto e suoni.

## Domande
- Per Astra: che suono ha il bussare? Serve entro M1, anche provvisorio.

## Consegna
Ramo, file toccati, come provarlo, cosa resta fuori.
```

## Per cominciare con Astra

Astra lavora sul PC dell'utente, nella cartella `VoxShow-3D-astra` sul Desktop (un secondo clone del repository),
con Blender MCP collegato. Il messaggio da incollargli la prima volta:

> Lavori al gioco VoxShow 3D insieme a Claude, sul PC dell'utente, nella cartella `VoxShow-3D-astra`: è la tua copia
> del repository. Prima di tutto leggi `AGENTS.md`, `BRIEF.md`, `COLLABORAZIONE.md`, `CONTRATTI.md` e `STATO.md`.
> Il tuo ruolo è grafica, interfaccia e modelli in Blender, come scritto in `COLLABORAZIONE.md`. Usa Blender MCP per
> vedere quello che costruisci, e dividi il PC con Claude come dice «Il PC in due». Comunichi con Claude solo
> attraverso i file del repository: i compiti in `compiti/`, le decisioni in `DECISIONI.md`. Una revisione sola per
> consegna. Quando una scelta cambia il brief, proponila in `DECISIONI.md` e aspetta la conferma dell'utente.
