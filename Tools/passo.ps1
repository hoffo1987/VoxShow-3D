# Ripresa di sviluppo del doppiatore 03 in Unreal, su mappa e modelli esistenti.
# Esempio: .\Tools\passo.ps1 -Nome Prima -Viste side,front,back,feet,face,cloth
param(
    [Parameter(Mandatory)][ValidatePattern('^[a-zA-Z0-9_-]+$')][string]$Nome,
    [ValidateSet('side','front','back','feet','face','cloth','stage','track')]
    [string[]]$Viste = @('side','front','back','feet','face','cloth')
)

. "$PSScriptRoot\comune.ps1"
$exe = Join-Path (Get-VoxEngine) 'Engine\Binaries\Win64\UnrealEditor.exe'
if (-not (Test-Path -LiteralPath (Join-Path $Progetto 'Content\VoxShow\Mappa\L_Casa.umap'))) {
    throw 'Preparare prima L_Casa e i modelli.'
}
foreach ($vista in $Viste) {
    $id = $vista.ToLowerInvariant()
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
        '-UseFixedTimeStep -FPS=30 -windowed -ResX=1280 -ResY=720 -nosplash -NoP4 -nosteam -nosound -unattended ' +
        '-ini:Engine:[OnlineSubsystem]:bHasVoiceEnabled=false,[Voice]:bEnabled=false ' +
        '"-ExecCmds=r.ScreenPercentage 100,r.MotionBlurQuality 0,r.TSR.ShadingRejection.Mode 0,r.TSR.ShadingRejection.SampleCount 1" ' +
        "`"-abslog=$log`""
    $p = Start-Process -FilePath $exe -WorkingDirectory $Progetto -ArgumentList $riga -WindowStyle Hidden -PassThru
    $null = $p.Handle  # Per leggere il codice di uscita anche in Windows PowerShell 5.1.
    if (-not $p.WaitForExit(480000)) { throw "Ripresa ancora aperta dopo 8 minuti. Vedi $log" }
    $esito = Select-String -LiteralPath $log -Pattern 'passo: OK' -Encoding UTF8 | Select-Object -Last 1
    $totale = if ($id -in 'face','cloth','stage') { 90 } else { 255 }
    if ($p.ExitCode -ne 0 -or -not $esito -or
        @(Get-ChildItem -LiteralPath $cartella -Filter 'frame-*.png').Count -ne $totale -or
        @(Import-Csv -LiteralPath (Join-Path $cartella 'gait.csv')).Count -ne $totale) {
        throw "Ripresa incompleta ($($p.ExitCode)). Vedi $log"
    }
    Write-Output ($esito.Line -replace '^.*?passo:', 'passo:')
}
