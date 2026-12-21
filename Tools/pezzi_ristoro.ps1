# ConvertFrom-Json di Windows PowerShell 5.1 emette l'intero array in un solo
# passaggio. Con @(... | ConvertFrom-Json) il nome di un pezzo diventa una lista.
function Read-VoxLoungeItems([string]$Path, [string]$Model, [string[]]$Expected) {
    [object[]]$items = Get-Content -LiteralPath $Path -Raw -Encoding UTF8 | ConvertFrom-Json
    if (!$Expected -or $items.Count -ne $Expected.Count) {
        throw "Catalogo diverso per $Model. Verificare Tools/ristoro_pezzi.py e ricompilare."
    }
    for ($i = 0; $i -lt $items.Count; $i++) {
        $item = $items[$i]
        if ($item.nome -isnot [string] -or $item.nome -cne $Expected[$i] -or
            $item.triangoli_fonte -le 0 -or $item.collisioni -lt 1) {
            throw "Pezzo $i di $Model non valido. Controllare $Path e il catalogo."
        }
        $item
    }
}
