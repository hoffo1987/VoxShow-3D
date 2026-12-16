# 017 Movimento e mimica del doppiatore 03

Di Astra · In corso · M1

## Cosa

Misurare e correggere il passo del personaggio del 011 sul retarget del 013. Confrontare anche il volto
e i tessuti nello studio del 014. Conservare prima persona, capsula, replica e segnale originale della voce.

## Criteri

- [ ] Ripresa deterministica in Unreal in tre viste, più piedi, volto e cardigan.
- [ ] Confronto di scivolamento, penetrazione della suola e bruschi cambiamenti della posa.
- [ ] Verifica del volto su voce sintetica, delle 32 forme e della posa bloccata per le foto.
- [ ] Compilazioni, test automatici, due profili di sala e costo di sette corpi visibili.

## Contratti usati

Decisioni 21 e 23, personaggio del 006, materiali e retarget del 007. Ramo `astra/017-movimento-03`
a partire da `dc97c4a` sul 014. I dodici movimenti sono già nel progetto. Provengono dal manichino di
`Templates/TemplateResources/High/Characters` di Unreal 5.9, tramite `Tools/modelli.ps1` e
`Tools/modelli.py`. I contenuti dei modelli di progetto sono inclusi nella
[licenza Unreal di Epic, sezioni 1, 2 e 5b](https://www.unrealengine.com/eula/unreal).
Nessuna nuova risorsa esterna. Riprese e binari rimangono locali.

## Domande

Nessuna.

## Consegna

### Come ripetere la prova

Da una copia con la mappa e i modelli già aggiornati, compilare la versione da confrontare e
scegliere un nome nuovo per ogni serie. Il secondo comando usa una sola vista per la misura perché
la traiettoria è identica nelle tre viste. Il filmato completo richiede tutte e sei le cartelle.

```powershell
.\Tools\passo.ps1 -Nome Prima
python Tools/misura_passo.py Saved/ProveAstra/Prima/side/gait.csv
```

La prova usa Unreal in modalità gioco a 30 fps fissi. Un attore locale percorre il corridoio con velocità,
orientamento e spostamento imposti. Le sequenze hanno 255 fotogrammi, inclusi una rotazione di 180°,
un cambio di direzione diagonale e un salto. Il suolo piano è a quota zero. Le due riprese nello studio
durano tre secondi e usano i livelli della voce di prova. Il microfono rimane spento.

Per ciascuna scarpa si campionano quattro punti della suola con i pesi di caviglia e metatarso.
Si confronta lo stesso punto su due fotogrammi consecutivi se in entrambi è entro 1,5 cm dal suolo.
Il cambio di rotazione fra intervalli comprende anche l'accelerazione intenzionale di un gesto.
Queste misure non coprono ogni vertice della scarpa né i pavimenti irregolari.
