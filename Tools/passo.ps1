# Ripresa di sviluppo del doppiatore 03 in Unreal, su mappa e modelli esistenti.
# Esempio: .\Tools\passo.ps1 -Nome Prima -Viste side,front,back,feet,face,cloth
# .\Tools\passo.ps1 -Nome Partita -Viste play  # 12 s di input e frenate in corridoio
# .\Tools\passo.ps1 -Nome Scatto24 -Viste play24  # 12 s a 24 Hz, con cammino più lungo
# .\Tools\passo.ps1 -Nome Gesti24 -Viste acting24  # stessi input di play24, dettagli di braccia, mani e viso
# .\Tools\passo.ps1 -Nome Ciocche03 -Viste locks24  # stessi input di play24, profilo, ciocche, maniche e sguardo
param(
    [Parameter(Mandatory)][ValidatePattern('^[a-zA-Z0-9_-]+$')][string]$Nome,
    [ValidateSet('side','front','back','feet','face','cloth','stage','track','play','play24','acting24','locks24')]
    [string[]]$Viste = @('side','front','back','feet','face','cloth')
)

. "$PSScriptRoot\comune.ps1"
$exe = Join-Path (Get-VoxEngine) 'Engine\Binaries\Win64\UnrealEditor.exe'
if (-not (Test-Path -LiteralPath (Join-Path $Progetto 'Content\VoxShow\Mappa\L_Casa.umap'))) {
    throw 'Preparare prima L_Casa e i modelli.'
}
foreach ($vista in $Viste) {
    $id = $vista.ToLowerInvariant()
    $hz = if ($id -in 'play24','acting24','locks24') { 24 } else { 30 }
    $gioco = $id -eq 'play' -or $hz -eq 24
    $cartella = Join-Path $Saved "ProveAstra\$Nome\$id"
    $log = Join-Path $Logs "passo-$Nome-$id.log"
    if ((Test-Path -LiteralPath $cartella) -or (Test-Path -LiteralPath $log)) {
        throw "Ripresa $Nome/$id già presente. Scegli un altro nome."
    }
    # Anche prima del primo cl.exe UnrealBuildTool può tenere occupato Build.bat.
    Stop-VoxSeEditorAperto 'passo' 'una sola istanza di Unreal'
    $build = @(Get-CimInstance Win32_Process -Filter "Name='dotnet.exe' OR Name='UnrealBuildTool.exe'" |
        Where-Object { $_.CommandLine -match 'UnrealBuildTool|AutomationTool' })
    if ($build.Count) { throw 'Attendere la fine della compilazione Unreal prima di registrare.' }
    if ((Get-VoxRamLibera) -lt 3) { throw 'Memoria disponibile sotto 3 GB.' }
    $riga = "`"$Uproject`" /Game/VoxShow/Mappa/L_Casa -game -VoxDemo -VoxGait=$Nome -VoxView=$id " +
        "-UseFixedTimeStep -FPS=$hz -windowed -ResX=1280 -ResY=720 -nosplash -NoP4 -nosteam -nosound -unattended " +
        '-ini:Engine:[OnlineSubsystem]:bHasVoiceEnabled=false,[Voice]:bEnabled=false ' +
        '"-ExecCmds=r.ScreenPercentage 100,r.MotionBlurQuality 0,r.TSR.ShadingRejection.Mode 0,r.TSR.ShadingRejection.SampleCount 1" ' +
        "`"-abslog=$log`""
    $p = Start-Process -FilePath $exe -WorkingDirectory $Progetto -ArgumentList $riga -WindowStyle Hidden -PassThru
    $null = $p.Handle  # Per leggere il codice di uscita anche in Windows PowerShell 5.1.
    if (-not $p.WaitForExit(480000)) { throw "Ripresa ancora aperta dopo 8 minuti. Vedi $log" }
    $esito = Select-String -LiteralPath $log -Pattern 'passo: OK' -Encoding UTF8 | Select-Object -Last 1
    $totale = if ($id -in 'face','cloth','stage') { 90 } elseif ($gioco) { 12*$hz } else { 255 }
    if ($p.ExitCode -ne 0 -or -not $esito -or
        @(Get-ChildItem -LiteralPath $cartella -Filter 'frame-*.png').Count -ne $totale -or
        @(Import-Csv -LiteralPath (Join-Path $cartella 'gait.csv')).Count -ne $totale) {
        throw "Ripresa incompleta ($($p.ExitCode)). Vedi $log"
    }
    if ($gioco) {
        # Le etichette descrivono i comandi impartiti. Controlla che la capsula abbia risposto.
        $pose = @(Import-Csv -LiteralPath (Join-Path $cartella 'gait.csv'))
        $fineCorse = 86,287
        $inizioDiagonali = 132
        $durata = 21
        if ($hz -eq 24) {
            $fineCorse = 83,229
            $inizioDiagonali = 114
            $durata = 16
            $cammino = 0
            for ($n = 0; $n -lt $totale; $n++) {
                $punto = $pose[$n]
                if ([int]$punto.frame -ne $n -or [math]::Abs([double]$punto.time - $n/$hz) -gt .00001) {
                    throw "Intervallo inatteso al fotogramma $n. Vedi $cartella\gait.csv"
                }
                if ([double]$punto.root_x -lt 400 -or [double]$punto.root_x -gt 2100 -or
                    [double]$punto.root_y -lt -120 -or [double]$punto.root_y -gt 30) {
                    throw "Uscita dal percorso nel corridoio al fotogramma $n. Vedi $cartella\gait.csv"
                }
                if ($punto.phase -eq 'walk' -and [math]::Abs([double]$punto.speed - 155) -lt 1) { $cammino++ }
            }
            if ($cammino -lt 2*$hz) { throw "Cammino a regime inferiore a due secondi. Vedi $cartella\gait.csv" }
        }
        foreach ($fine in $fineCorse) {
            if ([double]$pose[$fine].speed -lt 340 -or [double]$pose[$fine+$hz/2].speed -gt 1) {
                throw "Corsa o frenata mancata al fotogramma $fine. Vedi $cartella\gait.csv"
            }
        }
        foreach ($tratto in 0..3) {
            $partenza = $inizioDiagonali - 1 + $durata*$tratto
            $da = $pose[$partenza]
            $a = $pose[$partenza + $durata]
            $dx = [double]$a.root_x - [double]$da.root_x
            $dy = [double]$a.root_y - [double]$da.root_y
            if ($tratto -ge 2) { $dx = -$dx }
            if ($tratto % 2) { $dy = -$dy }
            if ($dx -lt 40 -or $dy -lt 40) { throw "Diagonale $($tratto+1) incompleta. Vedi $cartella\gait.csv" }
        }
    }
    Write-Output ($esito.Line -replace '^.*?passo:', 'passo:')
}
