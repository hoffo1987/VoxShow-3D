# Importazione delle esportazioni controllate in Blender MCP, senza ricostruire i modelli.
# Leggere il numero del compito dal collegamento dell'inventario, non dall'ordine dei file.
function Read-VoxEntranceExports([string]$Root, [string[]]$Names) {
    $paths = @{}
    foreach ($row in Get-Content -LiteralPath (Join-Path $Root 'docs/arte/inventario-ingresso.md') -Encoding UTF8) {
        if ($row -cmatch '^\| [0-9]{2} \| `(SM_\w+)` \| .*\]\(([0-9]{3})-[^)]+\.md\)') {
            $paths.Add($Matches[1],(Join-Path $Root "Saved/$($Matches[2])"))
        }
    }
    Push-Location -LiteralPath $Root
    try {
        $locks = git lfs locks --verify --json | ConvertFrom-Json
        if ($LASTEXITCODE -ne 0) { throw 'Elenco dei blocchi LFS non disponibile.' }
    } finally { Pop-Location }

    $verified = @{}
    foreach ($name in $Names) {
        if (!$paths.ContainsKey($name)) { throw "$name non presente nell'inventario completato" }
        if ("Content/VoxShow/Modelli/Ingresso/$name.uasset" -cnotin $locks.ours.path) {
            throw "$name senza blocco LFS di questa utenza"
        }
        $folder = $paths[$name]
        if ($name -eq 'SM_Ficus') {
            foreach ($part in 'M_VoxFicusIngresso','MI_FicusIngresso','T_FicusIngresso_Tinta','T_FicusIngresso_Rilievo','T_FicusIngresso_Ruvido') {
                if ("Content/VoxShow/Materiali/$part.uasset" -cnotin $locks.ours.path) {
                    throw "$part senza blocco LFS di questa utenza"
                }
            }
            foreach ($kind in 'Tinta','Rilievo','Ruvido') {
                if (!(Test-Path -LiteralPath (Join-Path $folder "mappe/T_Ficus_$kind.png"))) {
                    throw "Manca la mappa $kind del ficus di ingresso"
                }
            }
        }
        $source = Get-Item -LiteralPath (Join-Path $folder "$name.fbx")
        $report = Join-Path $folder 'esportazione.json'
        if (!(Test-Path -LiteralPath $report)) { $report = Join-Path $folder 'misure.json' }
        $data = Get-Content -LiteralPath $report -Encoding UTF8 -Raw | ConvertFrom-Json
        $errors = if ($null -ne $data.scarto_mm) { $data.scarto_mm } else { $data.scarti_mm }
        if (!$source.Length -or $source.LastWriteTimeUtc -gt (Get-Item -LiteralPath $report).LastWriteTimeUtc -or
            $null -eq $errors -or !@($errors).Count -or
            @($errors | Where-Object { $null -eq $_ -or [Math]::Abs([double]$_) -ge 0.001 }).Count) {
            throw "$name senza riscontro FBX aggiornato"
        }
        if ($data.esito) {
            $count = $data.esito.triangoli
            $slots = @($data.slot)
        } else {
            $count = $data.fbx.triangoli
            $slots = @($data.fbx.materiali)
        }
        if ($count -le 0 -or !$slots.Count) { throw "Dati di esportazione incompleti per $name" }
        foreach ($slot in $slots) {
            if ($slot -cnotmatch '^MI_\w+$' -or
                !(Test-Path -LiteralPath (Join-Path $Root "Content/VoxShow/Materiali/$slot.uasset"))) {
                throw "$name senza materiale $slot"
            }
        }
        $verified.Add($name,[pscustomobject]@{
            nome=$name; area='Ingresso'; fbx=($source.FullName -replace '\\','/')
            triangoli_fonte=[int]$count; materiali=$slots
        })
    }
    return $verified
}
