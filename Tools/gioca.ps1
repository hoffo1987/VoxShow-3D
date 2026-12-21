# Avvia la partita con i moduli della copia locale. La visita della sala usa demo.ps1.
param([switch]$Controlla, [switch]$Leggera, [switch]$SenzaSteam)

. "$PSScriptRoot\comune.ps1"
$exe = Join-Path (Get-VoxEngine) 'Engine\Binaries\Win64\UnrealEditor.exe'
foreach ($file in @($exe, $Uproject,
    (Join-Path $Progetto 'Binaries\Win64\UnrealEditor-VoxShow.dll'),
    (Join-Path $Progetto 'Content\VoxShow\Mappa\L_Casa.umap'),
    (Join-Path $Progetto 'Content\VoxShow\Materiali\MI_CopioneSx.uasset'),
    (Join-Path $Progetto 'Content\VoxShow\Materiali\MI_Terminale.uasset'))) {
    if (!(Test-Path -LiteralPath $file -PathType Leaf)) { throw "Copia incompleta. Manca $file" }
}
$options = @("`"$Uproject`"", '/Game/VoxShow/Mappa/L_Casa', '-game', '-nosplash', '-NoP4')
if ($Leggera) { $options += '-VoxStudioLight' }
if ($SenzaSteam) { $options += '-nosteam' }
if ($Controlla) {
    Write-Output "Partita pronta. $exe $options"
    exit 0
}
Stop-VoxSeEditorAperto 'partita'
Start-Process -FilePath $exe -ArgumentList $options -WorkingDirectory $Progetto
