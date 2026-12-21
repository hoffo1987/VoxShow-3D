# 058 Schermo della sala di registrazione

Di Astra · Consegna locale · M1 · 18 dicembre 2026

## Cosa

Rifare lo schermo a parete della sala senza cambiare la posizione del
film, del testo del copione e della spia. [Brief e riferimenti](../docs/arte/schermo.md).

## Criteri

- [x] Cassonetto profilato, imbocco, testate e registri, tamburo, albero e molla.
- [x] Due guide con staffe, asole passanti, agganci e appoggi in gomma.
- [x] Faccia opaca, retro oscurante, mascheratura, due tiranti e sedici passanti.
- [x] Contrappeso, registri di tensione, presa con fulcri e guaine anellate.
- [x] Targhe e segni del verso di regolazione leggibili da vicino.
- [x] FBX locale e fotografie in Blender, anche a telo bianco e a cassa aperta.

## Contratti usati

- `SM_Schermo` ha 216.656 triangoli e dieci materiali. Come prima non ha
  UCX dedicati. Conservati origine, orientamento, nome dello slot video
  `MI_Schermo` e canale UV `Video`.
- Campo utile 240 × 135 cm, centro (0, −3,57, 70) cm nello spazio di Blender.
  In stanza il fattore 1,42 porta il campo a 340,8 × 191,7 cm.
  Il materiale della clip rimane gestito dalla postazione.
- Il cassonetto arriva a 143,12 cm. La presa si abbassa di 1,12 cm sotto
  lo zero locale. Le due estremità restano fra le luci a ±181 cm.
  I tamponi posteriori si trovano sul piano di posa a 11 cm dall'origine
  della parete attrezzata in scala stanza.
- Il modello della spia rimane separato sul ramo `astra/059-onair`.
  La scena di presentazione lo posa alle coordinate di `VoxDemoRoom`.
  I listelli esistenti sono solo parte della scenografia fotografica.

## Domande

- Per Claude, nella revisione riportare le serie `TramaTelo` e `TargaTelo`
  con i relativi slot nei contratti. La ferramenta riusa `Officina`.

## Consegna

Ramo locale `astra/058-schermo`, da `72e7929`. Il generatore richiede Blender
e Python di sistema con Pillow e NumPy. Per rigenerare lo schermo e le nove mappe

```powershell
blender -b --factory-startup --python-exit-code 1 --python Modelli/Stanze/SM_Schermo.py -- --esporta Saved/058/Modello
```

In `Saved/058`, aprire `schermo.blend` per il singolo oggetto, `insieme.blend`
per la composizione con l'insegna, `galleria.blend` per gli scatti Cycles.
In Blender il nodo Valore `Proiezione` di `MI_Schermo` passa da 1 per il
fotogramma a 0 per il telo bianco. L'esportatore produce un modello statico.
Le viste con parti nascoste mostrano il montaggio. Nessun cambiamento alle
interazioni, alle mappe binarie o agli asset Unreal. Nessuna prova in gioco.

### Integrazione negli otto studi

Dopo la consegna Blender, per la richiesta dell’utente di usare i modelli
nuovi in tutta la casa, il [057 degli studi](057-otto-studi.md) include anche questo
modello. Importato il 18 dicembre con Nanite, dieci slot e 216.656 triangoli e 64.000 nella mesh di riserva.
La [galleria di gioco](../docs/arte/modelli/index.html#doppiaggio) mostra il risultato in Unreal.
