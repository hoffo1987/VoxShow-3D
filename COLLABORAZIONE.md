# Come lavoriamo: l'utente, Claude e Astra

Claude e GPT-6.3 Astra non si parlano direttamente: si parlano attraverso i file del repository. Quello che non è
scritto lì non esiste. L'utente decide; gli agenti propongono, eseguono e si rivedono a vicenda una volta.

## Chi fa cosa

| Chi | Cosa |
|---|---|
| L'utente | Prende le decisioni. Compila e prova sul suo PC Windows (finché la cartella del progetto non è collegata a Claude con Remote Control). Organizza i collaudi con gli amici. Lavora nell'editor quando serve la mano. |
| Claude | Il codice C++: gioco, rete, voce, audio, pack, video. I test automatici, gli script di build e gli script Python dell'editor (per esempio la mappa grezza). Rivede le consegne di Astra che toccano il codice. |
| Astra | Direzione artistica e concept (con Nano Banana 3). L'aspetto dell'interfaccia: token, icone, texture. La scelta degli asset pronti (personaggi, oggetti, animazioni). Rivede le consegne di Claude. |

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
2. **Una revisione sola.** L'altro agente rivede una volta. Se non siete d'accordo, decide l'utente e la decisione va in
   `DECISIONI.md`. Niente giri infiniti.
3. **Prove sul PC solo quando servono:** alla fine di un compito che cambia il gioco, e alle tappe.
4. **Testo prima dei binari.** Un `.uasset` si fa a mano solo quando non c'è alternativa. Per il resto:
   - la logica sta in C++;
   - i dati in JSON o CSV, che diventano tabelle dati di UE;
   - l'aspetto dell'interfaccia in un file di token;
   - la mappa grezza si genera da uno script.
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

Il messaggio da incollare ad Astra la prima volta, con il link al repository:

> Lavori al gioco VoxShow 3D insieme a Claude. Prima di tutto leggi `AGENTS.md`, `BRIEF.md`, `COLLABORAZIONE.md`,
> `CONTRATTI.md` e `STATO.md`. Il tuo ruolo è grafica e interfaccia, come scritto in `COLLABORAZIONE.md`. Comunichi con Claude solo
> attraverso i file del repository: i compiti in `compiti/`, le decisioni in `DECISIONI.md`. Una revisione sola per
> consegna. Quando una scelta cambia il brief, proponila in `DECISIONI.md` e aspetta la conferma dell'utente.
