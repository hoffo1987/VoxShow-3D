# Prova locale della sala. Prova-Sala.cmd apre il gioco e lascia i comandi al giocatore.
# -Verifica avvia invece il controllo automatico senza finestra né audio.
param([switch]$Verifica, [switch]$Leggera, [switch]$SenzaLumen, [switch]$SenzaNanite,
      [switch]$FilmTenda, [switch]$FilmOggetti, [switch]$SoloOggetti, [switch]$FilmFoglie,
      [switch]$SoloMicrofono, [switch]$FilmMicrofono, [switch]$FilmBraccio, [switch]$FilmLeggio, [switch]$FilmCuffie,
      [switch]$ControllaLuci, [switch]$ControllaArredi, [switch]$FilmSeduta,
      [switch]$ControllaCasa, [switch]$CasaPrima, [switch]$Cinema, [switch]$FilmCinema, [string]$VideoCinema,
      [switch]$Cabina, [switch]$FilmCabina, [switch]$FilmBanco, [switch]$FilmDettagli,
      [switch]$Bivio, [switch]$FilmAli, [switch]$FilmDettagliAli,
      [switch]$Ingresso, [switch]$FilmIngresso, [switch]$Ristoro, [switch]$FilmRistoro,
      [ValidateSet('High','Medium','Epic')][string]$Profilo = 'High', [switch]$Software)

$ErrorActionPreference = 'Stop'
try {
    . "$PSScriptRoot\comune.ps1"
    if ($FilmIngresso) { $Ingresso = $true }
    if ($FilmRistoro) { $Ristoro = $true }
    if ($Ristoro) {
        if ($FilmDettagliAli -or $FilmAli -or $Ingresso) { throw 'Usa una sola ripresa alla volta.' }
        $Bivio = $true
        $ControllaCasa = $true
    }
    if ($FilmDettagliAli -and ($FilmAli -or $Ingresso)) { throw "Scegli una sola ripresa delle ali o dell'ingresso." }
    if ($Ingresso) {
        if ($FilmAli) { throw 'Usa una sola ripresa alla volta.' }
        $Bivio = $true
        $ControllaCasa = $true
    }
    if ($FilmAli -or $FilmDettagliAli) { $Bivio = $true; $ControllaCasa = $true }
    if ($Bivio -and $CasaPrima) { throw 'Il confronto prima degli arredi si usa con -ControllaCasa in L_Casa.' }
    $livello = if ($Bivio) { 'L_Bivio' } else { 'L_Casa' }
    # La verifica dell'intera casa percorre le due ali anche nella mappa di gioco.
    if ($ControllaCasa -and !$CasaPrima) { $Bivio = $true }
    if ($FilmMicrofono -or $FilmBraccio) { $SoloMicrofono = $true }
    $altreProve = $FilmTenda -or $FilmOggetti -or $FilmFoglie -or $SoloOggetti
    if ($FilmDettagli) { $FilmBanco = $true }
    if ($FilmBanco) { $FilmCabina = $true }
    if ($FilmCabina) { $Cabina = $true }
    if ($FilmCabina -and -not $Verifica) { throw 'Usa -FilmCabina con -Verifica.' }
    if ($FilmCinema -or ($VideoCinema -and -not $Cabina)) { $Cinema = $true }
    if ($Cabina -and ($Cinema -or $altreProve -or $SoloMicrofono -or $FilmLeggio -or $FilmCuffie -or $ControllaLuci -or $ControllaArredi -or $FilmSeduta -or $ControllaCasa)) { throw 'Avvia la prova cabina separatamente.' }
    if ($FilmCinema -and -not $Verifica) { throw 'Usa -FilmCinema con -Verifica.' }
    if ($Cinema -and ($altreProve -or $SoloMicrofono -or $FilmLeggio -or $FilmCuffie -or $ControllaLuci -or $ControllaArredi -or $FilmSeduta -or $ControllaCasa)) { throw 'Avvia la prova cinema separatamente.' }
    if ($VideoCinema) {
        $VideoCinema = (Get-Item -LiteralPath $VideoCinema -ErrorAction Stop).FullName
        if ([IO.Path]::GetExtension($VideoCinema) -ne '.mp4') { throw 'Serve un MP4 locale.' }
    } elseif (($Cinema -or $Cabina -or ($Bivio -and !$Ingresso -and !$Ristoro -and !$FilmAli -and !$FilmDettagliAli)) -and -not (Test-Path -LiteralPath (Join-Path $Saved 'Cinema\StellaSette.mp4'))) {
        Write-Output 'Preparazione del film di prova con le voci italiane di Windows.'
        powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$PSScriptRoot\film_cinema.ps1"
        if ($LASTEXITCODE -ne 0) { throw 'Usa -VideoCinema con il percorso di un MP4 oppure prepara Stella sette.' }
    }
    if ($CasaPrima -and -not $ControllaCasa) { throw 'Usa -CasaPrima con -Verifica -ControllaCasa.' }
    if ($ControllaCasa -and ($altreProve -or $SoloMicrofono -or $FilmLeggio -or $FilmCuffie -or $ControllaLuci -or $ControllaArredi -or $FilmSeduta -or -not $Verifica)) { throw 'Usa -Verifica -ControllaCasa separatamente.' }
    if ($FilmSeduta -and ($altreProve -or $SoloMicrofono -or $FilmLeggio -or $FilmCuffie -or $ControllaLuci -or $ControllaArredi -or -not $Verifica)) { throw 'Usa -Verifica -FilmSeduta separatamente.' }
    if ($ControllaArredi -and ($altreProve -or $SoloMicrofono -or $FilmLeggio -or $FilmCuffie -or $ControllaLuci -or -not $Verifica)) { throw 'Usa -Verifica -ControllaArredi separatamente.' }
    if ($ControllaLuci -and ($altreProve -or $SoloMicrofono -or $FilmLeggio -or $FilmCuffie -or -not $Verifica)) { throw 'Usa -Verifica -ControllaLuci separatamente.' }
    if ($FilmCuffie -and ($altreProve -or $SoloMicrofono -or $FilmLeggio -or -not $Verifica)) { throw 'Per le cuffie usa -Verifica -FilmCuffie.' }
    if ($FilmLeggio -and ($altreProve -or $SoloMicrofono)) { throw 'La ripresa del leggio richiede un avvio separato.' }
    if (($altreProve -or $SoloMicrofono -or $FilmLeggio) -and -not $Verifica) { throw 'Le riprese automatiche richiedono -Verifica.' }
    if ($altreProve -and $SoloMicrofono) { throw 'La verifica del microfono va avviata separatamente dalle altre riprese.' }
    if ($FilmTenda -and $SoloOggetti) { throw 'La ripresa della tenda richiede la prova completa.' }
    Stop-VoxSeEditorAperto 'demo' 'serve un solo Unreal alla volta'

    if (-not (Test-Path -LiteralPath $Uproject -PathType Leaf)) {
        throw "Manca $Uproject. Apri Prova-Sala.cmd dalla cartella del progetto."
    }
    $exe = Join-Path (Get-VoxEngine) 'Engine\Binaries\Win64\UnrealEditor.exe'
    if (-not (Test-Path -LiteralPath $exe -PathType Leaf)) {
        throw "Manca $exe. Controlla l'installazione di Unreal Engine o il percorso UE_ROOT."
    }
    $necessari = @(
        'Binaries\Win64\UnrealEditor-VoxShow.dll'
        "Content\VoxShow\Mappa\$livello.umap"
        'Content\VoxShow\Modelli\Prova\S_ProvaVoce.uasset'
        'Content\VoxShow\Materiali\M_VoxTessuto.uasset'
        'Content\VoxShow\Materiali\M_VoxFotogramma.uasset'
        'Content\VoxShow\Materiali\M_VoxVetro.uasset'
        'Content\VoxShow\Materiali\T_Studio_Porto.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Microfono.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Seduta.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Proiettore.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_ScalaCabina.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_VanoScala.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_SoffittoCabina.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_ArchivioCabina.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_ConsolleCabina.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_BancoCabina.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_PareteBanco.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_ParquetCabina.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_BoiserieCabina.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_FoderaCabina.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_PassatoiaSala.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Poltrona.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_PannelloSala.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_AppliqueSala.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Fauteuil.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Popcorn.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Corsia.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_FilaSala.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_FronteFila.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_TendaSala.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Rosone.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_PortaleSala.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_CieloSala.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_PortaSala.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_LanternaSala.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_MascheraSala.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_DiffusoreSala.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Ribalta.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Rullo.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Morsetto.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Bilanciere.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Avambraccio.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Schermo.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Computer.uasset'
        'Content\VoxShow\Modelli\Stanze\SM_Piega.uasset'
        'Content\VoxShow\Modelli\Personaggi\SK_Persona.uasset'
        'Content\VoxShow\Modelli\Personaggi\SK_Persona_Skeleton.uasset'
    )
    foreach ($clip in 'Fermo', 'Cammina', 'Corsa', 'Destra', 'Sinistra', 'Indietro', 'CorsaDestra', 'CorsaSinistra', 'CorsaIndietro', 'Salto', 'Caduta', 'Atterraggio') {
        $necessari += "Content\VoxShow\Modelli\Personaggi\Animazioni\SK_Persona\SK_Persona_$clip.uasset"
    }
    foreach ($materiale in (Get-VoxStudioFinishes)) {
        $necessari += "Content\VoxShow\Materiali\$materiale.uasset"
    }
    foreach ($modello in 'Nuvola','Listelli','Diffrazione','Banco','Rack','Cuffie','Faro','Diffusore','Pianta','Finestra','Tavolino','Lettura','Tappeto','Archivio','OnAir','Scrivania','Leggio','BaseLeggio','SteloLeggio','Fogli','Divano','Sedia','Pannello','Stampe','Asta','Porta','Telaio',
        'Cuscino','Guanciale','Bobina','Rivista','Tazza','Libro','Frollino','Piattino','Occhiali','Tastiera','Mouse','Cursore') {
        $necessari += "Content\VoxShow\Modelli\Stanze\SM_$modello.uasset"
    }
    if (!$CasaPrima) {
        foreach ($model in Get-ChildItem -LiteralPath (Join-Path $Progetto 'Modelli\Ristoro') -File -Filter 'SM_*.py') {
            $necessari += "Content\VoxShow\Modelli\Ristoro\$($model.BaseName).uasset"
        }
        foreach ($surface in 'Velluto','Lana','Botanica','Maiolica','Breccia','Listoni','Noce','Olmo','Satinato','Canapa','Griglia','Panno','Alabastro','Serpentino','Corallo','Lacca','Vetreria','Opalino','Sfoglia','Frutta','Chantilly','Glassa','Bibite','Dispensa') {
            $necessari += "Content\VoxShow\Materiali\M_VoxRistoro$surface.uasset"
            foreach ($map in 'Tinta','Rilievo','Ruvido') {
                $necessari += "Content\VoxShow\Materiali\T_Ristoro${surface}_$map.uasset"
            }
        }
        foreach ($model in 'SM_Convocazioni','SM_AngoloLettura','SM_Guardaroba','SM_Caffetteria','SM_Interfono','SM_Programma','SM_VoltaRistoro','SM_Cielo02','SM_Cielo03','SM_Cielo04','SM_VoltaCabina','SM_Cielo06','SM_Cielo07','SM_Cielo08','SM_StudioAla01','SM_StudioAla02','SM_StudioAla03','SM_StudioAla04','SM_StudioAla05','SM_StudioAla06','SM_StudioAla07','SM_StudioAla08','SM_ParquetGiorno','SM_ParquetNotte','SM_FregioGiorno','SM_FregioNotte','SM_SogliaRistoro','SM_SogliaCabina') {
            $necessari += "Content\VoxShow\Modelli\Ali\$model.uasset"
        }
        foreach ($surface in 'Ristoro','Cabina','Feltro','Rovere','Frassino','Maglia','Anodizzato','Lino','Lacca') {
            $necessari += "Content\VoxShow\Materiali\M_VoxAli$surface.uasset"
            foreach ($map in 'Tinta','Rilievo','Ruvido') {
                $necessari += "Content\VoxShow\Materiali\T_Ali${surface}_$map.uasset"
            }
        }
        foreach ($pezzo in 'Caffe','Pellicola','Plafone','Accordo','VoxShow','BancoIngresso','LampadaIngresso',
            'Salotto','TavoloLettura','Imbotte','Seminato','NuvolaIngresso','AntaIngresso','Portone',
            'Quinte','Solchi','Felce','Ficus','Tramonto','Partitura','Bussola') {
            $necessari += "Content\VoxShow\Modelli\Ingresso\SM_$pezzo.uasset"
        }
        $necessari += 'Content\VoxShow\Materiali\M_VoxGraniglia.uasset','Content\VoxShow\Materiali\T_Graniglia_Tinta.uasset',
            'Content\VoxShow\Materiali\T_Graniglia_Ruvido.uasset','Content\VoxShow\Materiali\T_Graniglia_Rilievo.uasset'
        foreach ($surface in 'Radica','Brunito','Opalina','Saia','Verde','Rosso','Onice') {
            $necessari += "Content\VoxShow\Materiali\M_VoxFoyer$surface.uasset"
            foreach ($map in 'Tinta','Rilievo','Ruvido') {
                $necessari += "Content\VoxShow\Materiali\T_Foyer${surface}_$map.uasset"
            }
        }
    }
    foreach ($file in $necessari) {
        if (-not (Test-Path -LiteralPath (Join-Path $Progetto $file) -PathType Leaf)) {
            throw "Manca $file. Verifica Blender e i modelli di progetto UE con il manichino, poi esegui Tools\build.ps1 -Gioco."
        }
    }

    $prova = if ($FilmLeggio) { 'leggio' } elseif ($FilmBraccio) { 'braccio' } elseif ($SoloMicrofono) { 'microfono' } else { 'demo' }
    if ($ControllaLuci) { $prova = 'luci' }
    if ($ControllaArredi) { $prova = 'arredi' }
    if ($FilmSeduta) { $prova = 'seduta' }
    if ($ControllaCasa) { $prova = if ($CasaPrima) { 'casa-prima' } else { 'casa' } }
    if ($FilmCuffie) { $prova = 'cuffie' }
    if ($Cinema) { $prova = if ($FilmCinema) { 'focus' } else { 'cinema' } }
    if ($Cabina) { $prova = if ($FilmCabina) { 'visita-cabina' } else { 'cabina' } }
    if ($FilmBanco) { $prova = 'visita-banco' }
    if ($FilmDettagli) { $prova = 'visita-dettagli' }
    if ($Bivio) { $prova = if ($FilmAli) { 'ali' } elseif ($FilmDettagliAli) { 'dettagli-ali' } else { "bivio-$prova" } }
    if ($Ristoro) { $prova = if ($FilmRistoro) { 'film-ristoro' } else { 'ristoro' } }
    if ($Ingresso) { $prova = if ($FilmIngresso) { 'portone' } else { 'ingresso' } }
    $log = Join-Path $Logs $(if ($Leggera) { "$prova-leggera.log" } else { "$prova.log" })
    # Parametri della singola sessione. Non cambiano le preferenze delle altre partite.
    $lumen = [int](-not ($Leggera -or $SenzaLumen))
    $nanite = [int](-not ($Leggera -or $SenzaNanite))
    $riflessi = if ($Profilo -eq 'Medium') { 0 } else { $lumen }
    $limite = if ($SoloMicrofono) { 0 } else { 60 }
    $qualita = "t.MaxFPS $limite"
    # -VoxStudioLight applica in C++ lo stesso profilo anche fuori dalla demo.
    if (-not $Leggera) {
        $qualita += ",r.Nanite $nanite,r.Shadow.Virtual.Enable $nanite,r.Lumen.DiffuseIndirect.Allow $lumen,r.Lumen.Reflections.Allow $riflessi"
        $qualita += ',r.ScreenPercentage 100'
    }
    # Quando un bordo chiaro scopre lo sfondo scuro, scarta più rapidamente i vecchi campioni.
    # Conserva la risoluzione e la storia completa di TSR nelle zone stabili.
    $qualita += ',r.TSR.ShadingRejection.Mode 0,r.TSR.ShadingRejection.SampleCount 1'
    # La prova usa il suono locale. Steam, chat vocale e microfono restano disattivati solo per questo avvio.
    $dimensioni = if ($SoloMicrofono -or $FilmLeggio -or $FilmCuffie -or $ControllaLuci -or $ControllaArredi -or $FilmSeduta -or $ControllaCasa -or (($Cinema -or $Cabina) -and $Verifica)) { '-ResX=1920 -ResY=1080 -ForceRes' } else { '-ResX=1600 -ResY=900' }
    $riga = "`"$Uproject`" /Game/VoxShow/Mappa/$livello -game -VoxDemo -windowed $dimensioni " +
        '-nosplash -NoP4 -nosteam -ini:Engine:[OnlineSubsystem]:bHasVoiceEnabled=false,[Voice]:bEnabled=false ' +
        "`"-ExecCmds=$qualita`" `"-abslog=$log`""
    if ($Leggera) { $riga += ' -VoxStudioLight' }
    else { $riga += " -Vox$Profilo" }
    if ($Software) { $riga += ' -VoxSoftware' }
    if ($Cinema) { $riga += ' -VoxCinema' }
    if ($Cabina) { $riga += ' -VoxCabina' }
    if ($FilmCabina) { $riga += ' -VoxFilmCabina -UseFixedTimeStep -FPS=30' }
    if ($FilmBanco) { $riga += ' -VoxFilmBanco' }
    if ($FilmDettagli) { $riga += ' -VoxFilmDettagli' }
    if ($VideoCinema) { $riga += " -VoxCinemaVideo=`"$VideoCinema`"" }
    if ($FilmCinema) { $riga += ' -VoxFilmCinema -UseFixedTimeStep -FPS=30' }
    if ($Bivio) { $riga += ' -VoxBivio' }
    if ($Ingresso) { $riga += ' -VoxIngresso' }
    if ($FilmRistoro) { $riga += ' -VoxFilmRistoro -UseFixedTimeStep -FPS=24' }
    elseif ($Ristoro) { $riga += ' -VoxRistoro' }
    if ($FilmIngresso) { $riga += ' -VoxFilmIngresso -UseFixedTimeStep -FPS=24' }
    if ($FilmDettagliAli) { $riga += ' -VoxDettagliAli -UseFixedTimeStep -FPS=24' }
    if ($FilmAli) { $riga += ' -VoxFilmAli -UseFixedTimeStep -FPS=24' }
    if ($Verifica) {
        $riga += ' -VoxDemoVerifica -nosound -unattended'
        if ($SoloOggetti) { $riga += ' -VoxSoloOggetti' }
        if ($FilmTenda) { $riga += ' -VoxFilmTenda' }
        if ($FilmOggetti) { $riga += ' -VoxFilmOggetti' }
        if ($FilmFoglie) { $riga += ' -VoxFilmFoglie' }
        if ($SoloMicrofono) { $riga += ' -VoxSoloMicrofono' }
        if ($FilmMicrofono) { $riga += ' -VoxFilmMicrofono' }
        if ($FilmBraccio) { $riga += ' -VoxFilmBraccio' }
        if ($FilmLeggio) { $riga += ' -VoxFilmLeggio' }
        if ($ControllaLuci) { $riga += ' -VoxControllaLuci -UseFixedTimeStep -FPS=30' }
        if ($ControllaArredi) { $riga += ' -VoxControllaArredi -UseFixedTimeStep -FPS=30' }
        if ($FilmSeduta) { $riga += ' -VoxFilmSeduta -UseFixedTimeStep -FPS=30' }
        if ($ControllaCasa) { $riga += ' -VoxControllaCasa' }
        if ($CasaPrima) { $riga += ' -VoxCasaPrima' }
        if ($FilmCuffie) { $riga += ' -VoxFilmCuffie' }
        if ($FilmTenda -or $FilmOggetti -or $FilmFoglie -or $FilmMicrofono -or $FilmBraccio -or $FilmLeggio -or $FilmCuffie) {
            $riga += ' -UseFixedTimeStep -FPS=30'
        }
        Stop-VoxSeEditorAperto 'demo' 'serve un solo Unreal alla volta'
        # L'app 2D di Electron ha lo stesso nome. Il gioco Unreal è in Binaries\Win64.
        $inGioco = Get-Process -Name 'VoxShow','VoxShow-Win64-*' -ErrorAction SilentlyContinue |
            Where-Object { $_.Path -like '*\Binaries\Win64\VoxShow*.exe' }
        if ($inGioco) { throw 'VoxShow 3D è già aperto.' }
        $inizioRipresa = [DateTime]::UtcNow
        $p = Start-Process -FilePath $exe -WorkingDirectory $Progetto -ArgumentList $riga -WindowStyle Hidden -PassThru
        if (-not $p.WaitForExit(900000)) { throw "Controllo non concluso in 15 minuti. Registro in $log" }
        $esito = Select-String -Path $log -Pattern 'sala: (OK|ERRORE)' -Encoding UTF8 | Select-Object -Last 1
        if ($p.ExitCode -ne 0 -or -not $esito -or $esito.Line -notmatch 'sala: OK') {
            throw "Verifica fallita (codice $($p.ExitCode)). $($esito.Line) Registro in $log"
        }
        $livello = if ($Leggera) { 2 } else { @{ Medium=1; High=2; Epic=3 }[$Profilo] }
        $opzioni = @("r.Nanite=$nanite", "r.Shadow.Virtual.Enable=$nanite", "r.Lumen.DiffuseIndirect.Allow=$lumen", "r.Lumen.Reflections.Allow=$riflessi",
                     "sg.GlobalIlluminationQuality=$livello", "sg.ShadowQuality=$livello", "sg.ReflectionQuality=$livello", "r.AntiAliasingMethod=4")
        if ($Leggera) {
            $opzioni += 'r.ScreenPercentage=80','r.Shadow.MaxResolution=1024','r.TSR.History.ScreenPercentage=100','r.TSR.History.UpdateQuality=2','r.SSR.HalfResSceneColor=1'
        }
        foreach ($coppia in $opzioni) {
            if (-not (Select-String -Path $log -SimpleMatch "studio: $coppia" -Quiet)) { throw "Opzione grafica inattesa. Atteso $coppia. Registro in $log" }
        }
        if ($nanite -and -not (Select-String -Path $log -Pattern 'studio: Nanite=([1-9][0-9]*)/\1 SM6=1' -Quiet)) {
            throw "Verifica Nanite fallita. Controlla SM6 e i dati dei modelli in $log"
        }
        if (Select-String -Path $log -Pattern '/Game/VoxShow/Materiali/.*missing usage flag (Nanite|InstancedStaticMeshes)|Failed to compile Material .*?/Game/VoxShow/Materiali/' -Quiet) {
            throw "Materiale di VoxShow incompatibile con il profilo grafico. Controlla $log"
        }
        $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\SalaLeggera' } else { 'Foto\Sala' })
        $viste = '46-pianta','47-foglia','48-vaso','49-terra','50-rovere','51-corsia','52-foyer','53-innesti'
        if ($FilmFoglie) { $viste += 'strelitzia','strelitzia-fiore','strelitzia-profilo' }
        if ($SoloMicrofono) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\MicrofonoLeggera' } else { 'Foto\Microfono' })
            $viste = '1-ingresso','2-microfono','6-microfono','lettura','antipop','capsula','sospensione','lato'
            if ($FilmMicrofono) { $viste += 0..90 | ForEach-Object { 'microfono-{0:D3}' -f $_ } }
            if ($FilmBraccio) {
                $viste += 0..125 | ForEach-Object { 'braccio-{0:D3}' -f $_ }
                $viste += 'braccio-voce','braccio-ripristino'
                Select-String -Path $log -Pattern 'braccio: estremo' -Encoding UTF8 |
                    ForEach-Object { Write-Output ($_.Line -replace '^.*?braccio:', 'braccio:') }
            }
            $misura = Select-String -Path $log -Pattern 'microfono: 180 campioni,' -Encoding UTF8 | Select-Object -Last 1
            if (-not $misura) { throw "Misura incompleta a 1920x1080. Registro in $log" }
            $passo = if ($FilmMicrofono -or $FilmBraccio) { 'passo fisso a 30 fps' } else { 'tempo reale' }
            Write-Output "Vista 6 a 1920x1080, $passo, prima della scrittura dei fotogrammi."
            Write-Output ($misura.Line -replace '^.*?microfono:', 'microfono:')
        }
        if ($FilmLeggio) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\LeggioLeggera' } else { 'Foto\Leggio' })
            $viste = '5-leggio','leggio-basso','leggio-ripristino'
            $viste += 0..86 | ForEach-Object { 'leggio-{0:D3}' -f $_ }
            Select-String -Path $log -Pattern 'leggio: fotogramma' -Encoding UTF8 |
                ForEach-Object { Write-Output ($_.Line -replace '^.*?leggio:', 'leggio:') }
        }
        if ($FilmCuffie) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\CuffieLeggera' } else { 'Foto\Cuffie' })
            $viste = 'taglio','appoggio'
            $viste += 0..104 | ForEach-Object { 'cuffie-{0:D3}' -f $_ }
            Select-String -Path $log -Pattern 'cuffie: fotogramma' -Encoding UTF8 |
                ForEach-Object { Write-Output ($_.Line -replace '^.*?cuffie:', 'cuffie:') }
        }
        if ($ControllaLuci) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\LuciLeggera' } else { 'Foto\Luci' })
            $viste = foreach ($luce in 'lavanda','laguna','tramonto') {
                foreach ($tenda in 'aperta','chiusa') {
                    foreach ($vista in 'divano','regia','lettura') { "$luce-$tenda-$vista" }
                }
            }
            $viste += 'arrivo-regia','arrivo-lettura'
        }
        if ($ControllaArredi) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\ArrediLeggera' } else { 'Foto\Arredi' })
            $viste = 'seduta','bottone','plaid','lampada','mixer','jack','banco','pannello','vetro','noce'
        }
        if ($FilmSeduta) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\SedutaLeggera' } else { 'Foto\Seduta' })
            $viste = 0..134 | ForEach-Object { 'seduta-{0:D3}' -f $_ }
        }
        if ($ControllaCasa -and -not $CasaPrima) {
            $sorgenti = if ($Bivio) { 7 } else { 17 }
            $pannelli = if ($Bivio) { 14 } elseif ($Leggera) { 68 } else { 36 }
            if (-not (Select-String -Path $log -SimpleMatch "luce: casa, $sorgenti sorgenti sostituite, $pannelli pannelli, demo=1" -Quiet)) {
                throw "Illuminazione della casa incompleta. Vedi $log"
            }
        }
        if ($FilmIngresso) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\PortoneLeggera' } else { 'Foto\Portone' })
            $fine = Select-String -Path $log -Pattern 'ingresso: (\d+) fotogrammi' | Select-Object -Last 1
            if (!$fine) { throw 'Manca la ripresa del portone' }
            $conteggio = [int]$fine.Matches[0].Groups[1].Value
            $viste = for ($i=0; $i -lt $conteggio; $i++) { 'atrio-{0:D4}' -f $i }
        } elseif ($Ingresso) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\IngressoLeggera' } else { 'Foto\Ingresso' })
            $viste = 'partenza','bivio','tazza','bobina','panca','ritorno','terza-persona','ingresso','portone','maniglia',
                'marchio','lacca','banco','registro','tavolo','soffitto','seminato','scaglie','soglia','atrio',
                'lago','disco','felce','ficus','note','rientro','battenti','ventaglio','rosetta','cerniera',
                'medaglione','battuta','interno','vetrata','tessere','trama','interruttore','retro','porcellana',
                'sopraluce','intarsio','onice','filo'
            foreach ($vista in 'bivio','ingresso','portone','banco','soglia') {
                $misura = Select-String -Path $log -Pattern "$($vista): 180 campioni," | Select-Object -Last 1
                if (!$misura) { throw "Manca la misura di $vista. Vedi $log" }
                Write-Output ($misura.Line -replace '^.*Display: ', '')
            }
        } elseif ($FilmRistoro) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\FilmRistoroLeggera' } else { 'Foto\FilmRistoro' })
            if (!(Select-String -Path $log -Pattern 'dettagli: 864 fotogrammi' -Quiet)) { throw 'Ripresa incompleta del ristoro' }
            $viste = 0..863 | ForEach-Object { 'sala-{0:D4}' -f $_ }
        } elseif ($Ristoro) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\RistoroLeggera' } else { 'Foto\Ristoro' })
            $viste = 'soglia','insieme','caffe','espresso','merenda','bibite','calcio','divano','tavolo','luci','ascolto','dischi','ritorno','pavimento','poltrona','dal-bar','parete','righe','scorte','dolci',
                'orologio','serra','coppe','cuffie','vinile','campo','coperta','intarsio','uscita','vasi','pausa','salone','tessuto','radio',
                'bottiglieria','sifoni','sciroppi','elisir','miscele','torta','vetrina','frutta','aranciata','gassosa','chicchi','macinino','biscotti','crema','cappuccino','morbidi','quaderno','ampli','legno','arco'
        } elseif ($FilmDettagliAli) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\DettagliAliLeggera' } else { 'Foto\DettagliAli' })
            $fine = Select-String -Path $log -Pattern 'dettagli: (\d+) fotogrammi' | Select-Object -Last 1
            if (!$fine -or [int]$fine.Matches[0].Groups[1].Value -ne 780) { throw 'Ripresa incompleta dei dettagli delle ali' }
            $viste = 0..779 | ForEach-Object { 'ali-{0:D4}' -f $_ }
        } elseif ($FilmAli) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\AliLeggera' } else { 'Foto\Ali' })
            $viste = foreach ($lato in 'sx','dx') {
                $fine = Select-String -Path $log -Pattern "ali: $lato (\d+) fotogrammi" | Select-Object -Last 1
                if (!$fine) { throw "Camminata incompleta $lato" }
                $conteggio = [int]$fine.Matches[0].Groups[1].Value
                for ($i=0; $i -lt $conteggio; $i++) { '{0}-{1:D4}' -f $lato,$i }
            }
        } elseif ($ControllaCasa -and $Bivio) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\BivioLeggera' } else { 'Foto\Bivio' })
            $viste = 'partenza','bivio','tazza','bobina','panca','ritorno','terza-persona','ristoro','cabina','cinema','platea','stanza-1','laterale','film-laterale','dopo-film','ribalta'
            foreach ($lato in 'sx','dx') {
                $viste += "imbocco-$lato","fondo-$lato","ala-$lato","porta-$lato"
                $viste += "isola-$lato","ascolto-$lato","teca-$lato","arco-$lato","volta-$lato","lampada-$lato","fregio-$lato","pavimento-$lato","arrivo-$lato"
            }
            $viste += "giradischi","mixer","tastiera","piatto","leggio","costumi","orario","jack","chiamata","macina"
            $viste += 1,2,3,4,5,8 | ForEach-Object { 'sosta-{0:D2}' -f $_ }
            $viste += "spazio-06","spazio-07"
            $viste += "centralino","cuffia","ricevitore","strumento","griglia","linee","tasti","doghe","melodia","microfono-storico","cinepresa","sassofono","faro-set"
            $viste += 1..8 | ForEach-Object { 'cielo-{0:D2}' -f $_ }
            $viste += 1..8 | ForEach-Object { 'parete-{0:D2}' -f $_ }
            foreach ($vista in 'bivio','ala-sx','ala-dx','cinema','stanza-1') {
                $misura = Select-String -Path $log -Pattern "$($vista): 180 campioni," | Select-Object -Last 1
                if (!$misura) { throw "Manca la misura di $vista. Vedi $log" }
                Write-Output ($misura.Line -replace '^.*Display: ', '')
            }
        } elseif ($ControllaCasa) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\CasaLeggera' } else { 'Foto\Casa' })
            $viste = 'corridoio','targa','ingresso','foyer','accoglienza','ristoro','ristoro-tavolo','stanza-2','stanza-3','stanza-4','stanza-5','stanza-6','stanza-7','stanza-8','cabina'
            if ($CasaPrima) { $cartella += 'Prima' }
            else { $viste += 'rampa','platea','proiezione','poltrone' }
            $misure = Select-String -Path $log -Pattern '(corridoio|foyer|ristoro|stanza-2|proiezione): 180 campioni,'
            $attese = if ($CasaPrima) { 4 } else { 5 }
            if ($misure.Count -ne $attese) { throw "Misure della casa incomplete. Vedi $log" }
            $misure | ForEach-Object { Write-Output ($_.Line -replace '^.*Display: ', '') }
        }
        if ($Cinema) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\CinemaLeggera' } else { 'Foto\Cinema' })
            if ($FilmCinema) { $viste = @(0..211 | ForEach-Object { 'luci-{0:D3}' -f $_ }) + @(0..132 | ForEach-Object { 'focus-{0:D3}' -f $_ }) }
            else {
                $viste = 'platea','ingresso','schermo','palco','balconata','poltrone','popcorn','applique','volta','passatoia','retro','sipario','fila','diffusione','sospensione','uscita','uscita-frontale','uscita-palco','uscita-opposta','maniglione','cerniera','cuscini','scocca','bracciolo','poggiatesta','numero','rivestimento','targa','gradino','scala-laterale','cassa','passi-buio','accesa','transizione','buio','pausa','laterale','seduto','sfocatura','film','ritorno'
                $viste += 'ribalta','palcoscenico'
                $viste += 'intradosso','traversa','ripresa-aria','quinta','gradinata'
                $misure = Select-String -Path $log -Pattern '(platea|palco): 180 campioni,'
                if ($misure.Count -ne 2) { throw "Misure della platea incomplete. Vedi $log" }
                $misure | ForEach-Object { Write-Output ($_.Line -replace '^.*Display: ', '') }
            }
        }
        if ($Cabina) {
            $cartella = Join-Path $Saved $(if ($Leggera) { 'Foto\CabinaLeggera' } else { 'Foto\Cabina' })
            $viste = 'salita','passaggio','discesa','corrimano','sbarco','cabina','proiettore','trasporto','ottica','bobina','pannello','banco','giuntatrice','riavvolgitore','archivio','ritorno','insieme','macchina'
            $viste += 'pavimento','orologio','binari','parete-scala','alzata','ingranaggi','plancia'
            $viste += 'strumenti','tavolo','visore','quadranti','mixer','tastiera','mobile','volta-cabina','aspirazione','interruttori','pedana','documenti','raccoglitori','cassetti','pannelli'
            $viste += 'rastrelliera','lame','nastri','molle','intradosso-cabina','sospensione','raccordi','diffusori-cabina'
            if ($FilmCabina) {
                $prefisso = if ($FilmDettagli) { 'dettagli' } elseif ($FilmBanco) { 'banco' } else { 'visita' }
                $viste = @(0..374 | ForEach-Object { "$prefisso-{0:D3}" -f $_ })
            }
        }
        foreach ($vista in $viste) {
            $foto = Get-Item -LiteralPath (Join-Path $cartella "$vista.png") -ErrorAction SilentlyContinue
            if (-not $foto -or $foto.Length -eq 0 -or $foto.LastWriteTimeUtc -lt $inizioRipresa) {
                throw "Manca la foto aggiornata $vista in $cartella"
            }
        }
        if ($FilmTenda) {
            foreach ($indice in 0..144) {
                $nome = 'Foto\Tenda\tenda-{0:D3}.png' -f $indice
                $foto = Get-Item -LiteralPath (Join-Path $Saved $nome) -ErrorAction SilentlyContinue
                if (-not $foto -or $foto.Length -eq 0 -or $foto.LastWriteTimeUtc -lt $inizioRipresa) {
                    throw "Manca un fotogramma aggiornato della tenda in $nome"
                }
            }
        }
        if ($FilmFoglie) {
            foreach ($indice in 0..96) {
                $nome = 'Foto\Foglie\foglie-{0:D3}.png' -f $indice
                $foto = Get-Item -LiteralPath (Join-Path $Saved $nome) -ErrorAction SilentlyContinue
                if (-not $foto -or $foto.Length -eq 0 -or $foto.LastWriteTimeUtc -lt $inizioRipresa) {
                    throw "Manca un fotogramma aggiornato delle foglie in $nome"
                }
            }
        }
        if ($FilmOggetti) {
            $ripresa = Select-String -Path $log -Pattern 'oggetti: 19 corpi, ([0-9]+) fotogrammi' | Select-Object -Last 1
            if (-not $ripresa) { throw "Non trovo la durata della prova con gli oggetti in $log" }
            $totale = [int]$ripresa.Matches[0].Groups[1].Value
            if ($totale -lt 300) { throw "Ripresa incompleta degli oggetti: $totale fotogrammi" }
            for ($n=0; $n -lt $totale; $n++) {
                $nome = 'Foto\Oggetti\presa-{0:D3}.png' -f $n
                $foto = Get-Item -LiteralPath (Join-Path $Saved $nome) -ErrorAction SilentlyContinue
                if (-not $foto -or $foto.Length -eq 0 -or $foto.LastWriteTimeUtc -lt $inizioRipresa) {
                    throw "Manca un fotogramma aggiornato in $nome"
                }
            }
        }
        Write-Output ($esito.Line -replace '^.*?sala:', 'sala:')
        exit 0
    } else {
        if ($Cabina) { Write-Output 'Cabina di proiezione. P per provare le bobine e il ritorno video e per fermare la prova. H per la guida.' }
        elseif ($Cinema) { Write-Output 'Sala cinema. G per il film a tutto schermo e per tornare. F per sederti, P per la pausa, I per le luci e H per la guida.' }
        else { Write-Output "Apertura di $livello in Unreal. Il caricamento richiede qualche istante." }
        Write-Output 'Lascia aperta questa finestra. Si chiude appena la sala è pronta.'
        $avvio = [DateTime]::UtcNow
        $p = Start-Process -FilePath $exe -WorkingDirectory $Progetto -ArgumentList $riga -PassThru
        while (([DateTime]::UtcNow - $avvio).TotalSeconds -lt 900) {
            if ($p.WaitForExit(750)) { throw "Unreal si è chiuso all'avvio. Registro in $log" }
            $fileLog = Get-Item -LiteralPath $log -ErrorAction SilentlyContinue
            if ($fileLog -and $fileLog.LastWriteTimeUtc -ge $avvio) {
                $coda = Get-Content -LiteralPath $log -Tail 160 -Encoding UTF8 -ErrorAction SilentlyContinue
                if ($coda -match 'sala: ERRORE') { throw "La sala non è pronta. Registro in $log" }
                if ($coda -match 'sala: pronta') { exit 0 }
            }
        }
        Write-Output "Unreal è ancora aperto. Registro in $log"
    }
} catch {
    Write-Output "Impossibile aprire la sala. $($_.Exception.Message)"
    exit 1
}
exit 0
