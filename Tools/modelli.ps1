# Porta i modelli di Astra da Blender a Unreal (compito 007). Per ogni script di Modelli\ (SM_*.py e SK_*.py; non
# comune.py, che non è un modello):
#   1. Blender senza finestra lancia lo script e scrive l'FBX in Saved\Modelli\fbx;
#   2. l'editor senza finestra lo importa in /Game/VoxShow/Modelli/<Area>/<Nome> (Tools\modelli.py), con i materiali
#      di /Game/VoxShow/Materiali generati da materiali.py e agganciati per nome di slot.
# Per i personaggi (SK_*) copia prima dal motore il manichino di UE5 in Content\Characters\Mannequins (non si
# versiona): l'editor ne riporta le animazioni sul personaggio e fa il livello di prova (Tools\modelli.py).
# Un modello si rifà solo se in Unreal manca o se è cambiato qualcosa da cui dipende: il suo script,
# Modelli\comune.py, Data\pianta.json, modelli.py, materiali.py, la versione di Blender o il filato del personaggio. Le impronte stanno in
# Saved\Modelli\impronte.json.
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\modelli.ps1                         quelli cambiati
#   powershell -ExecutionPolicy Bypass -File Tools\modelli.ps1 -Tutti                  tutti
#   powershell -ExecutionPolicy Bypass -File Tools\modelli.ps1 -Modello SM_Porta,SM_Telaio   solo questi, comunque
#   -SeServe: senza Blender non è un errore, lo dice e basta (lo usa Tools\build.ps1).
# Blender: la variabile BLENDER, se no quello di Steam, se no quello di blender.org.
# Dice in una riga com'è andata; i registri di ogni modello in Saved\Modelli\log, quello dell'editor in Saved\Logs.

param(
    [string[]]$Modello = @(),
    [switch]$Tutti,
    [switch]$SeServe,
    [switch]$RiusaMateriali
)

. "$PSScriptRoot\comune.ps1"

$cartella = Join-Path $Saved 'Modelli'
$fbx = Join-Path $cartella 'fbx'
$registri = Join-Path $cartella 'log'
$fileImpronte = Join-Path $cartella 'impronte.json'
New-Item -ItemType Directory -Force $fbx, $registri | Out-Null
$inizio = Get-Date

$blender = Get-VoxBlender
if (-not $blender) {
    $riga = "non trovo Blender: installalo da Steam o da blender.org, o metti il suo percorso nella variabile BLENDER"
    if ($SeServe) { Write-Output "modelli: SALTATI, $riga"; exit 0 }
    Write-Output "modelli: ERRORE, $riga"
    exit 1
}
$versione = (& $blender --version 2>$null | Select-Object -First 1)
if (-not $versione) { $versione = (Get-Item -LiteralPath $blender).LastWriteTimeUtc.ToString('o') }

# Gli script dei modelli, con l'area (la cartella: Stanze, Personaggi) e l'impronta di tutto quello da cui dipendono.
$comuni = @(
    (Join-Path $Progetto 'Modelli\comune.py'),
    (Join-Path $Progetto 'Modelli\finiture.py'),
    (Join-Path $Progetto 'Modelli\superfici.py'),
    (Join-Path $Progetto 'Modelli\Personaggi\tessuto.py'),
    (Join-Path $Progetto 'Data\pianta.json'),
    (Join-Path $PSScriptRoot 'modelli.py'),
    (Join-Path $PSScriptRoot 'materiali.py')
) | Where-Object { Test-Path $_ }
$base = ($comuni | ForEach-Object { (Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash }) -join ''
$modelli = @(Get-ChildItem (Join-Path $Progetto 'Modelli') -Recurse -File -Include 'SM_*.py', 'SK_*.py' | Sort-Object Name |
    ForEach-Object {
        $impronta = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash + $base + $versione
        if ($_.BaseName -in 'SM_Microfono','SM_Morsetto','SM_Avambraccio','SM_Bilanciere') {
            $impronta += (Get-FileHash -LiteralPath (Join-Path $Progetto 'Modelli\braccio.py') -Algorithm SHA256).Hash
        }
        if ($_.BaseName -in 'SM_Caffe','SM_Pellicola') {
            $impronta += (Get-FileHash -LiteralPath (Join-Path $_.DirectoryName 'insegna.py') -Algorithm SHA256).Hash
        }
        if ($_.BaseName -eq 'SM_Seduta') {
            $impronta += (Get-FileHash -LiteralPath (Join-Path $_.DirectoryName 'SM_Divano.py') -Algorithm SHA256).Hash
        }
        if ($_.BaseName -in 'SM_BaseLeggio','SM_SteloLeggio','SM_Leggio','SM_Fogli') {
            $impronta += (Get-FileHash -LiteralPath (Join-Path $Progetto 'Modelli\leggio.py') -Algorithm SHA256).Hash
        }
        if ($_.BaseName -eq 'SM_Pianta') {
            $impronta += (Get-FileHash -LiteralPath (Join-Path $Progetto 'Modelli\vaso.py') -Algorithm SHA256).Hash
        }
        if ($_.BaseName -eq 'SK_Persona') {
            $impronta += (Get-FileHash -LiteralPath (Join-Path $_.DirectoryName 'punti.py') -Algorithm SHA256).Hash
        }
        $sha = [Security.Cryptography.SHA256]::Create()
        $hash = -join ($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($impronta)) | ForEach-Object { $_.ToString('x2') })
        $area = $_.Directory.Name
        $nome = $_.BaseName
        # Di un personaggio servono anche le animazioni riportate dal manichino.
        $asset = @(Join-Path $Progetto "Content\VoxShow\Modelli\$area\$nome.uasset")
        if ($nome -eq 'SM_Cuffie') {
            foreach ($parte in 'M_VoxArchetto_Studio_Satinato','M_VoxArchetto_Fibra','M_VoxArchetto_Vena','MI_Metallo_Cuffie','MI_Alluminio_Cuffie','MI_Ottone_Cuffie','MI_Opale_Cuffie','MI_Suola_Cuffie','MI_Legno_Cuffie','MI_Tela_Cuffie') {
                $asset += Join-Path $Progetto "Content\VoxShow\Materiali\$parte.uasset"
            }
        }
        if ($nome -eq 'SM_Microfono') {
            $asset += Join-Path $Progetto 'Content\VoxShow\Materiali\M_VoxAntipop.uasset'
        }
        if ($nome -like 'SK_*') {
            $asset += Join-Path $Progetto "Content\VoxShow\Modelli\$area\${nome}_Skeleton.uasset"
            foreach ($clip in 'Fermo', 'Cammina', 'Corsa', 'Destra', 'Sinistra', 'Indietro', 'CorsaDestra', 'CorsaSinistra', 'CorsaIndietro', 'Salto', 'Caduta', 'Atterraggio') {
                $asset += Join-Path $Progetto "Content\VoxShow\Modelli\$area\Animazioni\$nome\${nome}_$clip.uasset"
            }
        }
        $materiali = Join-Path $Progetto 'Content\VoxShow\Materiali'
        foreach ($parte in (@('M_VoxSuperficie','M_VoxVetro','M_VoxFotogramma','T_Studio_Porto') + @(Get-VoxStudioFinishes))) {
            $asset += Join-Path $materiali "$parte.uasset"
        }
        if ($nome -eq 'SK_Persona') {
            $asset += Join-Path $Progetto 'Content\VoxShow\Modelli\Prova\L_ProvaPersonaggio.umap'
            $asset += Join-Path $Progetto 'Content\VoxShow\Modelli\Prova\S_ProvaVoce.uasset'
            foreach ($parte in 'M_VoxTessuto', 'T_03_Tinta', 'T_03_Rilievo', 'MI_Ocra_03', 'MI_Tela_03', 'MI_Avorio_03', 'MI_Risvolto_03') {
                $asset += Join-Path $materiali "$parte.uasset"
            }
        }
        [pscustomobject]@{ Nome = $nome; Area = $area; Script = $_.FullName; Impronta = $hash; Asset = $asset }
    })
if ($modelli.Count -eq 0) { Write-Output 'modelli: OK, in Modelli\ non ci sono script di modelli'; exit 0 }
$nomi = $modelli.Nome
if ($RiusaMateriali -and ($Modello.Count -eq 0 -or @($Modello | Where-Object { $_ -notlike 'SM_*' }).Count -gt 0)) {
    throw '-RiusaMateriali richiede una lista esplicita di modelli statici già provvisti di materiali comuni.'
}
$sconosciuti = @($Modello | Where-Object { $nomi -notcontains $_ })
if ($sconosciuti.Count -gt 0) { Write-Output "modelli: ERRORE, non conosco $($sconosciuti -join ', ') (ci sono: $($nomi -join ', '))"; exit 1 }

$impronte = @{}
if (Test-Path $fileImpronte) {
    try { (Get-Content $fileImpronte -Raw | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $impronte[$_.Name] = $_.Value } } catch { }
}
# Quando manca un'istanza condivisa, basta una delle mesh che la usa per rigenerarla.
$fileSlot = Join-Path $cartella 'slot.json'
$slot = @{}
if (Test-Path $fileSlot) {
    (Get-Content $fileSlot -Raw -Encoding UTF8 | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $slot[$_.Name] = $_.Value }
}
$daFare = @($modelli | Where-Object {
    if ($Modello.Count -gt 0) { return $Modello -contains $_.Nome }
    $manca = @($slot[$_.Nome] | Where-Object { $_ -and -not (Test-Path (Join-Path $Progetto "Content\VoxShow\Materiali\$_.uasset")) })
    $Tutti -or $manca.Count -gt 0 -or @($_.Asset | Where-Object { -not (Test-Path $_) }).Count -gt 0 -or $impronte[$_.Nome] -ne $_.Impronta
})
if ($daFare.Count -eq 0) { Write-Output "modelli: OK, niente da rifare ($($modelli.Count) modelli)"; exit 0 }

# L'editor importa e salva: con un altro editor aperto sullo stesso progetto si pestano i piedi.
Stop-VoxSeEditorAperto 'modelli'

# 0. Il manichino di UE5, per le animazioni dei personaggi: dal motore al progetto, solo i pezzi che servono e solo
# i file nuovi (robocopy /XO). Sta in /Game/Characters/Mannequins come nei modelli di progetto di Epic, che lo
# cercano lì.
if (@($daFare | Where-Object { $_.Nome -like 'SK_*' }).Count -gt 0) {
    $sorgente = Join-Path (Get-VoxEngine) 'Templates\TemplateResources\High\Characters\Content\Mannequins'
    $meta = Join-Path $Progetto 'Content\Characters\Mannequins'
    if (Test-Path $sorgente) {
        foreach ($parte in 'Meshes', 'Materials', 'Textures', 'Rigs', 'Anims\Unarmed') {
            $null = & robocopy (Join-Path $sorgente $parte) (Join-Path $meta $parte) /E /XO /NJH /NJS /NP /NFL /NDL
            if ($LASTEXITCODE -ge 8) { Write-Output "modelli: ERRORE, non riesco a copiare il manichino ($parte) da $sorgente"; exit 1 }
        }
    } else {
        Write-Output "modelli: attenzione, nel motore non c'è il manichino ($sorgente): i personaggi restano senza animazioni"
    }
}

# 1. Blender, quattro modelli alla volta: ognuno è un processo a sé, come vuole lo script (comune.py).
$errori = @()
$esportati = @()
$coda = [Collections.Generic.Queue[object]]::new([object[]]$daFare)
$inCorso = @()
while ($coda.Count -gt 0 -or $inCorso.Count -gt 0) {
    while ($coda.Count -gt 0 -and $inCorso.Count -lt 4) {
        $m = $coda.Dequeue()
        $file = Join-Path $fbx "$($m.Nome).fbx"
        Remove-Item -LiteralPath $file -ErrorAction SilentlyContinue
        $argomenti = "-b --factory-startup --python-exit-code 1 --python `"$($m.Script)`" -- --esporta `"$fbx`""
        # Le finiture sono comuni. Basta generarle nel primo processo della coda.
        if (-not $RiusaMateriali -and $m.Nome -eq $daFare[0].Nome) { $argomenti += ' --finiture' }
        $p = Start-Process -FilePath $blender -ArgumentList $argomenti -NoNewWindow -PassThru `
            -RedirectStandardOutput (Join-Path $registri "$($m.Nome).log") -RedirectStandardError (Join-Path $registri "$($m.Nome).err")
        $null = $p.Handle  # senza, in PowerShell 5.1 ExitCode resta vuoto
        $inCorso += [pscustomobject]@{ Modello = $m; Processo = $p; File = $file }
    }
    Start-Sleep -Milliseconds 200
    $finiti = @($inCorso | Where-Object { $_.Processo.HasExited })
    foreach ($f in $finiti) {
        $f.Processo.WaitForExit()
        if ($f.Processo.ExitCode -eq 0 -and (Test-Path -LiteralPath $f.File)) {
            $esportati += [pscustomobject]@{ nome = $f.Modello.Nome; area = $f.Modello.Area; fbx = ($f.File -replace '\\', '/') }
        } else {
            $errori += "$($f.Modello.Nome): Blender è uscito con codice $($f.Processo.ExitCode) (registro in $(Join-Path $registri "$($f.Modello.Nome).err"))"
        }
    }
    # Via solo quelli appena contati: uno che finisce adesso si conta al giro dopo, non si perde.
    $inCorso = @($inCorso | Where-Object { $finiti -notcontains $_ })
}
if ($esportati.Count + $errori.Count -ne @($daFare).Count) {
    Write-Output "modelli: ERRORE, ho perso il conto dei modelli esportati ($($esportati.Count) + $($errori.Count) su $(@($daFare).Count))"
    exit 1
}

# Se manca il primo export, le mappe rimaste da una vecchia esecuzione non sono attendibili.
if ($daFare[0].Nome -notin $esportati.nome) {
    $errori | ForEach-Object { Write-Output "modelli: ERRORE, $_" }
    Write-Output 'modelli: importazione sospesa, manca la verifica delle finiture comuni'
    exit 1
}

# 2. L'editor importa tutti gli FBX in un giro solo: aprirlo costa più di importare.
$importati = @()
if ($esportati.Count -gt 0) {
    # Durante l'esportazione da Blender l'altro turno può aver aperto Unreal.
    Stop-VoxSeEditorAperto 'modelli' 'prima di importare gli FBX'
    if (Get-Process -Name 'VoxShow*' -ErrorAction SilentlyContinue | Where-Object { $_.Path -like '*\Binaries\Win64\VoxShow*.exe' }) {
        throw 'Il gioco 3D è aperto, importazione sospesa.'
    }
    $lista = Join-Path $cartella 'lista.json'
    $esito = Join-Path $cartella 'esito.json'
    [IO.File]::WriteAllText($lista, (ConvertTo-Json @($esportati) -Depth 3), [Text.UTF8Encoding]::new($false))
    Remove-Item $esito -ErrorAction SilentlyContinue
    $log = Join-Path $Logs 'modelli.log'
    $script = (Join-Path $PSScriptRoot 'modelli.py') -replace '\\', '/'
    $opzioni = if ($RiusaMateriali) { '--riusa-materiali ' } else { '' }
    $riga = "`"$(Get-VoxEditorCmd)`" `"$Uproject`" `"-ExecutePythonScript=$script $opzioni--lista $($lista -replace '\\', '/') " +
            "--esito $($esito -replace '\\', '/') --esci`" `"-abslog=$log`" -unattended -nullrhi -nosplash -nosound -NoP4"
    $codice = Invoke-VoxComando $riga (Join-Path $Logs 'modelli-console.log')
    $risultati = if (Test-Path $esito) { @(Get-Content $esito -Raw -Encoding UTF8 | ConvertFrom-Json) } else { @() }
    foreach ($e in $esportati) {
        $r = $risultati | Where-Object { $_.nome -eq $e.nome } | Select-Object -First 1
        if ($r -and $r.ok) {
            $importati += $r
            $slot[$e.nome] = @($r.agganciati)
            $impronte[$e.nome] = ($modelli | Where-Object { $_.Nome -eq $e.nome }).Impronta
        } elseif ($r) {
            $errori += "$($e.nome): $($r.errore)"
        } else {
            $errori += "$($e.nome): l'editor non l'ha importato (codice $codice, registro in $log)"
        }
    }
    [IO.File]::WriteAllText($fileSlot, (ConvertTo-Json $slot), [Text.UTF8Encoding]::new($false))
    $ordinate = [ordered]@{}
    $impronte.Keys | Sort-Object | ForEach-Object { $ordinate[$_] = $impronte[$_] }
    [IO.File]::WriteAllText($fileImpronte, (ConvertTo-Json $ordinate), [Text.UTF8Encoding]::new($false))
}

$secondi = [int]((Get-Date) - $inizio).TotalSeconds
$personaggi = @($importati | Where-Object { $_.nome -like 'SK_*' }).Count
$conti = "$($importati.Count) rifatti ($($importati.Count - $personaggi) oggetti, $personaggi personaggi)"
if ($errori.Count -gt 0) {
    Write-Output "modelli: ERRORE, $conti, $($errori.Count) non riusciti in $secondi s: $($errori -join '; ')"
    exit 1
}
Write-Output "modelli: OK, $conti in $secondi s"
exit 0
