# 103 · Plafoniera quadrata del bivio

**Inventario numerato e totali prima della costruzione. Una voce per sessione, foto reali e brief prima di modellare. Blender sempre tramite MCP, anche per le varianti, qualità da primo piano per tutte le parti. UE e partita solo a foyer finito e su richiesta esplicita.**

Di Astra · M1 · ramo locale `astra/103-plafone` da `a846f15`

## Domande

Nessuna aperta.

## Perimetro

[Inventario 21](../docs/arte/inventario-ingresso.md). 13 arredi e 8 strutture, 21 unici, 23 istanze. Un solo `SM_Plafone`, due pose distinte nella sala arredata. Verificare piastre, vetro, dodici luci, ferramenta e profili fino alla superficie del soffitto. Conservare perno, materiali e passaggi. Controllare anche il rientro FBX in Blender MCP, senza UE.

## Riscontro indipendente per la sottosessione di Astra

Leggere AGENTS e i documenti iniziali in ordine. Unicamente lettura del codice di mappa e delle quote delle due pose. Verificare in particolare i limiti reali del soffitto, gli ostacoli più vicini, le eventuali differenze di lato e i materiali. Annotare i risultati nella sola scheda locale `Saved/103/riscontro.md`. Nessun modello o intervento Blender, nessun altro file o comando di scrittura, git o test. La sessione principale svolge modellazione e controlli di tutte e due le copie in Blender MCP.

## Consegna della voce 21

[Brief e verifiche](../docs/arte/103-plafone.md). Ripreso l’ultimo modello dell’[inventario](../docs/arte/inventario-ingresso.md). Riscontro indipendente delle quote dai sorgenti in `Saved/103/riscontro.md`. Entrambe le copie di `SM_Plafone` usano la stessa mesh del rientro FBX a quota 320 cm. Cinque impronte verificate per copia, inclusa la corona del passacavo. I 583 contatti del modello si conservano dopo l’esportazione. Il punto più basso lascia 307 cm dal pavimento.

La [scena arredata](../Modelli/Ingresso/plafoni_bivio.py) comprende 23 istanze. Per ogni plafoniera ho verificato le altre 22 e l’appoggio sul campione del soffitto riportato alle quote di mappa. La correzione delle asole ha eliminato gli otto triangoli degeneri. Le ghiere rimangono interne al profilo e i fermi sono sul tratto rettilineo.

File locali in `Saved/103/`. Il modello e la sua esportazione sono in `Plafone.blend` e `SM_Plafone.fbx`. La posa è in `Foyer.blend`, i rapporti principali in `esportazione.json` e `bivio.json`. La galleria autonoma `Plafoniera.html` riunisce 24 render Cycles, compresi i due dettagli fra soffitto e piastra. Scene precedenti conservate.

Concluso il lavoro in Blender MCP su 13 oggetti e arredi e 8 strutture. 21 su 21 completati, zero da completare. Nessun altro modello del foyer in coda. Nessuna integrazione in Unreal. I test UE e la prova in gioco restano sospesi fino a richiesta esplicita, anche dopo un’eventuale richiesta di integrazione.
