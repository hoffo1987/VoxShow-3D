# 042 Strelitzia dello studio

Di Astra · Consegnato · M1 · 17 dicembre 2026

## Cosa

Prima rifinitura chiesta dall'utente, un modello alla volta. Pianta dello studio di
registrazione completa di vaso, sottovaso e terriccio. [Brief, fotografie e criteri
visivi per i modelli successivi](../docs/arte/strelitzia.md).

## Criteri

- [x] I due fiori hanno aperture diverse. Il blu esce dalla spata senza perforare i sepali.
- [x] Distinguere le età delle foglie, la lancia, la costa, le guaine e gli strappi.
- [x] Leggere nei primi piani profilo tornito, vetrina, fregio a rilievo, terra,
  corteccia, perlite e fibre. Mantenere visibile il tramonto dalla stanza.
- [x] Conservare scala, perno, collisione, i 18 getti e la risposta al contatto.
- [x] Verificare l'aggiornamento della mesh precedente, gli atlanti e le riprese in Unreal.

## Contratti usati

`SM_Pianta` in `Modelli/Stanze`. La posa di ogni istanza e i nomi delle mappe restano
invariati. La modifica si vede anche nelle altre collocazioni della stessa mesh.
Il vaso resta rigido. In UV1 e UV2 restano indice, peso, distanza e lato di ogni getto.

## Domande

- Per Claude, nella revisione del codice, aggiornare la sezione modelli dei contratti
  con i due slot `MI_Strelitzia` e `MI_Gres` e i relativi atlanti. Il primo è il solo
  materiale mobile. Il lettore C++ accetta anche la pianta precedente a sette sezioni mobili.

## Consegna

Ramo `astra/042-strelitzia`. Si generano localmente FBX, sei mappe e undici asset
Unreal. Le sorgenti sono `Modelli/Stanze/SM_Pianta.py`, `Modelli/regina.py` e
`Modelli/vaso.py`. Gli script in `Tools` verificano anche le dipendenze degli atlanti.
`FVoxFoliage` collega un'unica istanza dinamica per esemplare. La demo salva tre nuove
inquadrature quando si chiede la sequenza delle foglie.

### Ripetere le verifiche

A editor chiuso, con le risorse della casa già generate, dopo aver bloccato i file
da rigenerare come previsto da `COLLABORAZIONE.md`. Oltre alla mesh, per ciascuna
delle serie `Strelitzia` e `Gres` servono `M_Vox`, `MI_` e le tre texture `T_`
con suffissi `_Tinta`, `_Rilievo` e `_Ruvido`.

```powershell
. ./Tools/comune.ps1
& (Get-VoxBlender) -b --factory-startup --python-exit-code 1 --python Tools/prova_strelitzia.py
python -B Tools/prova_modelli.py
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/build.ps1 -Gioco -SenzaModelli -SenzaMappa
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/modelli.ps1 -Modello SM_Pianta -RiusaMateriali
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/test.ps1 -SenzaBuild
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/demo.ps1 -Verifica -SoloOggetti -FilmFoglie
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/demo.ps1 -Verifica -SoloOggetti -FilmFoglie -Leggera
```

Guardare in `Saved/Foto/Sala` e `SalaLeggera` le immagini 46–49, 53 e le tre
`strelitzia*.png`. I 97 fotogrammi della rivista sono in `Saved/Foto/Foglie`.
Ogni nuova ripresa riscrive la sequenza.

### Riscontri sul PC

- Blender 5.3.1, 290.932 triangoli, 90,95 × 63,05 × 170 cm. Il test esamina
  orientamento e chiusura delle superfici, peso alla base, area delle UV, normali,
  collegamento di ciascun getto, incroci tra getti sopra le guaine e contatti
  fra spata, arancio e blu su entrambi i fiori a riposo.
- Unreal 5.9, compilazione Development di editor e gioco. Aggiornamento dalla
  vecchia mesh e seconda importazione con Nanite, due slot agganciati, una UCX
  e 43.638 triangoli di riserva. La prova della sala usa le risorse preesistenti
  in lettura e un livello di scrittura isolato per il ramo 042.
- Controlli Python superati per importatore (6), pianta della casa (79) e bivio (22).
- Suite Unreal completa superata, 53 su 53 in 55 s. Per l'esecuzione isolata si
  è limitata la sovrapposizione alle risorse in `Content`, lasciando a FFmpeg
  e al lettore dei pack la stessa cartella temporanea fisica.
- Confronto della nuova mesh e della precedente con la stessa versione della
  sala e la stessa luce in High. Riprese 46–49 e 53 a camera invariata.
- Durante la costruzione Unreal segnala normali e binormali quasi nulle.
  Lettura successiva della riserva salvata con `ProceduralMeshLibrary.get_section_from_static_mesh`,
  indice di dettaglio 0. Nessuna normale nulla sui 12.059 vertici referenziati
  nella prima sezione e sui 49.359 della seconda. Il profilo leggero semplifica
  comunque la curva del labbro, la punta delle foglie e i granelli di polline.
- Sala prove con profilo High e leggero. 2.887 sonde, 0 contatti per il lancio
  a vuoto, 9 nella chioma e 18 scambi fra lamine. Il picco di 16,34 cm rientra
  a 0,00 cm dopo 3,27 s. Lo sfioramento sposta le foglie di 8,67 cm. La risposta
  resta locale alla demo come da contratto.
- Il pacchetto Windows 0.0.4 resta quello già distribuito. Questa consegna riguarda
  il sorgente e la verifica locale, senza una nuova distribuzione.
