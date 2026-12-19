# Fotografa un modello di Astra nella casa (compito 007): il gioco si apre in finestra sulla mappa, il modello va nel
# luogo scelto (di solito il foyer) e la macchina fotografica lo riprende da davanti, di tre quarti e di lato. Le
# foto vanno in Saved\Foto\<modello>\ (1-davanti.png, 2-tre-quarti.png, 3-lato.png).
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\foto.ps1 -Modello SM_Leggio
#   ... -Modello SK_Persona -Animazione Cammina -Tempo 0.5 -Bocca 0.8     il personaggio a metà passo, a bocca aperta
#   ... -Luogo stanza_1                                                    un altro luogo della pianta (Data\pianta.json)
#   ... -SoloLuceCasa                                                      senza la luce sulla macchina (di solito c'è,
#                                                                          perché il modello non resti in controluce)
#   ... -Livello /Game/VoxShow/Modelli/Prova/L_ProvaPersonaggio            un'altra mappa: una sola foto da dove
#                                                                          si entra, dopo -Attesa secondi (di solito 4),
#                                                                          e quanto si sono aperte le bocche
#   ... -ConSuono                                                          con l'audio (di solito è spento): la bocca si muove anche in silenzio
#   ... -Gruppo -Risoluzione 1920x1080 -SenzaBuild                         sette giocatori visibili, tempi in foto.log
#   ... -Stanza                                                            la stanza di doppiaggio com'è per chi doppia
#                                                                          (compito 025, Vox.ProvaStanza foto): al
#                                                                          microfono, dall'ingresso, la porta, mentre
#                                                                          registra, con la take pronta e sul copione
#                                                                          prima e dopo il giro di pagina, con i messaggi
#                                                                          a schermo, in Saved\Foto\Stanza\
#   ... -Computer                                                          il computer della stanza (compito 026,
#                                                                          Vox.ProvaComputer foto): da lontano, il
#                                                                          cast, pronti per il via e nel doppiaggio,
#                                                                          in Saved\Foto\Computer\
#   ... -Casa -Profilo Medium -SenzaBuild                                   partita reale, 19 viste in Saved\Foto\Partita
#   ... -Verde -Profilo Epic -SenzaBuild                                    piante degli otto studi in Saved\Foto\Verde
#   ... -LuciStudio -Profilo Epic -SenzaBuild                               atmosfere e intensità in Saved\Foto\LuciStudio
#   ... -ColoreStudio -Profilo Epic -SenzaBuild                             selettore e tinte in Saved\Foto\ColoreStudio
# Prima compila e rifà modelli e mappa se serve (Tools\build.ps1). Dice in una riga com'è andata.

param([string]$Modello = '', [string]$Luogo = 'foyer', [string]$Animazione = 'Fermo', [double]$Tempo = 0.3,
    [double]$Bocca = 0, [string]$Livello = '', [double]$Attesa = 4, [string]$Risoluzione = '1600x900',
    [switch]$Gruppo, [switch]$SoloLuceCasa, [switch]$ConSuono, [switch]$Stanza, [switch]$Computer, [switch]$SenzaBuild, [switch]$Leggera,
    [ValidateSet('High','Medium','Epic')][string]$Profilo = 'High', [switch]$Software, [switch]$Casa, [switch]$LuciStudio, [switch]$ColoreStudio, [switch]$Verde)

. "$PSScriptRoot\comune.ps1"

if ($Verde -and ($LuciStudio -or $ColoreStudio)) { throw 'Per le piante usa -Verde senza prove dei comandi luce.' }
if ($LuciStudio -or $ColoreStudio -or $Verde) { $Casa = $true }
if ($Casa) {
    if ($Modello -or $Livello -or $Gruppo) { Write-Output 'foto: usare -Casa da solo o con un profilo grafico.'; exit 2 }
    if (!$PSBoundParameters.ContainsKey('Risoluzione')) { $Risoluzione = '1920x1080' }
    if (!(Test-Path -LiteralPath (Join-Path $Progetto 'Content\VoxShow\Mappa\L_Casa.umap'))) {
        Write-Output 'foto: preparare la mappa di gioco prima della prova.'
        exit 1
    }
}
if ($Gruppo) {
    if ($Livello -or ($Modello -and $Modello -ne 'SK_Persona') -or $Luogo -ne 'foyer') {
        Write-Output 'foto: -Gruppo usa SK_Persona nel foyer. Non specificare un altro modello, luogo o livello.'
        exit 2
    }
    $Modello = 'SK_Persona'
}
if (($Stanza -or $Computer) -and ($Modello -or $Livello -or $Gruppo -or $Casa -or ($Stanza -and $Computer))) {
    Write-Output 'foto: -Stanza e -Computer fanno le loro foto. Usane uno, senza modello, livello o -Gruppo.'
    exit 2
}
if (-not $Casa -and -not $Modello -and -not $Livello -and -not $Stanza -and -not $Computer) {
    Write-Output 'foto: quale modello? -Modello SM_Leggio (i nomi sono quelli degli script in Modelli\), oppure -Livello <mappa>'
    exit 2
}
Stop-VoxSeEditorAperto 'foto' 'servono la RAM e la scheda video libere'

if (-not $SenzaBuild) {
    $buildArgs = if ($Casa -or $Stanza -or $Computer) { '-SenzaMappa','-SenzaModelli' } else { @() }
    $esitoBuild = & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot 'build.ps1') @buildArgs
    $codiceBuild = $LASTEXITCODE
    if ($codiceBuild -ne 0) {
        Write-Output $esitoBuild
        Write-Output 'foto: non fatte, la build non è andata'
        exit $(if ($codiceBuild -eq 2) { 2 } else { 1 })
    }
}

$exe = Join-Path (Get-VoxEngine) 'Engine\Binaries\Win64\UnrealEditor.exe'  # con la finestra: qui si disegna
$log = Join-Path $Logs 'foto.log'
Remove-Item $log -ErrorAction SilentlyContinue
$cultura = [Globalization.CultureInfo]::InvariantCulture
$extra = ''
if ($Stanza) {
    # Da soli, ma come host della serata: il pack di prova si scrive in una cartella a parte, l'orologio della scena è
    # la scheda audio (suono acceso, a volume zero).
    $packStanza = Join-Path $Saved 'Temp\foto-stanza'
    $mappa = '/Game/VoxShow/Mappa/L_Casa'
    $comando = 'au.LinearGainScalarForFinalOutut 0, Vox.Ospita, Vox.ProvaStanza foto esci'
    $extra = " -VoxLan `"-VoxPacks=$packStanza`""
    $ConSuono = $true
} elseif ($Computer) {
    # Da soli, come host della serata, con un pack di prova in una cartella a parte (il video non serve).
    $packComputer = Join-Path $Saved 'Temp\foto-computer'
    $mappa = '/Game/VoxShow/Mappa/L_Casa'
    $comando = 'Vox.Ospita, Vox.ProvaComputer foto esci'
    $extra = " -VoxLan `"-VoxPacks=$packComputer`""
} elseif ($Casa) {
    $mappa = '/Game/VoxShow/Mappa/L_Casa'
    $comando = if ($Verde) { 't.MaxFPS 60,r.ScreenPercentage 100,Vox.FotoCasa verde esci' }
               elseif ($ColoreStudio) { 't.MaxFPS 60,r.ScreenPercentage 100,Vox.FotoCasa colore esci' }
               elseif ($LuciStudio) { 't.MaxFPS 60,r.ScreenPercentage 100,Vox.FotoCasa luci esci' }
               else { 't.MaxFPS 0,Vox.FotoCasa esci' }
} elseif ($Livello) {
    $mappa = $Livello
    $comando = "Vox.Scatto $($Attesa.ToString($cultura)) esci"
} else {
    $mappa = '/Game/VoxShow/Mappa/L_Casa'
    $comando = "Vox.Foto $Modello luogo=$Luogo animazione=$Animazione tempo=$($Tempo.ToString($cultura)) bocca=$($Bocca.ToString($cultura))$(if ($SoloLuceCasa) { ' solocasa' })$(if ($Gruppo) { ' gruppo' }) esci"
}
$lato = $Risoluzione -split 'x'
if ($lato.Count -ne 2) { Write-Output "foto: la risoluzione si scrive come 1600x900, non $Risoluzione"; exit 2 }
# -nosteam: le foto si fanno da soli; -nosound: di solito non serve sentire niente.
# Il livello di prova usa la voce originale anche senza uscita audio.
$suono = if ($ConSuono) { '' } else { ' -nosound' }
$riga = "`"$Uproject`" $mappa -game -windowed -ResX=$($lato[0]) -ResY=$($lato[1]) -nosplash -unattended -NoP4 -nosteam$suono$extra `"-abslog=$log`" `"-ExecCmds=$comando`""
if ($Casa) { $riga += ' -ForceRes -ini:Engine:[OnlineSubsystem]:bHasVoiceEnabled=false,[Voice]:bEnabled=false' }
if ($Leggera) { $riga += ' -VoxStudioLight' }
elseif ($Gruppo -or $Casa -or $Stanza -or $Computer) { $riga += " -Vox$Profilo" }
if ($Software) { $riga += ' -VoxSoftware' }
$inizio = Get-Date
$p = Start-Process -FilePath $exe -ArgumentList $riga -PassThru -WindowStyle Hidden
# Larga: la prima volta che un materiale nuovo si vede, i suoi shader si compilano (il gioco li aspetta).
$fine = (Get-Date).AddSeconds(600)
$finale = $null
while ((Get-Date) -lt $fine -and -not $p.HasExited) {
    if (Test-Path $log) {
        $finale = Select-String -Path $log -Pattern 'foto: (FATTO|FALLITO)' -Encoding UTF8 | Select-Object -First 1
        if ($finale) { break }
    }
    Start-Sleep -Milliseconds 500
}
if (-not $p.HasExited) {
    $null = $p.WaitForExit(20000)
    if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue }
}
if (-not $finale -and (Test-Path $log)) {
    $finale = Select-String -Path $log -Pattern 'foto: (FATTO|FALLITO)' -Encoding UTF8 | Select-Object -First 1
}
$secondi = [int]((Get-Date) - $inizio).TotalSeconds
if (-not $finale) {
    $motivo = if ($p.HasExited) { "il gioco si è chiuso prima della fine (codice $($p.ExitCode))" } else { 'nessuna risposta in 600 s' }
    Write-Output "foto: FERMO, $motivo (registro in $log)"
    exit 2
}
$testo = ($finale.Line -replace '^.*?foto:\s*', '').Trim()
if ($testo -like 'FATTO*') {
    if ($Stanza -or $Computer) {
        $serie = if ($Stanza) { 'Stanza' } else { 'Computer' }
        $nomi = if ($Stanza) {
            '1-al-microfono','2-dall-ingresso','3-porta','4-registra','5-take-pronta','6-copione','7-copione-dopo'
        } else {
            '1-lontano','2-cast','3-pronti','4-doppiaggio'
        }
        foreach ($nome in $nomi) {
            $scatto = Get-Item -LiteralPath (Join-Path $Saved "Foto\$serie\$nome.png") -ErrorAction SilentlyContinue
            if (!$scatto -or !$scatto.Length -or $scatto.LastWriteTime -lt $inizio) {
                Write-Output "foto: manca lo scatto aggiornato di $serie, $nome. Registro in $log"
                exit 1
            }
        }
    }
    if ($Casa) {
        if (!(Select-String -Path $log -SimpleMatch 'casa: allestimento pronto, 14 luoghi' -Quiet)) {
            Write-Output "foto: manca l'allestimento della partita in $log"
            exit 1
        }
        if ($Verde) {
            $serie = 'Verde'
            $viste = foreach ($n in 1..8) {
                foreach ($angolo in 'salotto','angolo','vetrata','banco') { '{0:D2}-{1}' -f $n,$angolo }
                if ($n -in 2,3,5,8) { '{0:D2}-rack' -f $n }
                if ($n -in 1,5) { '{0:D2}-dalla-regia' -f $n; '{0:D2}-verso-ingresso' -f $n }
            }
        } elseif ($ColoreStudio) {
            $serie = 'ColoreStudio'
            $viste = 'pannello','selettore','oceano','giada','rosa','personale','annulla','bianco','ripristino','minimo','specchio'
            $viste += 2..8 | ForEach-Object { 'sala-{0:D2}' -f $_ }
        } elseif ($LuciStudio) {
            $serie = 'LuciStudio'
            $viste = 'tramonto-50','pannello','parete','salotto','regia','lettura-10','tramonto-10',
                     'tramonto-100','lavanda-50','laguna-50','pannello-laguna','dalla-regia'
        } else {
            $serie = 'Partita'
            $viste = 'foyer','portone','corridoio_sx','corridoio_dx','ristoro','proiettore','cinema'
            $viste += 1..8 | ForEach-Object { "stanza_$_" }
            $viste += 'regia_1','regia_5','leggio_1','leggio_5'
        }
        $tempi = Select-String -Path $log -Pattern 'foto: partita ' -Encoding UTF8
        foreach ($vista in $viste) {
            $png = Get-Item -LiteralPath (Join-Path $Saved "Foto\$serie\$vista.png") -ErrorAction SilentlyContinue
            $misura = $tempi | Where-Object { $_.Line -like "*foto: partita $vista,* fps*" } | Select-Object -Last 1
            if (!$png -or $png.Length -eq 0 -or $png.LastWriteTime -lt $inizio -or !$misura) {
                Write-Output "foto: mancano lo scatto aggiornato o i tempi di $vista. Registro in $log"
                exit 1
            }
            Write-Output ($misura.Line -replace '^.*?foto:', 'foto:')
        }
    }
    if ($Gruppo) {
        $tempi = Select-String -Path $log -Pattern 'foto: gruppo di 7 corpi' -Encoding UTF8 | Select-Object -Last 1
        if (-not $tempi) { Write-Output 'foto: tempi del gruppo assenti'; exit 1 }
        Write-Output ($tempi.Line -replace '^.*?foto:', 'foto:')
    }
    Write-Output "foto: OK in $secondi s, $($testo -replace '^FATTO, ', '')"
    exit 0
}
Write-Output "foto: $testo (registro in $log)"
exit 1
