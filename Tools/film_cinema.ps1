# Genera il corto originale solo sul PC della prova. Richiede Windows PowerShell, due voci italiane, Pillow e ffmpeg.
$ErrorActionPreference = 'Stop'
$folder = Join-Path (Split-Path $PSScriptRoot) 'Saved\Cinema'
New-Item $folder -ItemType Directory -Force | Out-Null
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$speech = [Windows.Media.SpeechSynthesis.SpeechSynthesizer,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]
$streamType = [Windows.Media.SpeechSynthesis.SpeechSynthesisStream,Windows.Media.SpeechSynthesis,ContentType=WindowsRuntime]
$asTask = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.IsGenericMethod -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
} | Select-Object -First 1
$voices = @($speech::AllVoices | Where-Object Language -eq 'it-IT' | Sort-Object DisplayName)
if (!$voices.Count) { throw 'Serve una voce italiana di Windows per il corto di prova.' }
$lines = @('Torre, qui Stella sette. Ho perso il sentiero tra le nuvole.',
           'Segui le luci lungo il lago. Vedi il faro?',
           'Aspetta... quello che lampeggia?',
           'Proprio lui. Bentornata a casa.')
for ($i=0; $i -lt $lines.Count; $i++) {
    $speaker = New-Object Windows.Media.SpeechSynthesis.SpeechSynthesizer
    $speaker.Voice = $voices[(1-$i%2)%$voices.Count]
    $task = $asTask.MakeGenericMethod($streamType).Invoke($null,@($speaker.SynthesizeTextToStreamAsync($lines[$i])))
    $buffer = $task.GetAwaiter().GetResult()
    $stream = [System.IO.WindowsRuntimeStreamExtensions]::AsStreamForRead($buffer)
    $out = [IO.File]::Create((Join-Path $folder "$i.wav"))
    try { $stream.CopyTo($out) } finally { $out.Dispose(); $stream.Dispose(); $speaker.Dispose() }
}
python "$PSScriptRoot\film_cinema.py" "$folder"
if ($LASTEXITCODE -ne 0) { throw 'Impossibile generare il corto.' }
