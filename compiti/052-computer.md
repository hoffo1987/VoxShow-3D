# 052 Computer della regia, tastiera e mouse

Di Astra · Consegnato in locale · M1

## Cosa

La postazione di montaggio viene dal linguaggio del rack e della console.
Sul monitor da 27 pollici si regola la luce. Lo schermo attivo rimane libero
per le scritte in italiano. Corpo in grafite e petrolio, avorio caldo, noce,
ottone satinato nei punti di presa e lacca rame sugli accenti.

## Criteri

- [x] Riferimenti a oggetti reali e criteri per ciascuna parte.
- [x] Computer integrato nel monitor, prese, dissipazione, connessioni,
  stand, comandi, tappetino, poggiapolsi e finiture da vicino.
- [x] Periferiche senza filo separate, tasti italiani, rotella, sensore
  e fondi rifiniti anche quando si sollevano dal tavolo.
- [x] Esportazioni FBX, mappe, scene e soli render in Blender.

## Contratti usati

Origine di `SM_Computer` al piano della scrivania. Il pannello video
occupa 60 × 33,75 cm a 31 cm dal piano, con angolo inferiore sinistro
in (0,0) nelle UV. Lo slot `MI_Schermo` continua a ricevere il tema da
`VoxDemoRoom`. Il percorso dei due cordoni termina nel passacavi a
X −43,52 cm e Y 19 cm rispetto al centro del piede.

| Modello | Triangoli senza UCX | Collisioni | Materiali |
|---|---:|---:|---:|
| SM_Computer | 193.240 | 6 | 15 |
| SM_Tastiera | 95.584 | 1 | 8 |
| SM_Mouse | 99.308 | 1 | 9 |

I due oggetti mobili mantengono origine e UCX del 014. I centri sono
a (−4 / −19 / 0,1) e (24,5 / −19 / 0,4) in centimetri rispetto al
monitor nella scena Blender. L'area piana del tappetino è alta 4 mm.
Nessuna variazione ai comandi e alle masse.

## Domande

- Per Claude, nella revisione riportare nei contratti le serie
  `Terminale`, `CuoioOttanio` e `Tasti` delle finiture dello studio.

## Consegna

Ramo locale `astra/052-computer` sopra il 051. [Riferimenti e criteri](../docs/arte/computer.md).
Per rigenerare i tre modelli dalla radice con Blender e il Python di sistema
dotato di Pillow e NumPy

```powershell
foreach ($nome in 'Computer', 'Tastiera', 'Mouse') {
    blender -b --factory-startup --python-exit-code 1 --python "Modelli/Stanze/SM_$nome.py" -- --esporta Saved/052/Modello
}
```

La scena di presentazione `Saved/052/computer.blend` contiene le finiture
e l'anteprima della schermata. La galleria locale è in `Saved/052/galleria.blend`.
Nessuna modifica agli asset binari. Importazione e prove in gioco rimandate
su richiesta dell'utente.
