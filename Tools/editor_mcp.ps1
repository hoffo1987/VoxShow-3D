# Apre l'editor senza finestra con il server di Unreal MCP acceso (http://localhost:8000/mcp), per gli agenti.
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\editor_mcp.ps1                 apre e aspetta il server
#   powershell -ExecutionPolicy Bypass -File Tools\editor_mcp.ps1 -SenzaGrafica   più leggero, ma niente foto
#   powershell -ExecutionPolicy Bypass -File Tools\editor_mcp.ps1 -Ferma          chiude l'editor aperto da qui
# Poi:  node Tools\mcp_unreal.js python <script.py>   oppure   node Tools\mcp_unreal.js call ...
# L'editor aperto così tiene bloccati i moduli: per compilare, prima -Ferma. Quello che non è salvato si perde.

param([switch]$Ferma, [switch]$SenzaGrafica, [int]$Attesa = 240)

. "$PSScriptRoot\comune.ps1"

$filePid = Join-Path $Saved 'editor-mcp.pid'
$porta = 8000

function Test-VoxPorta {
    $c = New-Object Net.Sockets.TcpClient
    try { $c.Connect('127.0.0.1', $porta); return $true } catch { return $false } finally { $c.Close() }
}

function Get-VoxEditorMcp {
    if (-not (Test-Path $filePid)) { return $null }
    $p = Get-Process -Id ([int](Get-Content $filePid)) -ErrorAction SilentlyContinue
    if ($p -and $p.ProcessName -like 'UnrealEditor*') { return $p }
    Remove-Item $filePid -ErrorAction SilentlyContinue
    return $null
}

$aperto = Get-VoxEditorMcp
if ($Ferma) {
    if (-not $aperto) { Write-Output 'editor MCP: non era aperto da qui'; exit 0 }
    $aperto.Kill()
    $aperto.WaitForExit(30000) | Out-Null
    Remove-Item $filePid -ErrorAction SilentlyContinue
    Write-Output "editor MCP: chiuso (processo $($aperto.Id))"
    exit 0
}
if ($aperto -and (Test-VoxPorta)) { Write-Output "editor MCP: già aperto (processo $($aperto.Id)), server su http://localhost:$porta/mcp"; exit 0 }
if (-not $aperto -and (Test-VoxPorta)) {
    Write-Output "editor MCP: la porta $porta è già occupata (un editor aperto a mano con il server acceso?)"
    exit 1
}

$grafica = if ($SenzaGrafica) { '-nullrhi' } else { '-RenderOffscreen' }
$log = Join-Path $Logs 'editor-mcp.log'
Remove-Item $log -ErrorAction SilentlyContinue
$argomenti = "`"$Uproject`" `"-abslog=$log`" " +
    '-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=True ' +
    "-unattended -nosplash -nosound -NoP4 $grafica"
$p = Start-Process -FilePath (Get-VoxEditorCmd) -ArgumentList $argomenti -PassThru -WindowStyle Hidden `
    -RedirectStandardOutput (Join-Path $Logs 'editor-mcp-console.log') -RedirectStandardError (Join-Path $Logs 'editor-mcp-console.err')
Set-Content -Path $filePid -Value $p.Id -Encoding ascii

# Il server risponde prima che l'editor abbia finito di caricare: si aspetta che esegua davvero uno script.
$prova = Join-Path $Saved 'editor-mcp-pronto.py'
Set-Content -Path $prova -Value "'pronto'" -Encoding ascii
$node = Get-Command node -ErrorAction SilentlyContinue
$inizio = Get-Date
while (((Get-Date) - $inizio).TotalSeconds -lt $Attesa) {
    if ($p.HasExited) { Write-Output "editor MCP: ERRORE, l'editor si è chiuso (registro in $log)"; exit 1 }
    if (Test-VoxPorta) {
        $pronto = (-not $node) -or ((& node (Join-Path $PSScriptRoot 'mcp_unreal.js') python $prova 2>$null) -match 'pronto')
        if ($pronto) {
            Write-Output "editor MCP: aperto (processo $($p.Id)), server su http://localhost:$porta/mcp, pronto dopo $([int]((Get-Date) - $inizio).TotalSeconds) s"
            exit 0
        }
    }
    Start-Sleep -Seconds 3
}
Write-Output "editor MCP: ERRORE, l'editor non è pronto dopo $Attesa s (registro in $log)"
exit 1
