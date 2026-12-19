# Richiede la base del 031 già pronta. Non rigenera la mappa condivisa né le finiture dello studio.
param([switch]$SoloMappa, [switch]$SoloArredi, [string[]]$Modello, [switch]$SoloFinitureAli, [switch]$SoloFinitureRistoro, [switch]$SoloLivello, [switch]$SeMancanoFiniture)

. "$PSScriptRoot\comune.ps1"
# Con tutte le finiture già presenti aggiorna soltanto volumi, porte e partenza.
if ($SoloLivello) {
    if ($SoloMappa -or $SoloArredi -or $Modello -or $SoloFinitureAli -or $SoloFinitureRistoro) { throw 'Usa -SoloLivello da solo.' }
    $SoloMappa = $true
}
$models = 'SM_Caffe','SM_Pellicola','SM_Plafone',
    'SM_VoxShow','SM_Portone','SM_AntaIngresso','SM_Salotto','SM_TavoloLettura',
    'SM_BancoIngresso','SM_LampadaIngresso','SM_Imbotte','SM_NuvolaIngresso','SM_Accordo','SM_Seminato',
    'SM_Quinte','SM_Solchi','SM_Felce','SM_Ficus','SM_Tramonto','SM_Partitura','SM_Bussola'
$wingModels = 'SM_Convocazioni','SM_AngoloLettura','SM_Guardaroba','SM_Caffetteria','SM_Interfono','SM_Programma','SM_VoltaRistoro','SM_Cielo02','SM_Cielo03','SM_Cielo04','SM_VoltaCabina','SM_Cielo06','SM_Cielo07','SM_Cielo08','SM_StudioAla01','SM_StudioAla02','SM_StudioAla03','SM_StudioAla04','SM_StudioAla05','SM_StudioAla06','SM_StudioAla07','SM_StudioAla08','SM_ParquetGiorno','SM_ParquetNotte','SM_FregioGiorno','SM_FregioNotte','SM_SogliaRistoro','SM_SogliaCabina'
$models += $wingModels
$loungeModels = @(Get-ChildItem -LiteralPath (Join-Path $Progetto 'Modelli\Ristoro') -File -Filter 'SM_*.py' | Sort-Object Name | ForEach-Object BaseName)
$models += $loungeModels
if ($SoloFinitureRistoro -and ($SoloFinitureAli -or $SoloMappa -or $SoloArredi -or $Modello)) { throw 'Usa -SoloFinitureRistoro da solo.' }
if ($SoloFinitureAli -and ($SoloMappa -or $SoloArredi -or $Modello)) { throw 'Usa -SoloFinitureAli da solo.' }
if ($SoloMappa -and ($SoloArredi -or $Modello)) { throw 'Usa -SoloMappa da solo.' }
if ($Modello) {
    foreach ($name in $Modello) { if ($models -notcontains $name) { throw "Modello sconosciuto $name" } }
    $models = @($models | Where-Object { $Modello -contains $_ })
}
$assets = @('Content/VoxShow/Mappa/L_Bivio.umap',
    'Content/VoxShow/Materiali/M_VoxGraniglia.uasset','Content/VoxShow/Materiali/T_Graniglia_Tinta.uasset',
    'Content/VoxShow/Materiali/T_Graniglia_Ruvido.uasset','Content/VoxShow/Materiali/T_Graniglia_Rilievo.uasset')
foreach ($surface in 'Radica','Brunito','Opalina','Saia','Verde','Rosso','Onice') {
    $assets += "Content/VoxShow/Materiali/M_VoxFoyer$surface.uasset"
    foreach ($map in 'Tinta','Rilievo','Ruvido') {
        $assets += "Content/VoxShow/Materiali/T_Foyer${surface}_$map.uasset"
    }
}
if ($SoloFinitureAli) { $assets = @() }
foreach ($surface in 'Ristoro','Cabina','Feltro','Rovere','Frassino','Maglia','Anodizzato','Lino','Lacca') {
    $assets += "Content/VoxShow/Materiali/M_VoxAli$surface.uasset"
    foreach ($map in 'Tinta','Rilievo','Ruvido') {
        $assets += "Content/VoxShow/Materiali/T_Ali${surface}_$map.uasset"
    }
}
if ($SoloFinitureRistoro) { $assets = @() }
if (!$SoloFinitureAli) {
    foreach ($surface in 'Velluto','Lana','Botanica','Maiolica','Breccia','Listoni','Noce','Olmo','Satinato','Canapa','Griglia','Panno','Alabastro','Serpentino','Corallo','Lacca','Vetreria','Opalino','Sfoglia','Frutta','Chantilly','Glassa','Bibite','Dispensa') {
        $assets += "Content/VoxShow/Materiali/M_VoxRistoro$surface.uasset"
        foreach ($map in 'Tinta','Rilievo','Ruvido') {
            $assets += "Content/VoxShow/Materiali/T_Ristoro${surface}_$map.uasset"
        }
    }
}
if ($SoloLivello -or $SeMancanoFiniture) {
    $missing = @($assets | Where-Object { $_.EndsWith('.uasset') -and !(Test-Path -LiteralPath (Join-Path $Progetto $_)) })
    if ($SeMancanoFiniture) {
        if (!$SoloMappa -or $SoloLivello) { throw 'Usa -SeMancanoFiniture con -SoloMappa.' }
        if (!$missing.Count) { exit 0 }
    } elseif ($missing.Count) { throw "Manca $($missing[0]). Esegui prima prepara_bivio.ps1 -SoloMappa." }
}
if ($SoloLivello) {
    $assets = @('Content/VoxShow/Mappa/L_Bivio.umap')
}
if ($SoloArredi) { $assets = @() }
if (!$SoloMappa -and !$SoloFinitureAli -and !$SoloFinitureRistoro) {
    foreach ($name in $models) {
        $area = if ($loungeModels -contains $name) { 'Ristoro' } elseif ($wingModels -contains $name) { 'Ali' } else { 'Ingresso' }
        $assets += "Content/VoxShow/Modelli/$area/$name.uasset"
        if ($name -eq 'SM_Ficus') {
            foreach ($part in 'M_VoxFicusIngresso','MI_FicusIngresso','T_FicusIngresso_Tinta','T_FicusIngresso_Rilievo','T_FicusIngresso_Ruvido') {
                $assets += "Content/VoxShow/Materiali/$part.uasset"
            }
        }
    }
}

function Assert-VoxBivioIdle {
    # Fra il primo controllo e l'ultimo blocco LFS può iniziare un altro turno.
    $until = [DateTime]::UtcNow.AddMinutes(6)
    do {
        $busy = @(Get-Process -Name 'UnrealEditor*','LiveCoding*','VoxShow*','cl','link','MSBuild','UnrealBuildTool','ShaderCompile*' -ErrorAction SilentlyContinue |
            Where-Object { $_.ProcessName -notlike 'VoxShow*' -or $_.Path -like '*\Binaries\Win64\VoxShow*.exe' })
        $build = Get-CimInstance Win32_Process -Filter "Name='dotnet.exe' OR Name='blender.exe'" |
            Where-Object { $_.CommandLine -match 'UnrealBuildTool|AutomationTool|--background| -b |--python' }
        if (!$busy -and !$build) { break }
        if ([DateTime]::UtcNow -gt $until) { throw 'Riprovare al termine della compilazione o della sessione di Unreal.' }
        Start-Sleep -Seconds 3
    } while ($true)
    Get-Process -Name 'blender' -ErrorAction SilentlyContinue | ForEach-Object { Write-Output "Blender già aperto, PID $($_.Id)" }
}

Push-Location -LiteralPath $Progetto
$held = @()
try {
    Assert-VoxBivioIdle
    & python -B "$PSScriptRoot\prova_bivio.py"
    if ($LASTEXITCODE) { throw 'Geometria del bivio non valida.' }
    foreach ($path in 'Binaries/Win64/UnrealEditor-VoxShow.dll','Content/VoxShow/Materiali/M_VoxSatinato.uasset',
             'Content/VoxShow/Materiali/T_Smalto_Rilievo.uasset','Content/VoxShow/Materiali/T_Smalto_Ruvido.uasset',
             'Content/VoxShow/Modelli/Stanze/SM_Porta.uasset','Content/VoxShow/Modelli/Stanze/SM_Telaio.uasset',
             'Content/VoxShow/Modelli/Stanze/SM_Piega.uasset','Content/VoxShow/Modelli/Stanze/SM_Finestra.uasset') {
        if (!(Test-Path -LiteralPath $path -PathType Leaf)) { throw "Manca la base del 034, file $path" }
    }
    $taken = @(git lfs locks --json | ConvertFrom-Json)
    if ($LASTEXITCODE) { throw 'Elenco dei blocchi non disponibile.' }
    foreach ($path in $assets) {
        if ($taken.path -contains $path) { throw "Già bloccato $path" }
        $lock = git lfs lock $path --json | ConvertFrom-Json
        if ($LASTEXITCODE -or !$lock.id) { throw "Blocco non ottenuto per $path" }
        $held += $lock
        Write-Output "Bloccato $path ($($lock.id))"
    }
    if (!$SoloMappa -and !$SoloFinitureAli -and !$SoloFinitureRistoro) {
        Assert-VoxBivioIdle
        & "$PSScriptRoot\modelli.ps1" -Modello $models -RiusaMateriali -AttendiTurno
        if ($LASTEXITCODE -eq 2) { exit 2 }
        if ($LASTEXITCODE) { throw 'Importazione degli arredi non riuscita.' }
    }
    if (!$SoloArredi) {
        Assert-VoxBivioIdle
        & "$PSScriptRoot\genera_mappa.ps1" -Bivio -SoloFinitureAli:$SoloFinitureAli -SoloFinitureRistoro:$SoloFinitureRistoro -SoloLivello:$SoloLivello
        if ($LASTEXITCODE -eq 2) { exit 2 }
        if ($LASTEXITCODE) { throw 'Generazione di L_Bivio non riuscita.' }
    }
} finally {
    $failed = @()
    foreach ($lock in $held) {
        git lfs unlock --id=$($lock.id)
        if ($LASTEXITCODE) { $failed += $lock.id }
    }
    Pop-Location
    if ($failed) { throw "Blocchi da rilasciare per ID $($failed -join ', ')" }
}
