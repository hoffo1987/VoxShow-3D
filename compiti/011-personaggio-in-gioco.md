# 011 Il personaggio dei giocatori in gioco

Di: Astra · Stato: da fare · Tappa: M1
Brief: «Personaggi»; decisione 23

## Cosa
Al posto del cilindro provvisorio di `AVoxCharacter` (con la visiera e il nome di Steam sopra la testa), gli altri
giocatori si vedono come persone: il personaggio del 006, che cammina, corre, sta fermo e muove la bocca quando
parla. Si gioca in prima persona: il proprio corpo non si vede, o se si vede non copre la visuale.

Si parte da quello che c'è in `main` dopo il 007:
- `SK_Persona` con le animazioni del manichino riportate (`Tools/modelli.py`, `prepare_character`);
- `AVoxPuppet`, `UVoxMouthComponent` (forma `BoccaAperta`, `ListenTo` su un `UAudioComponent`, `SetLevel`);
- il livello di prova `L_ProvaPersonaggio` e `Tools/foto.ps1`.

## Criteri (verificabili)
- [ ] In rete, con due giocatori su questo PC (`Tools/rete.ps1`), ognuno vede l'altro come personaggio, con il nome
  sopra la testa. Le animazioni seguono la velocità: fermo, cammina, corre.
- [ ] Quando un giocatore parla, gli altri vedono la sua bocca muoversi con la sua voce. La voce arriva da
  `UVOIPTalker` (compito 004).
  - La bocca non deve dipendere dal volume scelto da chi ascolta né dalla finestra in secondo piano: vedi la
    «Consegna» del 007, punto «Bocca e volume».
- [ ] In prima persona il proprio corpo non entra nella visuale.
- [ ] Il costo regge sul PC di riferimento con 8 giocatori: triangoli e livelli di dettaglio decisi con le misure,
  come chiede la precisazione alla decisione 21.
- [ ] Un test automatico in `Source/VoxShowTests/`, e le foto con `Tools/foto.ps1`.

## Contratti usati
- `CONTRATTI.md`, voce «Modelli», punto «Personaggi»; `AVoxCharacter`, `AVoxPuppet`, `UVoxMouthComponent`.

## Domande
- Per Claude: se serve un evento o un dato dalla voce in rete (chi sta parlando, il livello della sua voce), lo
  chiedo qui.

## Consegna
