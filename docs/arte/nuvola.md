# Vox Regia · Nuvola acustica

## Vista dal leggio

Una sola onda di quindici doghe attraversa il fondo petrolio. Agli estremi le doghe si accorciano
e scuriscono. Il bordo in noce racchiude il feltro e scherma la luce che si riflette sul soffitto.
In un gruppo di dodici moduli si deve distinguere prima la forma dell'onda, poi il filo d'ombra sotto
ciascun listello e infine, da vicino, i risvolti di stoffa e l'ottone delle viti.

## Riferimenti reali

| Foto e schede | Scelta per VoxShow |
|---|---|
| [Primacoustic Nimbus Studio Cloud](https://www.primacoustic.com/solution/nimbus-studio-cloud/) e [manuale delle isole](https://www.primacoustic.com/wp-content/uploads/2023/02/Acoustic-Clouds-Manual-WEB-12-2022.pdf#page=1) | Pannello rivestito sospeso sopra la zona di ascolto. Osservare lo spazio tra corpo e soffitto e la continuità del risvolto |
| [Armstrong SoundScapes, sospensioni e regolazione](https://direct-www.armstrongceilings.com/content/dam/armstrongceilings/commercial/north-america/installation-and-maintenance/soundscapes-shapes-installation.pdf#page=15) e [Gripple Angel Mini Helix](https://www.gripple.com/us/products/wire-suspension/angel-range/angel-mini-helix/) | Quattro punti di presa. Rosone e bussola alla base di ogni cavo hanno forme diverse. Restano leggibili il dado esagonale e il fermo |
| [Hanooon, isola con doghe di rovere](https://hanooon.com/product/oak-slat-acoustic-ceiling-raft-uae/) e [WoodUpp, noce su feltro](https://woodupp.com.au/products/akupanel-acoustic-panel-natural-wood-walnut-black-felt-300-x-60-cm) | Le suole scure staccano il legno dal fondo. Le fibre corrono lungo ogni listello e tornano in orizzontale sulla fascia perimetrale |
| [BuzziSpace BuzziZepp Light](https://www.buzzi.space/acoustic-solutions/buzzizepp-light) e [Armstrong, illuminazione coordinata](https://www.armstrongceilings.com/commercial/en/systems/soundscapes-shapes-lighting.html) | Il trattamento acustico lascia spazio al circuito luminoso. Nella variante Vox la luce è indiretta, con la sorgente arretrata sopra la cornice |

L'onda riprende la geometria già specifica della regia. Le dimensioni del telaio, la targhetta e
l'alimentazione nominale sono scelte di scena. Le immagini mostrano il montaggio visivo dell'oggetto.
Non sono state misurate prestazioni illuminotecniche o acustiche.

## Come leggere le viste ravvicinate

**Tessuto e cuciture.** Il cuscino mostra la compressione ai bordi delle suole e il leggero richiamo
della tela verso la cucitura. Il cordoncino color miele gira senza interruzioni sui quattro angoli,
in una gola scura. Sul lato esterno si distinguono i singoli punti con i capi infossati nel tessuto.
La linguetta Vox si trova sul lato lungo in prossimità del centro.

**Doghe e cornice.** Il passo fra gli assi è di 13,4 cm. Dall'esterno al centro la lunghezza passa
da 38 a 95 cm e la larghezza da 3,84 a 6,20 cm. Le estremità sono semicircolari. Ogni doga poggia
su feltro e gomma e porta due borchie in ottone con sede esagonale. La fascia centrale della cornice
sporge di 2 mm. Due filetti metallici ne seguono il giro anche nelle curve.

**Interni.** Nell'esploso si distinguono la corona opalina, le traverse di sospensione, la cornice,
i quattro materassini di fibra con le fasce di contenimento e il cuscino di finitura. Sul dorso
rimangono visibili le nervature della cassa e la piastra del circuito.

**Sospensione.** I quattro tiranti sono agli incroci di X ±87 cm e Y ±42 cm. Ogni tirante presenta
sei trefoli avvolti su un'anima, un attacco conico superiore e un registro in ottone alla base.
Un quinto rosone serve il cavo di alimentazione, con guaina intrecciata, due pressacavi e un'ansa.
Due conduttori escono dalla scatola e raggiungono il canale della luce.

## Quote di posa

Il [codice della stanza](../../Source/VoxShow/Private/Character/VoxDemoRoom.cpp) dispone dodici
`SM_Nuvola` per studio, a scala unitaria, sulle tre colonne X −232, 0 e 232 cm e le quattro file
Y −374, −86, 56 e 198 cm. Restano 9,6 cm tra le colonne. Tra le file i vuoti sono di 166,6,
20,6 e 20,6 cm. La vista di gruppo isola questa disposizione da soffitto e arredi della mappa.

Il perno è al centro del piano di sospensione a quota 316 cm. L'FBX conserva gli ingombri originali
di 222,4 × 121,4 × 27,95 cm. Il punto inferiore arriva a 288,05 cm. L'intradosso del soffitto
della sala è a 316,5 cm. Nella scena fotografica i tamponi di posa da 5 mm sono un oggetto separato,
escluso dall'FBX insieme al fondale e alle luci d'area. Il piccolo distacco originale dal soffitto
rimane quindi invariato nel modello destinato alla stanza.

Si mantengono le sostituzioni di `MI_Petrolio` con il panno della regia, di `MI_Legno` e `MI_Noce`
con i due legni della sala, di `MI_Ottone` con l'ottone satinato e di `MI_LED` con la luce comune.
La [scheda 065](../../compiti/065-nuvola.md) riporta i comandi e i percorsi locali.
