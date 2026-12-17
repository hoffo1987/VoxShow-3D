# Esegue una prova locale con sette personaggi nel foyer, sulla build editor gia' compilata.
# powershell -NoProfile -ExecutionPolicy Bypass -File Tools\profilo_ue.ps1 -Profilo High
# Ogni avvio conserva traccia, registri, comandi, foto e CSV in Saved\ProfiliUE.
param([ValidateSet('High','Medium','Epic')][string]$Profilo = 'High')

. "$PSScriptRoot\comune.ps1"

function Invoke-VoxProfileProcess([string]$Exe, [string]$Arguments, [string]$Log) {
    # Una sola riga preserva le virgolette dei percorsi anche in Windows PowerShell 5.1.
    $process = Start-Process -FilePath $Exe -ArgumentList $Arguments -WindowStyle Hidden -PassThru
    try {
        $null = $process.Handle
        if (-not $process.WaitForExit(900000)) {
            # Chiudiamo soltanto il processo di questa prova.
            $null = $process.CloseMainWindow()
            if (-not $process.WaitForExit(30000)) { $process.Kill() }
            throw "Tempo esaurito dopo 15 minuti. Controllare $Log"
        }
        if ($process.ExitCode -ne 0) { throw "Uscita con codice $($process.ExitCode). Controllare $Log" }
        if (-not (Test-Path -LiteralPath $Log -PathType Leaf)) { throw "Registro assente in $Log" }
    } finally {
        $process.Dispose()
    }
}

function Get-VoxProfileWindow([string]$Log) {
    # Il primo timestamp del registro e' locale e arrotondato al secondo. Ricaviamo
    # invece lo zero dal tempo di inizializzazione e dai timestamp UTC al millisecondo.
    $culture = [Globalization.CultureInfo]::InvariantCulture
    $origin = $begin = $end = $null
    $success = $false
    $summary = ''
    foreach ($line in (Get-Content -LiteralPath $Log -Encoding UTF8)) {
        if ($line -notmatch '^\[([\d.\-:]+)\]\[\s*\d+\](.*)$') { continue }
        $stamp = $Matches[1]
        $message = $Matches[2]
        if ($message -match 'LogLoad: \(Engine Initialization\) Total time: ([0-9.]+) seconds') {
            $seconds = [double]::Parse($Matches[1], $culture)
            $origin = [datetime]::ParseExact($stamp, 'yyyy.MM.dd-HH.mm.ss:fff', $culture).AddSeconds(-$seconds)
        } elseif ($message -match 'LogChartCreation: Started creating FPS charts') {
            $begin = [datetime]::ParseExact($stamp, 'yyyy.MM.dd-HH.mm.ss:fff', $culture)
        } elseif ($message -match 'LogChartCreation: Stopped creating FPS charts') {
            $end = [datetime]::ParseExact($stamp, 'yyyy.MM.dd-HH.mm.ss:fff', $culture)
        } elseif ($message -match 'LogVoxShow: Display: (foto: gruppo di 7 corpi, [1-9]\d* intervalli, .*)') {
            $summary = $Matches[1]
        } elseif ($message -match 'Tracing Screenshot "1-davanti" taken with size: (\d+) x (\d+)') {
            if ($Matches[1] -ne '1920' -or $Matches[2] -ne '1080') {
                throw "Risoluzione effettiva $($Matches[1]) x $($Matches[2]) diversa da 1920 x 1080. Controllare $Log"
            }
        } elseif ($message -match 'foto: FATTO, 1 foto di Gruppo') {
            $success = $true
        }
    }
    if (-not ($success -and $summary -and $origin -and $begin -and $end) -or
        $begin -lt $origin -or ($end - $begin).TotalSeconds -lt 7.5) {
        throw "Prova di gruppo incompleta o tempi assenti. Controllare $Log"
    }
    # Cinque secondi centrali su otto, senza assestamento iniziale e cattura della foto.
    # La fotografia della memoria coincide con il primo istante della finestra.
    $middle = ($begin - $origin).TotalSeconds + ($end - $begin).TotalSeconds / 2
    [pscustomobject]@{
        Start = ($middle - 2.5).ToString('F4', $culture)
        End = ($middle + 2.5).ToString('F4', $culture)
        Summary = $summary
    }
}

Stop-VoxSeEditorAperto 'profilo' 'serve un solo Unreal alla volta'
$bin = Join-Path (Get-VoxEngine) 'Engine\Binaries\Win64'
$editor = Join-Path $bin 'UnrealEditor.exe'
$insights = Join-Path $bin 'UnrealInsights.exe'
foreach ($file in @($editor, $insights, $Uproject, "$Progetto\Content\VoxShow\Mappa\L_Casa.umap")) {
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) { throw "File assente in $file" }
}

$name = "$(Get-Date -Format 'yyyyMMdd-HHmmssfff')-$Profilo-$([guid]::NewGuid().ToString('N').Substring(0,8))"
$folder = (New-Item -ItemType Directory -Path "$Saved\ProfiliUE\$name").FullName.Replace('\','/')
Write-Output "Sessione $folder"
$trace = "$folder/Profilo.utrace"
$gameLog = "$folder/foto.log"
$analysisLog = "$folder/Insights.log"
$commands = "$folder/Comandi.txt"
$timers = "$folder/Timers.csv"
$memory = "$folder/Mem.csv"

# Vox.Foto scrive sempre in Saved/Foto/Gruppo. Isoliamo anche la sua cartella utente
# per conservare le immagini delle prove precedenti e ignorare le preferenze personali.
$photo = 'r.RDG.AsyncCompute 1,Vox.Foto SK_Persona luogo=foyer animazione=Fermo tempo=0.3 bocca=0 solocasa gruppo esci'
$gameArgs = "`"$Uproject`" /Game/VoxShow/Mappa/L_Casa -game -windowed -ResX=1920 -ResY=1080 " +
    "-nosplash -unattended -NoP4 -nosteam -nosound -VoxGroupSeconds=8 -Vox$Profilo " +
    '-trace=default,memalloc,memtag,assetmetadata,metadata,loadtime,gpu -llm ' +
    "-UserDir=`"$folder`" -tracefile=`"$trace`" -abslog=`"$gameLog`" -ExecCmds=`"$photo`""
Invoke-VoxProfileProcess $editor $gameArgs $gameLog
$window = Get-VoxProfileWindow $gameLog
Write-Output $window.Summary
if (-not (Test-Path -LiteralPath $trace) -or (Get-Item -LiteralPath $trace).Length -eq 0) {
    throw "Traccia assente o vuota. Controllare $gameLog"
}

# Gli interpreti dei comandi Insights trattano la barra inversa come carattere di escape.
$lines = @(
    "TimingInsights.ExportTimerStatistics `"$timers`" -startTime=$($window.Start) -endTime=$($window.End)"
    "MemoryInsights.ExportAllocs -Rule=aAf -TimeA=$($window.Start) -Output=`"$memory`" -MaxResults=0 -Columns=Size,Tag,Asset,ClassName"
)
[IO.File]::WriteAllLines($commands, [string[]]$lines, [Text.UTF8Encoding]::new($false))
$analysisArgs = "-OpenTraceFile=`"$trace`" -ABSLOG=`"$analysisLog`" -AutoQuit -NoUI -unattended " +
    "-ExecOnAnalysisCompleteCmd=`"@=$commands`""
Invoke-VoxProfileProcess $insights $analysisArgs $analysisLog

# Insights puo' chiudersi con codice zero anche dopo un errore di esportazione.
$report = Get-Content -LiteralPath $analysisLog -Raw -Encoding UTF8
if ($report -notmatch 'Exported timing statistics to file' -or
    $report -notmatch 'SUCCESS! Exported [1-9]\d* allocations') {
    throw "Esportazione incompleta. Controllare $analysisLog"
}
foreach ($file in @($timers, $memory)) {
    $rows = @(Get-Content -LiteralPath $file -TotalCount 2 -Encoding UTF8)
    if ($rows.Count -lt 2 -or -not $rows[1]) { throw "CSV privo di dati in $file" }
}
if ($report -match 'LogTraceServices: Error: \[MemAlloc\]') {
    Write-Warning "Insights segnala anomalie nelle allocazioni. Consultare $analysisLog prima di interpretare i dati."
}
Write-Output "Profilo $Profilo completato da $($window.Start) a $($window.End) s. CSV in $folder"
