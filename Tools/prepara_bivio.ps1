# Richiede la base del 031 già pronta. Non rigenera la mappa condivisa né le finiture dello studio.
param([switch]$SoloMappa)

. "$PSScriptRoot\comune.ps1"
$models = 'SM_Caffe','SM_Pellicola','SM_Nastro','SM_Intarsio','SM_Plafone'
$assets = @('Content/VoxShow/Mappa/L_Bivio.umap',
    'Content/VoxShow/Materiali/M_VoxGraniglia.uasset','Content/VoxShow/Materiali/T_Graniglia_Tinta.uasset')
if (!$SoloMappa) {
    $assets += $models | ForEach-Object { "Content/VoxShow/Modelli/Ingresso/$_.uasset" }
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
    if (!$SoloMappa) {
        Assert-VoxBivioIdle
        & "$PSScriptRoot\modelli.ps1" -Modello $models -RiusaMateriali -AttendiTurno
        if ($LASTEXITCODE -eq 2) { exit 2 }
        if ($LASTEXITCODE) { throw 'Importazione degli arredi non riuscita.' }
    }
    Assert-VoxBivioIdle
    & "$PSScriptRoot\genera_mappa.ps1" -Bivio
    if ($LASTEXITCODE -eq 2) { exit 2 }
    if ($LASTEXITCODE) { throw 'Generazione di L_Bivio non riuscita.' }
} finally {
    $failed = @()
    foreach ($lock in $held) {
        git lfs unlock --id=$($lock.id)
        if ($LASTEXITCODE) { $failed += $lock.id }
    }
    Pop-Location
    if ($failed) { throw "Blocchi da rilasciare per ID $($failed -join ', ')" }
}
