# Dopo demo.ps1 -Verifica -FilmAli. Considera solo i fotogrammi contati da questa esecuzione.
param([switch]$Leggera, [switch]$Ingresso)
. "$PSScriptRoot\comune.ps1"
$capture = if ($Ingresso) { 'Portone' } else { 'Ali' }
$log = Join-Path $Logs $(if ($Leggera) { "$capture-leggera.log" } else { "$capture.log" })
$folder = Join-Path $Saved $(if ($Leggera) { "Foto\${capture}Leggera" } else { "Foto\$capture" })
if (!(Select-String -Path $log -Pattern 'sala: OK' -Quiet)) { throw "Verifica incompleta in $log" }

$takes = if ($Ingresso) { 'atrio' } else { 'sx','dx' }
foreach ($side in $takes) {
    $pattern = if ($Ingresso) { 'ingresso: (\d+) fotogrammi' } else { "ali: $side (\d+) fotogrammi" }
    $end = Select-String -Path $log -Pattern $pattern | Select-Object -Last 1
    if (!$end) { throw "Nessun conteggio per $side in $log" }
    $frames = [int]$end.Matches[0].Groups[1].Value
    $stem = if ($Leggera) { "Camminata-leggera-$side" } else { "Camminata-$side" }
    if ($Ingresso) { $stem = if ($Leggera) { 'Ingresso-leggera' } else { 'Ingresso' } }
    $film = Join-Path $Saved "$stem.mp4"
    $inputFiles = Join-Path $folder "$side-%04d.png"
    & ffmpeg -v error -y -threads 2 -framerate 24 -start_number 0 -i $inputFiles -frames:v $frames -c:v libx264 -threads 3 -crf 17 -preset fast -pix_fmt yuv420p -movflags +faststart $film
    if ($LASTEXITCODE) { throw "Codifica fallita per $side" }
    $probe = & ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames -of json $film | ConvertFrom-Json
    $track = $probe.streams[0]
    if ($track.width -ne 1920 -or $track.height -ne 1080 -or [int]$track.nb_frames -ne $frames) {
        throw "Controllare risoluzione e durata di $film"
    }
    Write-Output "$film ($frames fotogrammi a 24 fps)"
}
