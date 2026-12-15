# Apre l'editor senza finestra con il server di Unreal MCP acceso (http://localhost:8000/mcp), per gli agenti.
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\editor_mcp.ps1                 apre e aspetta il server
#   powershell -ExecutionPolicy Bypass -File Tools\editor_mcp.ps1 -SenzaGrafica   più leggero, ma niente foto
#   powershell -ExecutionPolicy Bypass -File Tools\editor_mcp.ps1 -Ferma          chiude l'editor aperto da qui
# Poi:  node Tools\mcp_unreal.js python <script.py>   oppure   node Tools\mcp_unreal.js call ...
# L'editor aperto così tiene bloccati i moduli: per compilare, prima -Ferma. Quello che non è salvato si perde.

param([switch]$Ferma, [switch]$SenzaGrafica, [int]$Attesa = 240)

. "$PSScriptRoot\comune.ps1"

$porta = 8000

function Test-VoxPorta {
    $c = New-Object Net.Sockets.TcpClient
    try { $c.Connect('127.0.0.1', $porta); return $true } catch { return $false } finally { $c.Close() }
}

# L'identità sta in Saved\editor-mcp.json (comune.ps1): si chiude solo l'editor aperto da qui, e nel dubbio niente.
$aperto = Get-VoxEditorMcp
if ($Ferma) {
    if (-not $aperto) {
        if (Test-Path $FileEditorMcp) {
            $id = (Get-Content $FileEditorMcp -Raw | ConvertFrom-Json).Id
            Write-Output "editor MCP: FERMO, non sono sicuro che il processo $id sia l'editor aperto da qui (non è un editor di questo progetto): non lo chiudo. Se è un editor, chiudilo a mano."
            exit 1
        }
        Write-Output 'editor MCP: non era aperto da qui'
        exit 0
    }
    $aperto.Kill()
    $aperto.WaitForExit(30000) | Out-Null
    Remove-Item $FileEditorMcp -ErrorAction SilentlyContinue
    Write-Output "editor MCP: chiuso (processo $($aperto.Id))"
    exit 0
}

if ($aperto) {
    if (Test-VoxPorta) { Write-Output "editor MCP: già aperto (processo $($aperto.Id)), server su http://localhost:$porta/mcp"; exit 0 }
    $p = $aperto   # aperto da qui ma non ancora pronto: si aspetta lui, senza aprirne un secondo
    $log = Join-Path $Logs 'editor-mcp.log'
} else {
    # Un editor aperto a mano, con o senza il server: non se ne apre un secondo.
    Stop-VoxSeEditorAperto 'editor MCP' 'non se ne apre un secondo sullo stesso progetto'
    if (Test-VoxPorta) {
        Write-Output "editor MCP: la porta $porta è già occupata da un altro programma"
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
    Get-VoxIdentita $p | ConvertTo-Json | Set-Content -Path $FileEditorMcp -Encoding UTF8
}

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
