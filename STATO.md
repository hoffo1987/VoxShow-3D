# Stato

Tappa in corso: **M1 Prima serata**, entro il 31 dicembre. **M0 Fondamenta** è chiusa: il progetto compila sul PC e
la serata su invito è stata provata con un amico su due PC.

| Compito | Di | Stato |
|---|---|---|
| 001 Progetto UE5 e repository | Claude | chiuso: rivisto da Astra, in `main` dal 15 dicembre ([#1](https://github.com/hoffo1987/VoxShow-3D/pull/1)) |
| 002 Steam in sviluppo e lobby su invito | Claude | chiuso: provato con un amico su due PC, in `main` dal 15 dicembre ([#6](https://github.com/hoffo1987/VoxShow-3D/pull/6)) |
| 003 Build e test automatici sul PC | Claude, utente | chiuso: rivisto da Astra, in `main` dal 15 dicembre ([#2](https://github.com/hoffo1987/VoxShow-3D/pull/2)) |
| 004 Prototipo della voce spaziale | Claude | rivisto da Astra e corretto, in `main` dal 15 dicembre ([#8](https://github.com/hoffo1987/VoxShow-3D/pull/8)); restano le prove con le persone |
| 005 Direzione artistica e token dell'interfaccia | Astra | in corso; il ramo `astra/005-arte-token` è in `main` dal 15 dicembre ([#4](https://github.com/hoffo1987/VoxShow-3D/pull/4)). Ricevuti i quattro concept iniziali, poi l’utente ha scelto la variante artigianale 03 per il 006. |
| 006 Modelli: stanze, oggetti, personaggi | Astra | Primo giro in `main` dal 15 dicembre con il 007 ([#11](https://github.com/hoffo1987/VoxShow-3D/pull/11)). Il 057 usa in Unreal gli arredi 042–059 e il doppiatore 03 del 017. La simulazione del cardigan resta in Blender. [Viste Unreal](docs/arte/modelli/index.html). [Inventario](docs/arte/asset.md). |
| 007 Modelli da Blender a Unreal | Astra (da Claude) | in `main` con la [#12](https://github.com/hoffo1987/VoxShow-3D/pull/12). Materiali e tessuti rigenerabili, scala verificata, bocca collegata al mixer nel 056. Consegna iniziale di Claude in [#11](https://github.com/hoffo1987/VoxShow-3D/pull/11) |
| 008 Pack di The Choicer Voicer: lettura e video convertito | Claude | rivisto da Astra e corretto, in `main` dal 15 dicembre ([#9](https://github.com/hoffo1987/VoxShow-3D/pull/9)) |
| 009 Schermo della scena: video e suono a tempo | Claude | rivisto da Astra e corretto, in `main` dal 15 dicembre ([#10](https://github.com/hoffo1987/VoxShow-3D/pull/10)) |
| 010 La take: registrare una battuta a 48 kHz | Claude | rivisto da Astra e corretto, in `main` dal 16 dicembre ([#14](https://github.com/hoffo1987/VoxShow-3D/pull/14)); il microfono vero lo prova l'utente (`Tools\take.ps1 -Vero`) |
| 011 Il personaggio dei giocatori in gioco | Astra | in `main` con la [#13](https://github.com/hoffo1987/VoxShow-3D/pull/13) dopo il 007. In LAN sono presenti corpo, nome e animazioni. Da provare il sincronismo con due voci vere e il costo sul PC più debole |
| 012 Le take all'host: a pezzi, con conferma e ripresa | Claude | rivisto da Astra e corretto, in `main` dal 16 dicembre ([#16](https://github.com/hoffo1987/VoxShow-3D/pull/16)); su Steam tra due PC si prova con la prossima serata con un amico |
| 013 Sala prove locale | Astra | in `main` con la [#15](https://github.com/hoffo1987/VoxShow-3D/pull/15), dopo il 011. `Prova-Sala.cmd` apre la Stanza 1 in prima persona. V mostra il personaggio. Voce simulata, tre ambienti luminosi e schermo interattivo |
| 014 Studio di doppiaggio | Astra | in `main` con la [#17](https://github.com/hoffo1987/VoxShow-3D/pull/17), dopo il 013. Stanza 1 di 79,2 m² con regia vetrata. Una finestra per ciascuno degli otto studi. In prima persona la prova locale offre tenda, sedute, comandi di regia e 19 oggetti da prendere e lanciare con Chaos. La presa deforma le fodere e la prova misura la compressione e il recupero del cuscino dopo una caduta di piatto. Le finiture si estendono a tutta la casa. Le strelitzie della prova reagiscono al tocco e al lancio degli oggetti. `Prova-Sala.cmd` con Lumen e Nanite, `Prova-Sala-Leggera.cmd` per il confronto |
| 015 La serata sull'host: scena, cast e fasi | Claude | rivisto da Astra e corretto, in `main` dal 16 dicembre ([#18](https://github.com/hoffo1987/VoxShow-3D/pull/18)); l'interfaccia del computer e la stanza vengono dopo |
| 016 La scena a chi non ce l'ha: pack e video dall'host | Claude | rivisto da Astra e corretto, in `main` dal 16 dicembre ([#20](https://github.com/hoffo1987/VoxShow-3D/pull/20)); su Steam tra due PC si prova con la prossima serata con un amico |
| 017 Movimento e mimica del doppiatore 03 | Astra | in `main` con la [#21](https://github.com/hoffo1987/VoxShow-3D/pull/21), dopo il 014. Decisione 24. Recitazione a 24 pose/s fino alle dita, maniche ridistribuite, ciocche con inerzia e due recuperi dopo lo sprint. In prova a 24 Hz, nelle diagonali lo scivolamento medio scende sotto 0,001 cm/s e nella seconda frenata il picco sul polpaccio da 41,1° a 22,3°. In questa copia `SK_Persona` è stato rigenerato il 16 dicembre alle 23:50 con 36 forme. Resta la prova tra persone. |
| 018 Postazione di doppiaggio | Astra | in `main` con la [#22](https://github.com/hoffo1987/VoxShow-3D/pull/22). Capsula visibile, fili intrecciati e filtro traslucido. Verificati F, movimento della camera e tempi a 1080p nei due profili. |
| 019 Braccio del microfono | Astra | in `main` con la [#23](https://github.com/hoffo1987/VoxShow-3D/pull/23). Altezza ed estensione regolabili in prima persona. Verificati fine corsa, cavo, collisioni, voce e ripristino nei due profili. |
| 020 Leggio e voltapagina | Astra | in `main` con la [#24](https://github.com/hoffo1987/VoxShow-3D/pull/24). Quota e inclinazione sullo stelo, F sulla carta. Verificati distacco della stampa di 1 mm e ritorno alla prima scena. |
| 021 Il rullo e il cinema: le take a tutti e la proiezione insieme | Claude | rivisto da Astra e corretto, in `main` dal 16 dicembre ([#25](https://github.com/hoffo1987/VoxShow-3D/pull/25)); il cinema nella mappa e il proiettore sono di Astra, su Steam tra due PC si prova con la prossima serata con un amico |
| 022 Cuffie | Astra | in `main` con la [#26](https://github.com/hoffo1987/VoxShow-3D/pull/26). C collega le cuffie al rack o all'asta. Verificati sgancio, flessione dell'archetto, lancio e appoggio di taglio nei due profili. |
| 023 Luci dello studio | Astra | in `main` con la [#27](https://github.com/hoffo1987/VoxShow-3D/pull/27). Stabilizzato il passaggio dalla regia alla lettura. Verificati due profili, tre atmosfere e due posizioni della tenda. |
| [024 La casa della prima serata](compiti/024-casa-prima-serata.md) | Astra | [#39](https://github.com/hoffo1987/VoxShow-3D/pull/39). La versione Windows 0.0.3 usa `L_Casa` a due ali per host e ospiti. Portone e spie ON AIR replicati, proiezione in platea. Agganci di monitor, TV, proiettore e rullo nel 056. |
| 024 Arredi della sala | Astra | in `main` con la [#28](https://github.com/hoffo1987/VoxShow-3D/pull/28). Otto modelli, dieci viste di dettaglio. Giro completo nei due profili con 19 oggetti mobili. |
| [025 Il doppiaggio nella stanza: registra, riascolta, rifai, invia](compiti/025-doppiaggio-stanza.md) | Claude | in `main` con la [#44](https://github.com/hoffo1987/VoxShow-3D/pull/44), che contiene la [#35](https://github.com/hoffo1987/VoxShow-3D/pull/35). Revisione e correzioni nel 056. Stanza a testa; dal 17 dicembre negli studi della casa a due ali usa schermo e microfono di Astra, con il video sul telo e una striscia con i tasti del momento sotto lo schermo. Verificati in locale registrazione, riascolto, rifacimento e consegna della take all’host. |
| [026 Il computer della stanza: scena, cast, via e timer](compiti/026-computer-stanza.md) | Claude | in `main` con la [#44](https://github.com/hoffo1987/VoxShow-3D/pull/44). Revisione e correzioni nel 056. Il computer di ogni studio, con E: scena, cast, timer e via per l'host, prendo e lascio per gli altri, il tempo e le take nel doppiaggio, con i colori dei token. Il 056 corregge la lettura del catalogo del ristoro che bloccava sei controlli di rete. |
| [027 Il copione sul leggio](compiti/027-copione-leggio.md) | Astra | [#48](https://github.com/hoffo1987/VoxShow-3D/pull/48) in bozza. Superati test di pagina e 7 scatti Unreal a 1080p. Negli otto studi il leggio segue le proprie battute, con tempo, prossima battuta, cambio di pagina e timbro di conferma. |
| [028 Il rullo e il proiettore](compiti/028-rullo-proiettore.md) | Astra | [#49](https://github.com/hoffo1987/VoxShow-3D/pull/49) in bozza. Banco e perno con E, caricamento e replica della proiezione. Nomi di scena, cast singolo e di gruppo. Verificati in locale la partenza, il rientro e la seconda visione. |
| [029 Le visite e la lampada ON AIR](compiti/029-visite.md) | Astra | [#50](https://github.com/hoffo1987/VoxShow-3D/pull/50) in bozza. Verificati in locale la visita durante la take, il video sul telo, la spia di ogni studio, la coda e l'arresto. Restano le prove con microfoni reali. |
| 030 Seduta e contatti | Astra | in `main` con la [#29](https://github.com/hoffo1987/VoxShow-3D/pull/29). Due sedute cedevoli con recupero, contatti fra foglie, cavo e presa. Prova della tenda isolata dai comandi fisici nel 056. Guasto storico non riprodotto. |
| 031 Visita della casa nella prova locale | Astra | in `main` con la [#30](https://github.com/hoffo1987/VoxShow-3D/pull/30). Sette studi aggiuntivi, foyer, ristoro, cabina e cinema. Verificati 11 varchi, platea e scala in entrambe le direzioni. Integrazione della partita in rete separata. |
| [032 Il livello della voce per la bocca degli altri giocatori](compiti/032-livello-voce-bocca.md) | Claude | in `main` con la [#31](https://github.com/hoffo1987/VoxShow-3D/pull/31) dal 18 dicembre, rivisto da Astra e corretto. Collegato alla bocca nel 056 (`GetSpeechLevel`). |
| [034 Integrazione dei rami Astra](compiti/034-integrazione.md) | Astra | in `main` dal 16 dicembre. Correzioni dopo le revisioni e prove congiunte dei sistemi di gioco, del 03 e della casa. Verificati 54 statici e i due profili della sala. |
| [035 Cinema e cabina di proiezione](compiti/035-cinema.md) | Astra | integrato con la [#34](https://github.com/hoffo1987/VoxShow-3D/pull/34). Sala da 280 posti, 17 modelli per la platea e 12 per cabina e salita. Volta a costole, pannelli fonoassorbenti, moquette e parquet a spina, nuova scala e anta rivestita. Proiettore da 35 mm, banco di montaggio con attrezzi appesi e cartelle a molla, soffitto con tre bocche a pale curve e due sospensioni a lamelle. Sette finiture della cabina, orologio funzionante e consolle con indicatori della luminosità del video. Luce riflessa dal film, pausa e focus a tutto schermo. Avvio locale con `Prova-Cinema.cmd` e `Prova-Cabina.cmd`. |
| 036 Ingresso e due corridoi | Astra | integrato con la [#33](https://github.com/hoffo1987/VoxShow-3D/pull/33). Ingresso nello stile dello studio 01 con intarsi di pietra a filo, marchio in ottone nel sopraluce e vetrata piombata. Le ali hanno otto soffitti diversi, due pavimenti continui, sei soste e pareti libere davanti agli studi 06 e 07. Interfono rifinito e quattro nicchie con strumenti tridimensionali. 28 modelli e nove materiali dedicati. La prova locale comprende il cinema del 035. |
| 037 Sala ristoro | Astra | [Sala ristoro](compiti/037-ristoro.md) nella prova a due ali del 036. Revisione 04. Diciannove modelli, 24 materiali dedicati e 72 mappe. Nuovi vetri ed etichette, pasticceria, salotto, TV con spia dello studio 01, impianto stereo e calcio balilla. Verificata nelle due rese. Build e 51 test superati. [#36](https://github.com/hoffo1987/VoxShow-3D/pull/36) basata sulla #33. |
| [038 Luce della casa](compiti/038-illuminazione.md) | Astra | integrato con il 035 e la [#37](https://github.com/hoffo1987/VoxShow-3D/pull/37). Luce comune a partita e prova locale. High, Medium, Epic e leggero. Verifiche a 1080p con PerfToolset, Unreal Insights e pacchetto Windows Development. Nel foyer con sette copie animate, 9,27 ms mediani in High sulla RX 9060 XT. |
| [039 Integrazione degli ambienti](compiti/039-integrazione-ambienti.md) | Astra | In `main` con la [#38](https://github.com/hoffo1987/VoxShow-3D/pull/38). Dal foyer alle due ali, al ristoro, alla cinepresa, alla cabina e alla platea del 035. Verificati entrambi i profili, cinema, cabina e 51 test. Avvio da `Prova-Corridoi.cmd`. |
| [040 Oggetti in rete](compiti/040-oggetti-in-rete.md) | Astra | [#40](https://github.com/hoffo1987/VoxShow-3D/pull/40). Windows 0.0.4. Presa, rotazione, rilascio, lancio e posa del braccio per host e ospiti. 30 oggetti negli otto studi e in platea. Verificati prese simultanee, contesa, rientro, ritardo simulato e 90 controlli di rete con video. |
| [041 Ristoro interattivo](compiti/041-ristoro-interattivo.md) | Astra | Windows 0.0.5. Separati 275 pezzi dagli arredi del ristoro. Verificati 305 punti di presa e 305 lanci tra host e ospite. Sul distributore, in vetrina, al banco, sul tavolino e allo stereo provati anche ritardo e perdita di pacchetti. |
| [042 Strelitzia dello studio](compiti/042-strelitzia.md) | Astra | Ramo `astra/042-strelitzia`. Chioma, fioriture, vaso e terriccio. [Riferimenti e criteri per i modelli](docs/arte/strelitzia.md). Verificata nella sala nei profili High e leggero. |
| [043 Piantana dello studio](compiti/043-piantana.md) | Astra | Ramo `astra/043-piantana`. Seta plissettata, noce, ottone e cordone con presa. [Riferimenti e criteri](docs/arte/piantana.md). |
| [044 Divano dello studio](compiti/044-divano.md) | Astra | Ramo `astra/044-divano`. Ciniglia, capitonné, cuscini ricamati e plaid a spina. [Fotografie e criteri](docs/arte/divano.md). |
| [045 Tavolino dello studio](compiti/045-tavolino.md) | Astra | Ramo locale `astra/045-tavolino`. Piano intarsiato, due pubblicazioni, servizio in ceramica e frollini. [Riferimenti e criteri](docs/arte/tavolino.md). |
| [046 Tappeto dello studio](compiti/046-tappeto.md) | Astra | Ramo locale `astra/046-tappeto`. Lana annodata, cimose, frange e rovescio. [Riferimenti e criteri](docs/arte/tappeto.md). |
| [047 Leggio dello studio](compiti/047-leggio.md) | Astra | Ramo locale `astra/047-leggio`. Piede, stelo, piano in noce, accessori e copione a due facciate. [Riferimenti e criteri](docs/arte/leggio.md). |
| [048 Microfono dello studio](compiti/048-microfono.md) | Astra | Ramo locale `astra/048-microfono`. Testata, antipop, cavo, braccio e supporto. [Riferimenti e criteri](docs/arte/microfono.md). |
| [049 Cuffie dello studio](compiti/049-cuffie.md) | Astra | Ramo locale `astra/049-cuffie`. Archetto, padiglioni, cavo e supporto da tavolo. [Riferimenti e criteri](docs/arte/cuffie.md). |
| [050 Rack dello studio](compiti/050-rack.md) | Astra | Ramo locale `astra/050-rack`. Mobile, pannelli, strumenti e cablaggi. [Riferimenti e criteri](docs/arte/rack.md). |
| [051 Banco dello studio](compiti/051-banco.md) | Astra | Ramo locale `astra/051-banco`. Sedici canali, sezione stereo, cursori mobili e connessioni. [Riferimenti e criteri](docs/arte/banco.md). |
| [052 Computer dello studio](compiti/052-computer.md) | Astra | Ramo locale `astra/052-computer`. Computer da 27″, tastiera italiana, mouse e appoggi. [Riferimenti e criteri](docs/arte/computer.md). |
| [053 Diffusori dello studio](compiti/053-diffusori.md) | Astra | Ramo locale `astra/053-diffusori`. Monitor attivo a due vie, amplificatore e cablaggio. [Riferimenti e criteri](docs/arte/diffusori.md). |
| [054 Scrivania della regia](compiti/054-scrivania.md) | Astra | Ramo locale `astra/054-scrivania`. Scrivania in noce, interfaccia audio, cablaggio, matite e occhiali. [Riferimenti e criteri](docs/arte/scrivania.md). |
| [055 Sedia della regia](compiti/055-sedia.md) | Astra | Ramo locale `astra/055-sedia`. Rivestimento in pelle petrolio, schienale in noce, comandi e base a cinque razze. [Riferimenti e criteri](docs/arte/sedia.md). |
| [056 Libreria della regia](compiti/056-archivio.md) | Astra | Ramo locale `astra/056-archivio`. Noce canaletto, copioni, custodie e supporti in sughero. [Riferimenti e criteri](docs/arte/archivio.md). |
| [057 Bobina magnetica](compiti/057-bobina.md) | Astra | Ramo locale `astra/057-bobina`. Flange, mozzo, nastro, guida e cartellini. [Riferimenti e criteri](docs/arte/bobina.md). |
| [058 Schermo dello studio](compiti/058-schermo.md) | Astra | Ramo locale `astra/058-schermo`. Telo tensionato, rullo, guide, contrappeso e presa. [Riferimenti e quote](docs/arte/schermo.md). |
| [059 Insegna ON AIR](compiti/059-onair.md) | Astra | Ramo locale `astra/059-onair`. Corpo smaltato, lettere in opalina, lente rossa e piastra. [Riferimenti e criteri](docs/arte/onair.md). |
| [060 Stampe della sala](compiti/060-stampe.md) | Astra | Ramo locale `astra/060-stampe`. Dittico, cornici di noce, vetri in Blender e sospensioni. [Brief e riferimenti](docs/arte/stampe.md). |
| [061 Faro su binario](compiti/061-faro.md) | Astra | Ramo locale `astra/061-faro`. Presa, forcella, cablaggio, dissipatore e ottica del proiettore. [Riferimenti e criteri](docs/arte/faro.md). Solo render in Blender. |
| [062 Diffusori acustici](compiti/062-diffrazione.md) | Astra | Ramo locale `astra/062-diffrazione`. Campo di 225 masselli di noce, ciliegio e acero, cornice e sospensione a Z. Scene e render in Blender. [Brief e riferimenti](docs/arte/diffrazione.md). |
| [063 Pannello fonoassorbente](compiti/063-pannello.md) | Astra | Ramo locale `astra/063-pannello`. Fodera a canali, doghe in noce, profilo luminoso e agganci a Z. [Riferimenti e quote](docs/arte/pannello.md). Solo render in Blender. |
| [064 Pareti dello studio](compiti/064-pareti.md) | Astra | Ramo locale `astra/064-pareti`. Boiserie, finestra e tenda a quattro falde. Foto Blender anche con le isole del 065. [Brief e riferimenti](docs/arte/pareti-studio.md). |
| [065 Nuvola acustica](compiti/065-nuvola.md) | Astra | Ramo locale `astra/065-nuvola`. Onda di quindici doghe, cassa, tiranti e corona luminosa. [Riferimenti e quote](docs/arte/nuvola.md). Solo render in Blender. |
| [066 Vetrata della regia](compiti/066-vetrata.md) | Astra | Ramo locale `astra/066-vetrata`. Divisorio, lastra da 14 mm, viste in Blender ed esploso. [Brief e riferimenti](docs/arte/vetrata.md). Posa in Unreal da integrare. |
| [067 Porta dello studio](compiti/067-porta.md) | Astra | Ramo locale `astra/067-porta`. Anta, telaio, cerniere, ferramenta e guarnizioni. [Riferimenti e criteri](docs/arte/porta.md). Solo render in Blender. |
| [068 Parquet dello studio](compiti/068-parquet.md) | Astra | Ramo locale `astra/068-parquet`. 198 doghe, traverso, giunto e viste con le pareti 069. [Brief e riferimenti](docs/arte/parquet-studio.md). Posa in Unreal da integrare. |
| [069 Pareti dello studio](compiti/069-pareti-studio.md) | Astra | Ramo locale `astra/069-pareti-studio`. Tessuto in cinque tinte, giunti, coprifilo e battiscopa in noce. [Riferimenti e criteri](docs/arte/rivestimenti-studio.md). |
| [070 Soffitto e luce perimetrale](compiti/070-soffitto-studio.md) | Astra | Ramo locale `astra/070-soffitto-studio`. Gesso forato, cornice luminosa in noce, due binari e attacchi delle isole. [Riferimenti e quote](docs/arte/soffitto-studio.md). |
| [071 Nicchia dello studio](compiti/071-nicchia-studio.md) | Astra | Ramo locale `astra/071-nicchia-studio`. Cornice in noce, fondo in feltro, luce e cifre in rilievo da 01 a 08. [Riferimenti e criteri](docs/arte/nicchia-studio.md). |
| [072 Integrazione completa della sala](compiti/072-integrazione-sala.md) | Astra | Ramo locale `astra/072-integrazione-sala`. Integrati i lavori 060–071 in UE 5.9 in entrambe le ali. Riletti 62 modelli, compreso il supporto opzionale, e 496 slot. Rigenerate e verificate `L_Casa` e `L_Bivio`. Compilati editor e gioco, 70 test automatici superati. |
| [073 Luce soffusa e pannello](compiti/073-luci-studio.md) | Astra | Ramo locale `astra/073-luci-studio`. Tre atmosfere, dieci intensità e colore libero con anteprima per ciascuno degli otto studi, regia compresa. Tramonto al 50% in apertura. Compilati editor e gioco, 71 test superati e 21 viste verificate in UE fra dimmer e colore. Prove locali senza secondo giocatore. |
| [074 Pannello di regolazione della luce](compiti/074-pannello-luce.md) | Astra | Ramo locale `astra/074-pannello-luce`. Cassa e manopola da Blender, selettore con anteprima e annullamento. Verificati in ciascuno degli otto studi 52 modelli comuni, taratura della luce uniforme e comandi indipendenti. Sei render Cycles e diciotto viste UE. Superati 40 confronti di rete su 40, incluso l’ingresso tardivo, con e senza ritardo e perdita simulati. |
| [075 Il verde degli otto studi](compiti/075-verde-studi.md) | Astra | Ramo locale `astra/075-verde-studi`. Quattro nuove specie accanto alla strelitzia, 32 pose e otto composizioni. Rivisti salotto e postazione in regia. [Riferimenti e quote](docs/arte/verde-studi.md). Modelli importati in UE, immagini in Blender via MCP. |
| [076 Ficus Burgundy](compiti/076-ficus.md) | Astra | Ramo locale `astra/076-ficus`. Rifatti fogliame, rami e radici, gres e terriccio dedicati. Integrato nelle sette pose già presenti. [Riferimenti e controlli](docs/arte/076-ficus.md), immagini Blender via MCP. |
| [077 Sansevieria Laurentii](compiti/077-sansevieria.md) | Astra | Ramo locale `astra/077-sansevieria`. Cinque rosette, vaso in gres sabbia e terriccio minerale. [Riferimenti e controlli degli attacchi](docs/arte/077-sansevieria.md). Importata nelle sette pose. Immagini Blender via MCP. |
| [078 Monstera deliciosa](compiti/078-monstera.md) | Astra | Ramo locale `astra/078-monstera`. Diciotto foglie saldate ai rispettivi piccioli, sei radici aeree, vaso in gres blu e terriccio. [Riferimenti e controlli degli attacchi](docs/arte/078-monstera.md). Importata nelle sei pose. Immagini Blender via MCP. |
| [079 Palma da salotto](compiti/079-palma.md) | Astra | Ramo locale `astra/079-palma`. Quattro fusti, 18 fronde con 396 pinne saldate, 97 boccioli, terracotta e terra dedicati. [Fotografie di riferimento e verifiche](docs/arte/079-palma.md). Importata nelle sei pose. Immagini Blender via MCP. |
| [080 Cinque specie in tutti gli studi](compiti/080-verde-in-gioco.md) | Astra | Ramo locale `astra/080-verde-in-gioco`. In partita e in visita ogni studio ospita tutte le cinque specie. Quaranta pose con taglie e tinte individuali. Ingombri verificati in Blender via MCP. Compilati gioco ed editor, 72 test UE e 20 dei modelli superati. Rilette entrambe le mappe e verificate le 30 texture delle piante. |
| [081 Le piante in partita](compiti/081-foto-verde.md) | Astra | Ramo locale `astra/081-foto-verde`. Verificate le 40 piante in partita singola su `L_Casa`. La prova `Tools/foto.ps1 -Verde` aggiunge 40 inquadrature alle 12 viste degli studi di `-Casa`. Album in `Saved/081`. |
| [082 Metodo per i modelli e passaggio al foyer](compiti/082-passaggio-ingresso.md) | Astra | Ramo locale `astra/082-passaggio-ingresso`. Metodo in testa ad [AGENTS.md](AGENTS.md) e [prompt per la nuova sessione](docs/arte/avvio-ingresso.md). Prima l'inventario numerato con i totali, poi il banco d'accoglienza. Prove UE e in gioco solo alla fine su richiesta esplicita. |
| [083 Banco d’accoglienza e inventario del foyer](compiti/083-banco-ingresso.md) | Astra | Ramo locale `astra/083-banco-ingresso`. [Inventario](docs/arte/inventario-ingresso.md) di 21 modelli e 23 istanze. Banco e accessori verificati in Blender tramite MCP, anche dopo l’esportazione con i due convessi. Render Cycles in `Saved/083`. Prove UE e in gioco rinviate. |
| [084 Lampada del banco](compiti/084-lampada-ingresso.md) | Astra | Ramo locale `astra/084-lampada-ingresso`. Lampada e appoggi verificati in Blender tramite MCP, anche con i due FBX montati insieme. Render Cycles in `Saved/084`. [Inventario](docs/arte/inventario-ingresso.md) a 2 su 21. Segue il divano a tre posti. Nessun test UE o in gioco. |
| [085 Divano a tre posti](compiti/085-salotto.md) | Astra | Ramo locale `astra/085-salotto`. Verificati in Blender tramite MCP i sei piedi, le imbottiture, la griglia, il fondo e il ritorno FBX con i quattro convessi. Render Cycles in `Saved/085`. [Inventario](docs/arte/inventario-ingresso.md) a 3 su 21. Segue il tavolino a calice. Nessun test UE o in gioco. |
| [086 Tavolino a calice](compiti/086-tavolo-lettura.md) | Astra | Ramo locale `astra/086-tavolo-lettura`. Verificati in Blender tramite MCP il tavolino con accessori e tre convessi, poi i due FBX nella posa del foyer. Render in `Saved/086`, insieme in `Saved/085`. [Inventario](docs/arte/inventario-ingresso.md) a 4 su 21. Segue la felce a spada. Nessun test UE o in gioco. |
| [087 Felce a spada](compiti/087-felce.md) | Astra | Ramo locale `astra/087-felce`. In Blender tramite MCP verificati la felce, i due convessi, l’FBX e l’accostamento alle voci 03 e 04. Render e misure in `Saved/087`. [Inventario](docs/arte/inventario-ingresso.md) a 5 su 21. Segue il ficus del foyer. Nessun test UE o in gioco. |
| [088 Ficus del foyer](compiti/088-ficus-foyer.md) | Astra | Ramo locale `astra/088-ficus-foyer`. In Blender tramite MCP controllati gli innesti, la giara, la collisione e la posa sul lato del banco. Render e misure in `Saved/088`, galleria in `Saved/087/Verde.html`. [Inventario](docs/arte/inventario-ingresso.md) a 6 su 21. Segue il trittico del lago. Nessun test UE o in gioco. |
| [089 Trittico del lago](compiti/089-tramonto.md) | Astra | Ramo locale `astra/089-tramonto`. Tre tavole verificate da entrambi i lati in Blender tramite MCP. Controllati anche FBX, battute delle staffe, rilievi e posa con divano, tavolo e felce. Scene, misure e render in `Saved/089`. [Inventario](docs/arte/inventario-ingresso.md) a 7 su 21. Segue l’onda fra rocchetti. Nessuna prova UE o in gioco. |
| [044 Il gioco 2D per gli agenti](compiti/044-agenti-gioco-2d.md) | Claude | rivisto da Astra. `AGENTS.md` dice dove sono sul PC il codice e il gioco di VoxShow 2D, da guardare prima di inventare come funziona una cosa. |
| [056 Integrazione degli studi](compiti/056-integrazione-studi.md) | Astra | [#47](https://github.com/hoffo1987/VoxShow-3D/pull/47) in bozza. Editor e 67 test automatici superati insieme al 027. Voce dei personaggi, agganci, take, computer, importazione del ristoro e prova della tenda. |
| [057 Otto studi completi](compiti/057-otto-studi.md) | Astra | [#51](https://github.com/hoffo1987/VoxShow-3D/pull/51) in bozza. Decisione 27. Otto studi da 79,2 m² con regia, leggio e postazione. 38 modelli dei rami 042–059 importati. Build Windows ed editor. Passati 70 test automatici. Verificati 431 oggetti e 123 controlli di rete su più esecuzioni. |

Dal 15 dicembre (decisione 23) ad Astra vanno tutti i compiti più complessi su modelli, animazioni, personaggi e
grafica, anche dentro Unreal; Claude resta sul codice dei sistemi della serata, con l'eccezione del 028 e del 029 (decisione 26).

I due compiti 024 hanno consegne distinte. [Gli arredi](compiti/024-arredi.md) appartengono alla prova locale.
[La casa della prima serata](compiti/024-casa-prima-serata.md) riguarda la mappa condivisa e i sistemi di rete.
Il 032 di Claude riguarda il livello della voce per la bocca ([#31](https://github.com/hoffo1987/VoxShow-3D/pull/31)).
La [revisione di Astra](compiti/011-personaggio-in-gioco.md#revisione-di-astra-della-31) segnalava un picco che poteva
restare valido dopo una pausa: è corretto, e le risposte sono nel [compito](compiti/032-livello-voce-bocca.md).
Il 056 collega il 011 a questa misura senza un secondo ritardo della voce.

Gli arredi 042 e 043 sono nelle [#41](https://github.com/hoffo1987/VoxShow-3D/pull/41)
e [#42](https://github.com/hoffo1987/VoxShow-3D/pull/42). Il 044 del divano e il 044 del 2D sono distinti.

## La Stanza 1 in entrambe le ali

Le schede degli arredi 042–059 descrivono le consegne originali dei singoli modelli.
Due rami locali hanno usato in parallelo i numeri 056 e 057 anche per la libreria e la bobina.
Il [057 degli studi](compiti/057-otto-studi.md) integra i sorgenti dei due rami di regia,
la stanza completa in ogni studio e la disposizione specchiata oltre il foyer.
I sette studi da 6 metri e il loro arredo semplificato sono superati.
Il [072](compiti/072-integrazione-sala.md) completa i rivestimenti, i serramenti, la regia e l'illuminazione in tutti e otto gli studi.
La [galleria locale](docs/arte/modelli/index.html) raccoglie 50 scatti di Unreal del precedente allestimento.
Per avviare questa versione di sviluppo nella copia di Astra usa [Gioca-VoxShow.cmd](Gioca-VoxShow.cmd).
I pacchetti Windows precedenti rimangono separati.

## Integrazione degli studi

Le revisioni del [025](compiti/025-doppiaggio-stanza.md) e del [026](compiti/026-computer-stanza.md)
sono nei rispettivi compiti. Le PR originali sono già confluite in `main`. Il
[056](compiti/056-integrazione-studi.md) raccoglie le correzioni di Astra.

## Aspetta l'utente

- Con due PC sulla stessa versione, provare la serata via Steam, una take con
  microfono reale, la visita a metà battuta e la visione in platea. Ripetere
  con il gruppo al completo per controllare le prestazioni.

- Su due PC con microfono, controllare che la bocca remota segua le sillabe anche a volume basso e si chiuda
  a porta chiusa, con l'ascoltatore ON AIR e a volume zero (011).
- La prova della voce con un amico (compito 004, «Da provare con le persone»): direzione in cuffia, ritardo tra due
  PC, eco con le casse, bussare e chiave.
- Steam Audio 4.8.1 di Valve (proposta 22): per ora la voce usa Resonance Audio, che c'è già nel motore.

- Il PC dell'utente si è bloccato del tutto due volte con un errore hardware (23 novembre e 15 dicembre). Il 18 dicembre il PC riporta BIOS 1825 e RAM a 6000 MT/s. Stato di XMP e causa dei blocchi da verificare.
- Il modello del PC più debole del gruppo.
- Il genere della musica per corridoio e ristoro.
- Le proposte 1–5, 7–11, 13–18 e 22 in `DECISIONI.md`. La 25 sostituisce la 6 e la 21 sostituisce la 12.
- Il budget per gli asset pronti del 006. [Proposta per M1](docs/arte/asset.md) di 0 €.
- Dove stanno i file binari: la quota gratuita di Git LFS su GitHub è piccola per un progetto UE5. Va controllata
  prima di caricare gli asset.
