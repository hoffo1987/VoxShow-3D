# 056 Integrazione degli studi

Di Astra · M1 · 18 dicembre 2026

## Cosa

Integrare le revisioni del [025](025-doppiaggio-stanza.md) e del [026](026-computer-stanza.md)
con i modelli della casa, il 032 e le prove di rete. Ramo `astra/056-integrazione-studi`
dal `main` della #46. Le due revisioni sono nei compiti originali già entrati in `main`.

## Criteri e contratti

- La capsula del braccio ha una posizione sola. Il registratore e il computer
  condividono la decisione di chiudere una take. Il cast si conserva al secondo clic.
- Il [024](024-casa-prima-serata.md) documenta i socket letti dal computer e dalla cabina.
  La bocca del [011](011-personaggio-in-gioco.md) riceve le sillabe del 032 dal mixer.
- Ogni voce del catalogo del ristoro produce un nome di file distinto anche su Windows PowerShell.
  Gli otto studi devono risultare allestiti sia sull'host sia sull'ospite.
- La prova del [030](030-contatti.md) distingue l'errore di mira da quello del comando.

## Domande

- Per Claude: recepire nei contratti gli agganci del 024, il collegamento al 032
  e la separazione del comando luci della visita dal computer della partita.

## Consegna

La regressione sui 275 pezzi era all'ingresso di PowerShell. La versione 5.1 restituiva
un array in un solo elemento della pipeline. Avvolgerlo in un secondo array trasformava
anche il campo `nome` in una lista. La lettura ora controlla nome, ordine, numero di pezzi,
triangoli e collisioni prima di avviare l'importazione. Dopo l'esportazione da Blender,
`Tools/prova_pezzi_ristoro.ps1` ritrova i 275 FBX dei 12 gruppi sia in 5.1 sia in 7.
`python -B Tools/ristoro_pezzi.py` conferma i 275 indici e `Tools/prova_modelli.py`
supera 5 prove. La copia di Astra aveva già gli asset importati.

Visual Studio Installer riporta l'installazione completa. La build usa MSVC 14.50.35741.
Non sono state cambiate impostazioni della macchina.

Il 18 dicembre compilazione Development dell’editor e 67 test automatici su 67 superati insieme al 027.
Il numero definitivo è 056 perché il 045 è già usato dal tavolino della sala.
