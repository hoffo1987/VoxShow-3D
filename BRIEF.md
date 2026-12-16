# VoxShow 3D: brief

Versione 1, 15 dicembre 2026. Viene dalle risposte al questionario (69 su 70: la 53, sulle lingue, è rimasta vuota).
Le scelte che erano «Decidi tu», e quella mancante, sono segnate **[proposta]**: valgono finché l'utente non le cambia.
I numeri tra parentesi, come (q36), rimandano alla domanda del questionario.

I percorsi come `src/main/media.js` sono del repository `hoffo1987/voxshow`, il VoxShow 2D da cui si parte.

## In una frase

VoxShow diventa un party game 3D in prima persona per 2–8 amici. Ognuno doppia le sue battute in una stanza tutta sua
lungo un corridoio; chi ha finito va a trovare chi doppia ancora, o si rilassa in sala ristoro; alla fine l'host porta il
rullo al proiettore e tutti guardano il risultato insieme, in un cinema vero. Divertente e coinvolgente (q5), mai
competitivo e mai un gioco per sconosciuti (q6).

## Obiettivo di fine dicembre

Le tre cose senza cui la prima versione non vale niente (q67):

1. la mappa funzionante e ben collegata;
2. la chat vocale ben integrata;
3. le funzioni base di VoxShow 2D: doppiare almeno una clip, senza bug.

Possono aspettare (q68): i collezionabili, i dettagli delle decorazioni, la personalizzazione dei personaggi.
Tutto il resto è nelle tappe, in fondo.

## Decisioni di fondo

| Tema | Decisione |
|---|---|
| Nome | VoxShow (q1). La versione Electron di oggi resta come modalità leggera, separata (q4). |
| Pubblico | Prima il gruppo di amici, poi Steam (q2), passando dall'Early Access (q3). |
| Con chi si gioca | **[proposta]** Solo con gli amici, su invito: niente stanze pubbliche né matchmaking (q58, coerente con q6). |
| Engine | Unreal Engine 5 (q64), con la logica in C++. Gratis fino a 1 milione di dollari di ricavi, poi il 5%. |
| Sistemi | Solo Windows (q63). |
| Online | **[proposta]** Steam, gratis e senza server nostri (q62). Lobby su invito; l'host fa da server (listen server); il traffico passa dal relay di Valve (plugin SteamSockets di UE5), quindi niente porte da aprire e niente Hamachi. In sviluppo si usa l'App ID di prova di Steam (480). L'App ID vero (100 $, che Valve restituisce dopo i primi 1.000 $ di vendite) serve per l'uscita e per il Workshop. |
| PC di riferimento | Un PC fisso di qualche anno fa (q66). **[proposta]** 60 fps a 1080p, dettagli medi, su una scheda della classe GTX 1660 o RX 580. Da confermare con il PC più debole del gruppo. |
| Lingue | **[proposta]** Italiano all'uscita (q53 vuota). Tutte le scritte stanno nelle tabelle di traduzione di UE fin dal primo giorno, così l'inglese è solo una traduzione. |
| Stile Kawaii | Si toglie (q51). |
| Pack | Compatibilità con i pack di The Choicer Voicer obbligatoria (q54), Workshop nostro dal lancio (q55). |
| PC di sviluppo | Windows fisso: i5-14400F, RX 9060 XT 16 GB, 16 GB di RAM DDR5, 175 GB liberi, Unreal Engine 5.9. Con 16 GB di RAM la compilazione C++ di UE è al limite: si chiude il resto durante le build, e se diventa lenta si passa a 32 GB. |
| Squadra | L'utente decide, compila e prova sul suo PC Windows fisso (q9). Claude scrive il codice, GPT-6.3 Astra cura grafica e interfaccia (q8), Nano Banana 3 fa i concept (q7). Gli amici collaudano di sera, a volte il pomeriggio, sempre nel weekend (q10). Come si lavora insieme: `COLLABORAZIONE.md`. |
| Scadenza | Nessuna rigida; qualcosa di decente entro fine mese (q11). |

## La serata

1. **Foyer.** Si entra dal foyer (q17). Chi arriva a serata iniziata entra e guarda da spettatore fino alla scena dopo (q15).
2. **Le stanze.** Ognuno sceglie una porta libera (q19). La targhetta prende il suo nome e la stanza si veste con la sua
   personalizzazione salvata (q26).
3. **La scena.** L'host la sceglie dal computer della sua stanza (q43), come in VoxShow.
   **[proposta]** Può mettere più scene in scaletta, come oggi; si gioca una scena alla volta (q14).
4. **Il cast.** Ognuno indica i personaggi che preferisce dal computer della sua stanza, e l'host assegna (q18).
5. **Il doppiaggio.** Tutti doppiano nello stesso momento, ognuno solo le sue battute. Nella propria stanza la clip suona
   con le voci originali degli altri personaggi (q20). Le take si rifanno quante volte si vuole (q21). La durata dipende
   dalla scena (q13): l'host può mettere un timer, e allo scadere le battute mancanti restano originali (q24).
6. **Chi ha finito** fa quello che vuole: gira, va a trovare chi doppia ancora, va in sala ristoro (q22).
7. **Il montaggio.** Ogni take arriva all'host appena è inviata. Quando l'host le ha tutte, nella stanza del proiettore
   compare il rullo. Il montaggio non produce un file: ogni PC suona video e take a tempo, come il Guarda di VoxShow.
8. **Il rullo.** Lo va a prendere l'host e lo monta sul proiettore (q23); gli altri scendono al cinema. La proiezione parte
   solo quando ogni PC ha tutte le take: il tragitto copre il tempo dei trasferimenti.
9. **La proiezione.** Al cinema, al buio. L'host decide se le voci restano aperte o se si reagisce solo con le emote (q38).
10. **Dopo.** Si rivede, si passa alla scena dopo o si torna in sala ristoro (q25). Il doppiaggio si salva come nella
    Cineteca e si può esportare in video (q59).

«Doppia da solo» resta: è la stessa casa, vuota, senza rete (q16).

## La mappa

Un piano solo, con il cinema sotto la stanza del proiettore (q41):

`Sala ristoro ← corridoio lungo, otto stanze, foyer a metà → stanza del proiettore → scale → cinema`

| Luogo | Cosa c'è | Luce |
|---|---|---|
| Foyer | **[proposta]** A metà corridoio, con l'ingresso: da lì si vedono sia il ristoro sia il proiettore. | Accesa |
| Corridoio | Otto porte, quattro per lato, con targhetta e luce ON AIR; le finestre delle stanze; musica (q39). | Soffusa |
| Stanza di doppiaggio | Schermo, leggio con il copione, microfono, luce ON AIR, computer, poltrona, poster dei film doppiati, finestra sul corridoio (q27). | Soffusa, con interruttori |
| Sala ristoro | Divani, distributori, minigiochi, una TV con lo stato degli altri (q42); musica (q39). | Accesa |
| Stanza del proiettore | Il proiettore, il punto dove compare il rullo, le scale per il cinema. | Soffusa |
| Cinema | Grande schermo e poltrone. | Buio durante la proiezione |
| Più avanti | Una stanza segreta, un esterno (q44). | — |

**Ambientazione (q40).** Un palazzo moderno, ma con l'anima di VoxShow: luci soffuse e calde nel corridoio e nelle
stanze, cinema al buio quando parte il doppiaggio finito, sala ristoro illuminata. Le luci si comandano anche nel gioco,
con gli interruttori. Della «Sala buia» resta una parte (q50): la luce calda e il copione in Courier Prime sul leggio;
il resto è moderno.

## La stanza di doppiaggio

- **Il computer.** **[proposta]** C'è in ogni stanza ed è il terminale del giocatore: preferenze sui personaggi,
  personalizzazione della stanza. Quello dell'host è anche la regia: scena, scaletta, cast, timer, avvio, espulsioni.
- **Le porte** hanno tre stati (q28):
  - aperta: si entra;
  - chiusa: si bussa, e chi è dentro apre con un tasto o andando alla porta (q29);
  - chiusa a chiave: non si può nemmeno bussare.
- **I visitatori** non hanno un limite (q30). Chi doppia li può mandare via, ma in modo divertente e non con un
  teletrasporto (q31). **[proposta]** Una botola che li fa scivolare in corridoio, o un ventilatore gigante che li
  spinge fuori: si sceglie al collaudo.
- **ON AIR.** Mentre si registra, sopra la porta si accende la luce rossa. **[proposta]** (q32):
  - Quando non è ON AIR, i visitatori parlano con lui e tra loro, applaudono, usano le emote.
  - Quando è ON AIR, lui non sente i visitatori, perché la loro voce finirebbe nella take. Loro invece sentono lui
    dalla chat vocale e vedono la clip sul suo schermo.
  - La clip dei visitatori è ritardata quanto la voce, così restano a tempo: è la soluzione della voce dal vivo di
    VoxShow, che usa 0,4 s (`src/renderer/live.js`).
- **I filtri voce** restano per le take (q33), non nella chat.
- **Il punteggio di aderenza** si toglie (q34). Resta l'analisi dell'attacco della voce, che serve a mettere la take al
  punto giusto.
- **La personalizzazione** si salva da una serata all'altra, sul PC di ogni giocatore (q26).
  **[proposta]** I poster sono quelli dei film che hai doppiato davvero.

## Voce e audio

- **Microfono.** Ognuno sceglie se tenerlo aperto o usare il push-to-talk (q35).
- **Qualità.** Alta, con direzionalità vera e senza semplificazioni (q36). **[proposta]** Steam Audio (Valve, gratuito e
  open source) fa la parte fisica: suono binaurale (HRTF), occlusione, voce che passa attutita da una porta aperta,
  riverbero diverso in ogni stanza.
- **Regole garantite sopra la fisica.** Da una porta chiusa, o chiusa a chiave, non passa niente tranne il bussare.
  ON AIR funziona come descritto sopra.
- **Un microfono, due flussi.** La chat vocale va compressa. La take resta a 48 kHz pieni e poi passa per filtri,
  riduzione del rumore e loudness, come in VoxShow.
- **Chat scritta** solo per chi non ha il microfono (q37).
- **Al cinema** decide l'host (q38).
- **Musica** nel corridoio e in sala ristoro (q39); il genere è ancora da decidere.

## Personaggi

- Persone stilizzate, con il tono e lo stile dei personaggi di Lockdown Protocol (q45, q49). Prima persona (q46).
- Bocca che si muove con la voce; emote e gesti (q48).
- La personalizzazione (colori, cappelli e accessori, cose da sbloccare) arriva dopo la prima versione (q47, q68).
- Nel gruppo nessuno fa modelli 3D (q7). **[proposta]** Personaggi e oggetti da asset pronti (Fab, pack low-poly),
  animazioni dal Game Animation Sample di Epic o da Mixamo, concept con Nano Banana 3, scelte di stile di Astra.
  Per il doppiatore 03 passo e gesti sono originali, fatti in Unreal da Astra (decisione 24).

## Interfaccia

- Il più possibile dentro il mondo (q52): i computer delle stanze, gli schermi, il copione sul leggio, la TV del ristoro.
- **[proposta]** Le interfacce si costruiscono dal codice, con l'aspetto (colori, misure, caratteri) in un file di token
  di testo, come gli stili di VoxShow. Claude e Astra possono leggerle e cambiarle tutti e due; un widget disegnato solo
  nell'editor no.

## Pack e contenuti

- **Formato di The Choicer Voicer, obbligatorio.** `_pack_info.ini` e i `.txt`/`.ini` delle clip sono ConfigFile di
  Godot: si porta in C++ il parser di `src/main/godotcfg.js`.
- **Il video.** `dub_video.ogv` è Theora, e UE5 non lo riproduce. Il video si converte una volta in MP4 H.264 con ffmpeg
  e si tiene in cache per impronta, come fa già VoxShow (`src/main/media.js`). **[proposta]** ffmpeg (una build LGPL)
  viene installato con il gioco: niente più ffmpeg da installare a mano.
- **Da dove arrivano i pack.** Dalla cartella del gioco originale, come oggi, e dal Workshop nostro dal lancio.
- **Editor di pack** (q56). Esiste già: è la «Sala montaggio» di VoxShow 2D, dalla 0.9.0 alla 0.9.6. Ha scene, tagli,
  separazione delle voci, video da YouTube e dissolvenze, più un server MCP con cui Claude la usa: circa 6.600 righe in
  `src/main/editor/`, `src/renderer/editor/` e `src/main/mcp/` di `voxshow` (0.9.6, commit `9be5e2b`).
  **[proposta]** Resta in VoxShow 2D, e il gioco 3D la apre con un tasto sulla stessa cartella dei pack. Portarla in UE5
  vorrebbe dire riscriverla tutta, senza nessun guadagno per chi gioca. Si porta solo se serve davvero, dopo averne letto
  il codice.
- **Scena dimostrativa** libera da diritti (q57). **[proposta]** «Tears of Steel» della Blender Foundation (CC BY 3.0):
  ha dialoghi e si può usare citandola nei crediti.

## Social e progressi

- I doppiaggi si salvano come nella Cineteca e si esportano in video (q59).
- Premi a tema, gli «Oscar» (q60). **[proposta]** A fine serata, per scherzo e votati da tutti: miglior voce, miglior
  risata, sincronia più disastrosa. Nessuna classifica.
- Statistiche e collezione di rulli, uno per ogni proiezione, salvate sul PC di ognuno (q61).

## Rete e tecnica

- **L'host è il server.** Lo stato della serata (fasi, cast, avanzamento di ognuno, ON AIR, porte, rullo) è replicato a
  tutti dall'host.
- **Le take** viaggiano a pezzi, con conferma e ripresa, separate dallo stato: è la logica di `takePiece` della 0.8.39.
- **La sincronia del video.** Il video sullo schermo insegue l'orologio dell'audio e parte a un istante deciso
  dall'host; gli orologi si allineano con i ping. È la logica di `src/renderer/watch.js`.
- **L'host che cade:** si riprende la serata (q65). **[proposta]**
  1. La lobby di Steam passa da sola a un altro giocatore.
  2. Lo stato della serata e le take sono già copiati su un secondo PC.
  3. Il nuovo host riapre il server e gli altri rientrano.

  Non entra nella prima tappa.
- **Cosa si porta da VoxShow 2D:**

  | Parte | Come si porta |
  |---|---|
  | Filtri voce, riduzione del rumore, loudness, attacco della voce (`voicefx/`, `denoise.js`, `loudness.js`, `analysis.js`) | Si traducono in C++ e si verificano con i valori di riferimento dei test JS di oggi. Signalsmith Stretch è già in C++. |
  | Parser dei pack (`godotcfg.js`, `packs.js`) | Si traduce in C++. |
  | Take a pezzi, sincronia del Guarda, ripresa dell'host | Si riscrivono con le stesse regole e gli stessi casi limite. |
  | Sala montaggio (editor dei pack) | **[proposta]** Resta in VoxShow 2D e si apre dal gioco. |
  | Interfaccia, rete di Hamachi, Electron | Non si portano. |

## Fondamenta per il «dopo»

Due idee per dopo cambiano le fondamenta, quindi si preparano subito (q69):

- **Gli interfoni**, nel corridoio e nelle stanze, per parlare e mandare comunicazioni. La voce non va per semplice
  distanza ma lungo una rete:
  - sorgenti: le bocche dei giocatori e gli altoparlanti degli interfoni;
  - ascoltatori;
  - regole: stanza, porta, ON AIR;
  - oggetti che possono scavalcare le regole.
- **Gli strumenti per disturbare chi doppia.**
  - Ogni stanza riceve eventi dall'esterno.
  - La take registra sempre e solo il microfono: un disturbo entra nella take soltanto attraverso la reazione di chi
    doppia.

## Tappe

| Tappa | Quando | Cosa c'è | È pronta quando |
|---|---|---|---|
| M0 Fondamenta | 16–18 dicembre | Repository con Git LFS. Progetto UE5 in C++. Steam con l'App ID di prova e SteamSockets. Build e test automatici sul PC dell'utente. Regole di `COLLABORAZIONE.md` in vigore. | Il progetto compila sul PC e due istanze si trovano in lobby. |
| M1 Prima serata | entro il 31 dicembre | Mappa grezza completa (forme semplici, pochi materiali). Da 2 a 8 giocatori su invito. Porte a tre stati e bussare. Voce spaziale con le regole delle stanze. Pack di The Choicer Voicer letti e convertiti. Computer dell'host: scena e cast. Stanza: clip sullo schermo, copione, take rifacibili. Take all'host, rullo, proiettore, cinema sincronizzato. Visite a chi doppia. | Una serata intera con gli amici: una clip doppiata da tutti, senza bug bloccanti. |
| M2 Come VoxShow | gennaio | Filtri voce, riduzione del rumore, loudness. Salvataggio ed esportazione. Scaletta, timer, assenti, spettatori. Ripresa dell'host. Chat scritta. TV del ristoro. Interruttori. Musica. «Doppia da solo». | Le serate di VoxShow 2D si fanno tutte nel 3D. |
| M3 Vita | dopo M2 | Personaggi definitivi, bocca, emote. Stanze personalizzate e salvate, poster. Minigiochi. «Oscar». Statistiche e collezione di rulli. Visitatori mandati via in modo divertente. | — |
| M4 Steam | dopo M3 | App ID vero. Workshop. Sala montaggio aperta dal gioco. Scena dimostrativa. Inglese. Pagina del negozio. Early Access. | — |
| Dopo | — | Interfoni, strumenti per disturbare, stanza segreta, esterno. | — |

## Rischi, in ordine

1. **La voce.** Deve essere spaziale, di qualità e rispettare le regole delle stanze: VOIP di UE5, Steam Audio, ON AIR.
   È la priorità numero due ed è la parte meno provata, quindi si prototipa per prima. Da verificare:
   - che la voce dei giocatori passi davvero per lo spazializzatore di Steam Audio;
   - se il VOIP di UE5 cancella l'eco di chi usa le casse. Se non lo fa, si consigliano le cuffie e il push-to-talk
     al cinema.
2. **Il video a tempo.** Video sullo schermo e take devono restare a tempo al decimo di secondo con il Media Framework
   di UE5.
3. **Il ciclo di lavoro.**
   - Claude lavora nel cloud e non può compilare né avviare UE5 (l'engine pesa decine di GB e va installato sul PC
     dell'utente): ogni prova passa dal PC dell'utente.
   - Risolto il 15 dicembre: si lavora in una sessione di Claude Code sul PC dell'utente (`docs/PASSAGGIO-LOCALE.md`),
     che compila, lancia i test automatici e fa gli screenshot da sola. L'utente prova solo quando serve.
4. **Gli asset 3D**, senza un artista 3D nel gruppo.
5. **Fine mese è vicino.** M1 è grezza per scelta: prima funziona, poi è bella.
6. **I file binari di UE** (`.uasset`, `.umap`): né Claude né Astra li leggono. UE 5.9 aiuta: espone più editor a
   Python e porta Unreal MCP, con cui un agente lavora dentro l'editor (da provare nel compito 001). Comunque:
   - la logica sta in C++;
   - i dati in file di testo;
   - la mappa grezza si genera con uno script Python dell'editor a partire da una pianta in JSON.

## Domande ancora aperte

- **PC più debole del gruppo:** il modello, per fissare il PC di riferimento.
- **Musica:** che genere per corridoio e ristoro?
- **Foyer:** a metà corridoio va bene?
- **Lingue (q53):** va bene la proposta?
