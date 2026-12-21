# Prova del passaggio da Blender a Unreal anche su Windows PowerShell 5.1.
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\pezzi_ristoro.ps1"
$root = Split-Path $PSScriptRoot
$catalog = @{}
foreach ($line in Get-Content "$root\Source\VoxShow\Private\Character\VoxLoungeItems.inl" -Encoding UTF8) {
    if ($line -match '^VOX_ITEM\("(SM_\w+)", "(SM_\w+_P[0-9]+)",') {
        $catalog[$Matches[1]] += @($Matches[2])
    }
}
$total = 0
foreach ($name in $catalog.Keys) {
    $path = "$root\Saved\Modelli\fbx\$name.pieces.json"
    $items = @(Read-VoxLoungeItems $path $name $catalog[$name])
    foreach ($item in $items) {
        if ($item.nome -isnot [string] -or !(Test-Path -LiteralPath "$root\Saved\Modelli\fbx\$($item.nome).fbx")) {
            throw "FBX mancante per $($item.nome)"
        }
    }
    $total += $items.Count
}
if (!$total) { throw 'Catalogo vuoto' }
Write-Output "Ristoro: $total pezzi distinti da $($catalog.Count) modelli"
