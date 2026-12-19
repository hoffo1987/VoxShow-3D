# Porta i modelli di Astra da Blender a Unreal (compito 007). Per ogni script di Modelli\ (SM_*.py e SK_*.py; non
# comune.py, che non è un modello):
#   1. Blender senza finestra lancia lo script e scrive l'FBX in Saved\Modelli\fbx;
#   2. l'editor senza finestra lo importa in /Game/VoxShow/Modelli/<Area>/<Nome> (Tools\modelli.py), con i materiali
#      di /Game/VoxShow/Materiali generati da materiali.py e agganciati per nome di slot.
# Per i personaggi (SK_*) copia prima dal motore il manichino di UE5 in Content\Characters\Mannequins (non si
# versiona): l'editor ne riporta le animazioni sul personaggio e fa il livello di prova (Tools\modelli.py).
# I modelli e le finiture comuni hanno impronte separate in Saved\Modelli\impronte.json.
# Il filato serve alle mappe comuni e al doppiatore, le superfici solo alle mappe.
# Uso:
#   powershell -ExecutionPolicy Bypass -File Tools\modelli.ps1                         quelli cambiati
#   powershell -ExecutionPolicy Bypass -File Tools\modelli.ps1 -Tutti                  tutti
#   powershell -ExecutionPolicy Bypass -File Tools\modelli.ps1 -Modello SM_Porta,SM_Telaio   solo questi, comunque
#   -SeServe: senza Blender non è un errore, lo dice e basta (lo usa Tools\build.ps1).
#   -SoloEsportazione: ferma la coda prima di Unreal, per aggiornare il catalogo dei pezzi del ristoro.
# -FbxIngresso: con -Modello e -RiusaMateriali usa direttamente i rientri verificati
#   di Blender MCP (083-103). I blocchi LFS dei soli asset scelti devono essere attivi.
# Blender: la variabile BLENDER, se no quello di Steam, se no quello di blender.org.
# Dice in una riga com'è andata; i registri di ogni modello in Saved\Modelli\log, quello dell'editor in Saved\Logs.

param(
    [string[]]$Modello = @(),
    [switch]$Tutti,
    [switch]$SeServe,
    [switch]$RiusaMateriali,
    [switch]$AttendiTurno,
    [switch]$SoloEsportazione,
    [switch]$FbxIngresso,
    [ValidateRange(1,4)][int]$EsportazioniParallele = 4
)

. "$PSScriptRoot\comune.ps1"

$cartella = Join-Path $Saved 'Modelli'
$fbx = Join-Path $cartella 'fbx'
$registri = Join-Path $cartella 'log'
$fileImpronte = Join-Path $cartella 'impronte.json'
New-Item -ItemType Directory -Force $fbx, $registri | Out-Null
$inizio = Get-Date

if ($FbxIngresso) {
    if (!$RiusaMateriali -or !$Modello.Count -or $Tutti -or $SeServe -or $SoloEsportazione) {
        throw 'Usa -FbxIngresso solo con -Modello e -RiusaMateriali.'
    }
    . "$PSScriptRoot\fbx_ingresso.ps1"
    $verificati = Read-VoxEntranceExports $Progetto $Modello
}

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
    (Join-Path $Progetto 'Data\pianta.json'),
    (Join-Path $PSScriptRoot 'modelli.py'),
    (Join-Path $PSScriptRoot 'materiali.py')
) | Where-Object { Test-Path $_ }
$base = ($comuni | ForEach-Object { (Get-FileHash -LiteralPath $_ -Algorithm SHA256).Hash }) -join ''
$tessuto = (Get-FileHash -LiteralPath (Join-Path $Progetto 'Modelli\Personaggi\tessuto.py') -Algorithm SHA256).Hash
$improntaFiniture = $versione + $tessuto
foreach ($parte in 'Modelli\finiture.py', 'Modelli\serigrafie_sala.py', 'Modelli\superfici.py', 'Tools\materiali.py') {
    $improntaFiniture += (Get-FileHash -LiteralPath (Join-Path $Progetto $parte) -Algorithm SHA256).Hash
}
$materiali = Join-Path $Progetto 'Content\VoxShow\Materiali'
$registro = Join-Path $Progetto 'Source\VoxShow\Private\Character\VoxLoungeItems.inl'
$catalogo = @{}
if (Test-Path -LiteralPath $registro) {
    foreach ($riga in Get-Content -LiteralPath $registro -Encoding UTF8) {
        if ($riga -match '^VOX_ITEM\("(SM_\w+)", "(SM_\w+_P[0-9]+)",') {
            $catalogo[$Matches[1]] = @($catalogo[$Matches[1]]) + $Matches[2] | Where-Object { $_ }
        }
    }
}
# Dipendenze e serie di mappe per gli arredi rigenerabili singolarmente.
$ceramica = @{ Parti = 'ceramica'; Slot = 'SmaltoPanna','SmaltoMare','SmaltoAmbra' }
$supportoLeggio = @{
    Parti = 'leggio','banco_ottico','superfici'
    Serie = 'Officina','NoceLeggio'
    Slot = 'Ghisa','Cromo','Tornito','Gomma','SmaltoPetrolio','LaccaRame','Tampografia','NoceLeggio'
}
$pianoLeggio = @{
    Parti = $supportoLeggio.Parti + @('fascicolo','stampa_copione')
    Serie = $supportoLeggio.Serie + @('PelleLeggio','Copione')
    Slot = $supportoLeggio.Slot + @('PelleLeggio','CopioneSx','CopioneDx','CartaLeggio','Grafite','GommaRosa','Cedro')
}
$partiAsta = $supportoLeggio.Parti + 'microfonia'
$braccio = @{
    Parti = $partiAsta + 'braccio'
    Serie = $supportoLeggio.Serie
    Slot = $supportoLeggio.Slot
}
$nicchia = @{
    Parti = $supportoLeggio.Parti + @('regia','lettere_spia','cifre_nicchia','nicchia','finiture_nicchia')
    Serie = @('Officina')
    Slot = 'Ghisa','Cromo','Tornito','LuceNicchia','AvorioNicchia'
}
$arredi = @{
    SM_Ficus = @{
        Parti = 'chiome','ficus','ficus_foyer_blender','superfici'
        Serie = @('FicusIngresso')
        Slot = @('FicusIngresso')
    }
    SM_LastraRegia = @{
        Parti = $supportoLeggio.Parti + @('regia','cassa_rack','divisorio','Stanze\SM_Vetrata')
        Serie = @()
        Slot = @('VetroRegia')
    }
    SM_Vetrata = @{
        Parti = $supportoLeggio.Parti + @('regia','cassa_rack','divisorio','impiallacciatura')
        Serie = 'Officina','PiumaNoce'
        Slot = 'Ghisa','Cromo','Gomma','SmaltoPetrolio','PiumaNoce','Legno','Noce','Ottone','Opale','Tela'
    }
    SM_Porta = @{
        Parti = $supportoLeggio.Parti + @('regia','cerniera_porta','maniglia_porta','finiture_porta')
        Serie = $supportoLeggio.Serie + @('OttonePorta','RoverePorta')
        Slot = $supportoLeggio.Slot + @('OttonePorta','RoverePorta')
    }
    SM_Telaio = @{
        Parti = $supportoLeggio.Parti + @('regia','cerniera_porta','finiture_porta')
        Serie = 'Officina','OttonePorta'
        Slot = 'Ghisa','Cromo','Gomma','OttonePorta'
    }
    SM_ParquetStudio = @{
        Parti = $supportoLeggio.Parti + @('regia','rovere_studio')
        Serie = 'Officina','RovereStudio'
        Slot = 'RovereStudio','Tornito','Gomma'
    }
    SM_ParetiStudio = @{
        Parti = $supportoLeggio.Parti + @('regia','tappezzeria_studio','zoccolatura_studio','finiture_pareti_studio')
        Serie = 'Officina','TramaPareti','NocePareti'
        Slot = 'Ghisa','Cromo','Tornito','Gomma','TramaPareti','NocePareti','CostaPareti'
    }
    SM_SoffittoStudio = @{
        Parti = $supportoLeggio.Parti + @('regia','finiture_soffitto')
        Serie = 'Officina','NoceLeggio','ForiStudio'
        Slot = 'Ghisa','Cromo','Tornito','Gomma','SmaltoPetrolio','Tampografia','NoceLeggio','ForiStudio','GessoStudio','LED','GolaStudio'
    }
    SM_PannelloLuce = @{
        Parti = $nicchia.Parti + 'pannello_luce'
        Serie = $supportoLeggio.Serie
        Slot = 'Ghisa','Cromo','Tornito','LuceNicchia','Gomma','NoceLeggio','SmaltoPetrolio','Tampografia'
    }
    SM_ManopolaLuce = @{
        Parti = $nicchia.Parti + 'pannello_luce'
        Serie = @('Officina')
        Slot = 'Ghisa','Tornito','SmaltoPetrolio','LuceNicchia'
    }
    SM_NicchiaStudio = @{
        Parti = $nicchia.Parti
        Serie = $supportoLeggio.Serie + 'FeltroNicchia'
        Slot = $nicchia.Slot + @('Gomma','NoceLeggio','FeltroNicchia')
    }
    SM_OnAir = @{
        Parti = $supportoLeggio.Parti + @('regia','serigrafia','lettere_spia','cassa_spia','piastra_insegna','finiture_spia')
        Serie = 'Officina','OpalinaSpia','TargaSpia'
        Slot = 'Ghisa','Cromo','Tornito','Gomma','SmaltoPetrolio','LaccaRame','Tampografia','OpalinaSpia','InOnda','TargaSpia'
    }
    SM_Diffrazione = @{
        Parti = $supportoLeggio.Parti + @('regia','serigrafia','finiture_diffrazione')
        Serie = $supportoLeggio.Serie + @('TestaTasselli','VenaTasselli','TargaDiffusore')
        Slot = 'Ghisa','Cromo','Tornito','Gomma','SmaltoPetrolio','NoceLeggio','TestaTasselli','VenaTasselli','TargaDiffusore'
    }
    SM_Listelli = @{
        Parti = $supportoLeggio.Parti + @('regia','serramenti')
        Serie = 'Officina','TestaDoghe','FeltroCosta'
        Slot = 'Ghisa','Cromo','Gomma','TestaDoghe','FeltroCosta','Ottone','Legno','Noce','Tela'
    }
    SM_Finestra = @{
        Parti = $supportoLeggio.Parti + @('regia','serramenti')
        Serie = 'Officina','CimosaSala'
        Slot = 'Ghisa','Cromo','Gomma','SmaltoPetrolio','FuneSala','Ottone','Noce'
    }
    SM_Piega = @{
        Parti = $supportoLeggio.Parti + @('regia','serramenti')
        Serie = 'CimosaSala'
        Slot = 'CimosaSala','FuneSala','PuntoSala','Ottone','Petrolio','Parete','Ocra'
    }
    SM_Schermo = @{
        Parti = $supportoLeggio.Parti + @('regia','indici_telo','proiezione','telo','stampa_schermo','serigrafia')
        Serie = 'Officina','TramaTelo','TargaTelo'
        Slot = 'Ghisa','Cromo','Tornito','Gomma','SmaltoPetrolio','FondoTelo','BordoTelo','FuneTelo','TargaTelo','Schermo'
    }
    SM_Stampe = @{
        Parti = $supportoLeggio.Parti + @('regia','serigrafie_sala')
        Serie = 'Officina','Cartone','NoceCornice','Edizione'
        Slot = 'Ghisa','Tornito','Gomma','SmaltoPetrolio','Schermo','Cotone','Anima','Kraft','NastroCarta','NoceCornice','Edizione'
    }
    SM_Archivio = @{
        Parti = $supportoLeggio.Parti + @('regia','archivio','volumi_archivio','catalogo_archivio',
                                         'serigrafia','finiture_scrivania','stampa_archivio')
        Serie = 'Officina','Canaletto','Catalogo','TelaArchivio','Sughero'
        Slot = 'Ghisa','Cromo','Tornito','Gomma','SmaltoPetrolio','Tampografia','Opale','Canaletto',
               'Catalogo','TelaLaguna','TelaMattone','TelaMiele','TelaBlu','TelaLino','TelaPino','Sughero'
    }
    SM_Scrivania = @{
        Parti = $supportoLeggio.Parti + @('regia','terminale','telaio_pc','prese_pc','Stanze\SM_Computer',
                                         'serigrafia','finiture_pc','banco_regia','accessori_scrivania','finiture_scrivania')
        Serie = $supportoLeggio.Serie + @('Canaletto','CuoioOttanio','Ascolto','Quadrante','CalzaRack')
        Slot = $supportoLeggio.Slot + @('Canaletto','CuoioOttanio','Ascolto','Quadrante','CavoGrafite','CavoVerde',
                                         'LED','Opale','Cedro','Grafite')
    }
    SM_Occhiali = @{
        Parti = $supportoLeggio.Parti + @('regia','terminale','banco_regia','finiture_scrivania')
        Serie = 'Officina','Acetato'
        Slot = 'Ghisa','Cromo','Tornito','Acetato'
    }
    SM_Computer = @{
        Parti = $supportoLeggio.Parti + @('regia','terminale','telaio_pc','prese_pc','serigrafia','finiture_pc')
        Serie = $supportoLeggio.Serie + @('CuoioOttanio','Terminale','CalzaRack')
        Slot = $supportoLeggio.Slot + @('CuoioOttanio','Terminale','CavoGrafite','CavoVerde','LED','Opale','Schermo')
    }
    SM_Tastiera = @{
        Parti = $supportoLeggio.Parti + @('regia','terminale','tasti','serigrafia','finiture_pc')
        Serie = $supportoLeggio.Serie + 'Tasti'
        Slot = $supportoLeggio.Slot + @('Tasti','Opale')
    }
    SM_Mouse = @{
        Parti = $supportoLeggio.Parti + @('regia','terminale','puntatore')
        Serie = $supportoLeggio.Serie
        Slot = $supportoLeggio.Slot + @('LED','Opale','InOnda')
    }
    SM_BaseLeggio = $supportoLeggio
    SM_SteloLeggio = $supportoLeggio
    SM_Leggio = $pianoLeggio
    SM_Fogli = $pianoLeggio
    SM_Faro = @{
        Parti = $supportoLeggio.Parti + @('regia','serigrafia','binario_faro','testa_faro','finiture_faro')
        Serie = 'Officina','TargaFaro','GuscioFaro','TrecciaFaro'
        Slot = 'Metallo','Ottone','Alluminio','Tela','Opale','Ghisa','Cromo','Gomma','Tornito','LaccaRame',
               'GuscioFaro','SpecchioFaro','FaseFaro','TargaFaro','TrecciaFaro'
    }
    SM_Pannello = @{
        Parti = $supportoLeggio.Parti + @('regia','serigrafia','cassetta_acustica','profilo_acustico',
                                         'trapuntatura','finiture_pannello')
        Serie = 'Officina','BordoPannello','FibraPannello','TarghettaPannello'
        Slot = 'Metallo','Ottone','Legno','Tela','Parete','LED','Ghisa','Cromo','Gomma','Tornito','LaccaRame',
               'FibraPannello','BordoPannello','FiloPannello','TarghettaPannello'
    }
    SM_Bobina = @{
        Parti = $supportoLeggio.Parti + @('regia','flange','avvolgimento','serigrafia','finiture_bobina')
        Serie = 'Officina','Cartellino','Flangia','Nastro'
        Slot = 'Ghisa','Cromo','Gomma','Tornito','SmaltoPetrolio','LaccaRame','Flangia','Nastro','Guida','Cartellino'
    }
    SM_Nuvola = @{
        Parti = $supportoLeggio.Parti + @('regia','serigrafia','sospensione_nuvola','onda_acustica',
                                         'finiture_nuvola')
        Serie = 'Officina','FaldaNuvola','TrecciaNuvola','MarcaNuvola'
        Slot = 'Metallo','Ottone','Legno','Noce','Tela','Petrolio','LED','Ghisa','Cromo','Gomma','Tornito',
               'LaccaRame','FaldaNuvola','OrloNuvola','TrecciaNuvola','MarcaNuvola'
    }
    SM_Sedia = @{
        Parti = $supportoLeggio.Parti + @('regia','selleria','schienale','basamento_sedia','braccioli_sedia','pelle_sedia')
        Serie = $supportoLeggio.Serie + @('PelleSedia')
        Slot = $supportoLeggio.Slot + @('PelleSedia','BordoSedia','FiloSedia')
    }
    SM_Diffusore = @{
        Parti = $supportoLeggio.Parti + @('regia','trasduttori','amplificatore','prese_banco','retro_rack','serigrafia','finiture_diffusore')
        Serie = $supportoLeggio.Serie + @('LinoDiffusore','PiastraDiffusore','CalzaRack')
        Slot = $supportoLeggio.Slot + @('LinoDiffusore','PiastraDiffusore','CavoGrafite','CavoVerde','LED','InOnda')
    }
    SM_Banco = @{
        Parti = $supportoLeggio.Parti + @('regia','canali','mobile_banco','prese_banco','retro_rack','serigrafia','finiture_banco')
        Serie = $supportoLeggio.Serie + @('Canali','Ingressi','Quadrante','CalzaRack','PelleLeggio')
        Slot = $supportoLeggio.Slot + @('Canali','Ingressi','Quadrante','PelleBanco','CavoGrafite','CavoVerde','CavoOcra','LED','Opale','InOnda')
    }
    SM_Cursore = @{
        Parti = $supportoLeggio.Parti + @('regia','canali')
        Serie = @('Officina')
        Slot = 'Cromo','Tornito','Gomma'
    }
    SM_Rack = @{
        Parti = $supportoLeggio.Parti + @('regia','pannelli_rack','cassa_rack','patchbay','retro_rack','serigrafia')
        Serie = $supportoLeggio.Serie + @('Serigrafia','Quadrante','CalzaRack')
        Slot = $supportoLeggio.Slot + @('Serigrafia','Quadrante','CavoGrafite','CavoVerde','CavoOcra','LED','Opale','InOnda')
    }
    SM_Cuffie = @{
        Parti = 'ascolto','archetto','cuscinetti','finiture_cuffie','superfici'
        Serie = 'Studio_Satinato','Calotta','Nappa','ReteCuffie'
        Slot = 'Metallo_Cuffie','Alluminio_Cuffie','Ottone_Cuffie','Opale_Cuffie','Suola_Cuffie','Legno_Cuffie','Tela_Cuffie'
    }
    SM_SupportoCuffie = @{
        Parti = $partiAsta
        Serie = $supportoLeggio.Serie
        Slot = $supportoLeggio.Slot
    }
    SM_Asta = @{
        Parti = $partiAsta
        Serie = $supportoLeggio.Serie
        Slot = $supportoLeggio.Slot + @('InOnda','Schermo')
    }
    SM_Morsetto = $braccio
    SM_Bilanciere = $braccio
    SM_Avambraccio = $braccio
    SM_Microfono = @{
        Parti = $braccio.Parti + 'antipop'
        Serie = $braccio.Serie
        Slot = $braccio.Slot + @('Ottone','Alluminio','Tela')
    }
    SM_Tappeto = @{
        Parti = 'telaio','frange','annodatura','superfici'
        Serie = 'Tappeto','Lana'
        Slot = 'Tappeto','Ordito','OrditoScuro','OrditoMiele','OrditoMare','OrditoRame','Rovescio'
    }
    SM_Tavolino = @{ Parti = 'ebanisteria','superfici'; Serie = 'Radica'; Slot = 'Radica','Ebano','Acero' }
    SM_Frollino = @{ Parti = 'frolla','superfici'; Serie = 'Frolla'; Slot = 'Frolla','Cacao' }
    SM_Rivista = @{ Parti = 'edizioni','legatoria'; Serie = 'Rivista'; Slot = 'Rivista','Carta' }
    SM_Libro = @{ Parti = 'edizioni','legatoria'; Serie = 'Libro'; Slot = 'Libro','Carta' }
    SM_Tazza = $ceramica
    SM_Piattino = $ceramica
}
foreach ($numero in 1..8) {
    $nomeCifra = 'SM_NumeroStudio{0:D2}' -f $numero
    $arredi[$nomeCifra] = @{
        Parti = $nicchia.Parti + 'Stanze\SM_NicchiaStudio'
        Serie = $nicchia.Serie
        Slot = $nicchia.Slot
    }
}
foreach ($specie in 'Ficus','Monstera','Palma','Sansevieria') {
    $arredi["SM_Pianta$specie"] = @{
        Parti = 'chiome',$specie.ToLowerInvariant(),'Stanze/SM_Pianta','regina','vaso','superfici',('vaso_' + $specie.ToLowerInvariant())
        Serie = $specie,"Gres$specie"
        Slot = $specie,"Gres$specie"
    }
}
$modelli = @(Get-ChildItem (Join-Path $Progetto 'Modelli') -Recurse -File -Include 'SM_*.py', 'SK_*.py' | Sort-Object Name |
    ForEach-Object {
        $impronta = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash + $base + $versione
        $separa = $_.Directory.Name -eq 'Ristoro' -and (Select-String -LiteralPath $_.FullName -Quiet -SimpleMatch 'from loose import mark')
        $pezzo = $arredi[$_.BaseName]
        if ($pezzo) {
            foreach ($parte in $pezzo.Parti) {
                $impronta += (Get-FileHash -LiteralPath (Join-Path $Progetto "Modelli\$parte.py") -Algorithm SHA256).Hash
            }
            if ('superfici' -in $pezzo.Parti) { $impronta += $tessuto }
        }
        if ($_.Directory.Name -eq 'Ristoro') {
            foreach ($helper in 'banco_ala','parquet_ali','galleria') {
                $impronta += (Get-FileHash -LiteralPath (Join-Path $Progetto "Modelli\Ali\$helper.py") -Algorithm SHA256).Hash
            }
        }
        if ($_.Directory.Name -in 'Ali','Ristoro') {
            $helpers = Get-ChildItem -LiteralPath $_.DirectoryName -File -Filter '*.py' | Where-Object BaseName -NotLike 'SM_*' | Sort-Object Name
            foreach ($helper in $helpers) {
                if ($helper.Name -eq 'loose.py' -and !$separa) { continue }
                $impronta += (Get-FileHash -LiteralPath $helper.FullName -Algorithm SHA256).Hash
            }
        }
        if ($_.BaseName -eq 'SM_AppliqueSala') {
            $impronta += (Get-FileHash -LiteralPath (Join-Path $_.DirectoryName 'SM_PannelloSala.py') -Algorithm SHA256).Hash
        }
        if ($_.Directory.Name -eq 'Ingresso') {
            # Include anche le importazioni indirette della geometria comune.
            $rilievi = 'SM_Accordo','rilievi_setto','insegna'
            $telaio = $rilievi + 'SM_VoxShow'
            $pezzi = switch ($_.BaseName) {
                'SM_Partitura'      { 'SM_Accordo' }
                'SM_Solchi'         { 'SM_Accordo','SM_Partitura' }
                'SM_VoxShow'        { 'insegna' }
                'SM_Caffe'          { $rilievi + 'SM_Partitura' }
                'SM_Pellicola'      { $rilievi + @('SM_Partitura','SM_Caffe') }
                'SM_Portone'        { $telaio }
                'SM_AntaIngresso'   { $telaio + 'SM_Portone' }
                'SM_Bussola'        { 'SM_Accordo' }
                'SM_Imbotte'        { $telaio + 'SM_Portone' }
                'SM_Quinte'         { 'SM_Accordo' }
                'SM_NuvolaIngresso' { $telaio + 'SM_Portone' }
                'SM_Plafone'        { 'SM_Accordo' }
            }
            foreach ($parte in $pezzi) {
                $impronta += (Get-FileHash -LiteralPath (Join-Path $_.DirectoryName "$parte.py") -Algorithm SHA256).Hash
            }
        }
        if ($_.BaseName -eq 'SM_Seduta') {
            $impronta += (Get-FileHash -LiteralPath (Join-Path $_.DirectoryName 'SM_Divano.py') -Algorithm SHA256).Hash
        }
        if ($_.BaseName -in 'SM_Divano','SM_Seduta') {
            foreach ($parte in 'tappezzeria','superfici','coperta') {
                $impronta += (Get-FileHash -LiteralPath (Join-Path $Progetto "Modelli\$parte.py") -Algorithm SHA256).Hash
            }
            $impronta += $tessuto
        }
        if ($_.BaseName -eq 'SM_Pianta') {
            foreach ($parte in 'vaso','regina','superfici') {
                $impronta += (Get-FileHash -LiteralPath (Join-Path $Progetto "Modelli\$parte.py") -Algorithm SHA256).Hash
            }
            $impronta += $tessuto
        }
        if ($_.BaseName -eq 'SM_Lettura') {
            foreach ($parte in 'paralume','cordone','superfici') {
                $impronta += (Get-FileHash -LiteralPath (Join-Path $Progetto "Modelli\$parte.py") -Algorithm SHA256).Hash
            }
            $impronta += $tessuto
        }
        if ($_.BaseName -eq 'SK_Persona') {
            $impronta += $tessuto
            $impronta += (Get-FileHash -LiteralPath (Join-Path $_.DirectoryName 'punti.py') -Algorithm SHA256).Hash
        }
        $sha = [Security.Cryptography.SHA256]::Create()
        $hash = -join ($sha.ComputeHash([Text.Encoding]::UTF8.GetBytes($impronta)) | ForEach-Object { $_.ToString('x2') })
        $area = $_.Directory.Name
        $nome = $_.BaseName
        # Di un personaggio servono anche le animazioni riportate dal manichino.
        $asset = @(Join-Path $Progetto "Content\VoxShow\Modelli\$area\$nome.uasset")
        if ($separa) {
            foreach ($figlio in $catalogo[$nome]) {
                $asset += Join-Path $Progetto "Content\VoxShow\Modelli\$area\$figlio.uasset"
            }
        }
        if ($pezzo) {
            foreach ($finitura in $pezzo.Slot) {
                $asset += Join-Path $materiali "MI_$finitura.uasset"
            }
            if ('LuceNicchia' -in $pezzo.Slot) {
                # La scritta usa le tre mappe Officina e un materiale con emissione.
                $asset += Join-Path $materiali 'M_VoxScrittaNicchia.uasset'
            }
            $prefisso = if ($nome -eq 'SM_Cuffie') { 'M_VoxArchetto_' } else { 'M_Vox' }
            foreach ($serie in $pezzo.Serie) {
                $asset += Join-Path $materiali "$prefisso$serie.uasset"
                foreach ($mappa in 'Tinta','Rilievo','Ruvido') {
                    $asset += Join-Path $materiali "T_${serie}_$mappa.uasset"
                }
            }
        }
        if ($nome -eq 'SM_Pianta') {
            foreach ($serie in 'Strelitzia','Gres') {
                foreach ($parte in "M_Vox$serie","MI_$serie","T_${serie}_Tinta","T_${serie}_Rilievo","T_${serie}_Ruvido") {
                    $asset += Join-Path $materiali "$parte.uasset"
                }
            }
        }
        if ($nome -eq 'SM_Lettura') {
            foreach ($parte in 'M_VoxPiantana','M_VoxParalume','MI_Piantana','MI_Paralume','MI_OttoneLettura',
                               'T_Piantana_Tinta','T_Piantana_Rilievo','T_Piantana_Ruvido') {
                $asset += Join-Path $materiali "$parte.uasset"
            }
        }
        if ($nome -in 'SM_Divano','SM_Seduta') {
            foreach ($parte in 'M_VoxCiniglia','MI_Ciniglia','MI_Bordino',
                               'T_Ciniglia_Tinta','T_Ciniglia_Rilievo','T_Ciniglia_Ruvido') {
                $asset += Join-Path $materiali "$parte.uasset"
            }
        }
        if ($nome -eq 'SM_Divano') {
            foreach ($parte in 'M_VoxPlaid','MI_Plaid','T_Plaid_Tinta','T_Plaid_Rilievo','T_Plaid_Ruvido') {
                $asset += Join-Path $materiali "$parte.uasset"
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
        if ($nome -eq 'SK_Persona') {
            $asset += Join-Path $Progetto 'Content\VoxShow\Modelli\Prova\L_ProvaPersonaggio.umap'
            $asset += Join-Path $Progetto 'Content\VoxShow\Modelli\Prova\S_ProvaVoce.uasset'
            foreach ($parte in 'M_VoxTessuto', 'T_03_Tinta', 'T_03_Rilievo', 'MI_Ocra_03', 'MI_Tela_03', 'MI_Avorio_03', 'MI_Risvolto_03') {
                $asset += Join-Path $materiali "$parte.uasset"
            }
        }
        [pscustomobject]@{ Nome = $nome; Area = $area; Script = $_.FullName; Impronta = $hash; Asset = $asset; Separa = $separa }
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
# Le istanze condivise si rigenerano senza riesportare le mesh che le usano.
$fileSlot = Join-Path $cartella 'slot.json'
$slot = @{}
if (Test-Path $fileSlot) {
    (Get-Content $fileSlot -Raw -Encoding UTF8 | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $slot[$_.Name] = $_.Value }
}
$daFare = @($modelli | Where-Object {
    if ($Modello.Count -gt 0) { return $Modello -contains $_.Nome }
    $Tutti -or @($_.Asset | Where-Object { -not (Test-Path $_) }).Count -gt 0 -or $impronte[$_.Nome] -ne $_.Impronta
})
$condivisi = @('M_VoxSuperficie','M_VoxVetro','M_VoxFotogramma','T_Studio_Porto') + @(Get-VoxStudioFinishes)
foreach ($nome in $nomi) { $condivisi += @($slot[$nome]) }
$mancanti = @($condivisi | Sort-Object -Unique | Where-Object { $_ -and -not (Test-Path -LiteralPath (Join-Path $materiali "$_.uasset")) })
$finiture = -not $RiusaMateriali -and ($Tutti -or $Modello.Count -gt 0 -or $mancanti.Count -gt 0 -or
    $impronte['Finiture'] -ne $improntaFiniture -or @($daFare | Where-Object { $_.Nome -like 'SK_*' }).Count -gt 0)
if ($daFare.Count -eq 0 -and -not $finiture) { Write-Output "modelli: OK, niente da rifare ($($modelli.Count) modelli)"; exit 0 }

# L'editor importa e salva: con un altro editor aperto sullo stesso progetto si pestano i piedi.
function Wait-VoxModelSlot {
    # Il calcolo delle impronte può durare più dell'intervallo fra due prove
    # automatiche di un altro ramo. Lascia terminare la prova senza interferire.
    $limite = (Get-Date).AddMinutes(3)
    while ((Get-Date) -lt $limite) {
        $aperti = @(Get-VoxEditorAperti)
        if ($aperti.Count -eq 0) { break }
        $interattivi = @($aperti | Where-Object {
            $processo = Get-CimInstance Win32_Process -Filter "ProcessId = $($_.Id)" -ErrorAction SilentlyContinue
            $processo.CommandLine -notmatch '(?:^|\s)-unattended\b'
        })
        if ($interattivi.Count -gt 0) { break }
        Start-Sleep -Seconds 2
    }
}
if ($AttendiTurno) { Wait-VoxModelSlot }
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

# Le mappe sono comuni. Si verificano prima della coda, anche se il primo FBX fallirà.
$script = (Join-Path $PSScriptRoot 'modelli.py') -replace '\\', '/'
if ($finiture) {
    $argomenti = "-b --factory-startup --python-exit-code 1 --python `"$script`" -- --finiture `"$fbx`""
    $p = Start-Process -FilePath $blender -ArgumentList $argomenti -WindowStyle Hidden -PassThru `
        -RedirectStandardOutput (Join-Path $registri 'finiture.log') -RedirectStandardError (Join-Path $registri 'finiture.err')
    $null = $p.Handle
    $p.WaitForExit()
    if ($p.ExitCode -ne 0) {
        Write-Output "modelli: ERRORE, generazione delle finiture comuni (registro in $registri\finiture.err)"
        exit 1
    }
}

# 1. Blender, quattro modelli alla volta: ognuno è un processo a sé, come vuole lo script (comune.py).
$errori = @()
$esportati = @()
$coda = [Collections.Generic.Queue[object]]::new([object[]]$daFare)
if ($FbxIngresso) {
    foreach ($m in $daFare) {
        if ($m.Area -ne 'Ingresso' -or !$verificati[$m.Nome]) { throw "FBX non previsto per $($m.Nome)" }
        $esportati += $verificati[$m.Nome]
    }
    $coda.Clear()
}
$inCorso = @()
while ($coda.Count -gt 0 -or $inCorso.Count -gt 0) {
    while ($coda.Count -gt 0 -and $inCorso.Count -lt $EsportazioniParallele) {
        $m = $coda.Dequeue()
        $file = Join-Path $fbx "$($m.Nome).fbx"
        Remove-Item -LiteralPath $file -ErrorAction SilentlyContinue
        $argomenti = "-b --factory-startup --python-exit-code 1 --python `"$($m.Script)`" --python `"$script`" -- --esporta `"$fbx`""
        if ($m.Separa) {
            $separatore = Join-Path $Progetto 'Modelli\Ristoro\loose.py'
            $argomenti = "-b --factory-startup --python-exit-code 1 --python `"$separatore`" --python `"$script`" -- --esporta `"$fbx`" --source `"$($m.Script)`""
        }
        $p = Start-Process -FilePath $blender -ArgumentList $argomenti -WindowStyle Hidden -PassThru `
            -RedirectStandardOutput (Join-Path $registri "$($m.Nome).log") -RedirectStandardError (Join-Path $registri "$($m.Nome).err")
        $null = $p.Handle  # senza, in PowerShell 5.1 ExitCode resta vuoto
        $inCorso += [pscustomobject]@{ Modello = $m; Processo = $p; File = $file }
    }
    Start-Sleep -Milliseconds 200
    $finiti = @($inCorso | Where-Object { $_.Processo.HasExited })
    foreach ($f in $finiti) {
        $f.Processo.WaitForExit()
        if ($f.Processo.ExitCode -eq 0 -and (Test-Path -LiteralPath $f.File)) {
            $conteggio = Select-String -LiteralPath (Join-Path $registri "$($f.Modello.Nome).log") -Pattern 'VOX_TRIANGOLI=(\d+)' |
                Select-Object -Last 1
            if (-not $conteggio) {
                $errori += "$($f.Modello.Nome): manca il conteggio dei triangoli esportati"
                continue
            }
            $esportati += [pscustomobject]@{
                nome = $f.Modello.Nome; area = $f.Modello.Area; fbx = ($f.File -replace '\\', '/')
                triangoli_fonte = [int]$conteggio.Matches[0].Groups[1].Value
            }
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

# 2. L'editor importa tutti gli FBX in un giro solo: aprirlo costa più di importare.
if ($SoloEsportazione) {
    if ($errori.Count) { throw ($errori -join ', ') }
    Write-Output "modelli: esportati $($esportati.Count) gruppi in $fbx"
    exit 0
}
. "$PSScriptRoot\pezzi_ristoro.ps1"
$figli = @{}
foreach ($padre in @($esportati)) {
    $nome = $padre.nome
    if (!($daFare | Where-Object { $_.Nome -eq $nome -and $_.Separa })) { continue }
    $listaPezzi = Join-Path $fbx "$nome.pieces.json"
    $pezzi = @(Read-VoxLoungeItems $listaPezzi $nome $catalogo[$nome])
    foreach ($p in $pezzi) {
        $figli[$p.nome] = $p
        $esportati += [pscustomobject]@{ nome = $p.nome; area = 'Ristoro'; fbx = (($fbx -replace '\\','/') + '/' + $p.nome + '.fbx'); triangoli_fonte = $p.triangoli_fonte }
    }
}
$importati = @()
if ($esportati.Count -gt 0 -or $finiture) {
    # Durante l'esportazione da Blender l'altro turno può aver aperto Unreal.
    # Lascia finire una prova automatica breve per non ricostruire tutta la coda.
    # Con un editor interattivo resta lo stop immediato.
    Wait-VoxModelSlot
    Stop-VoxSeEditorAperto 'modelli' 'prima di importare gli FBX'
    if (Get-Process -Name 'VoxShow*' -ErrorAction SilentlyContinue | Where-Object { $_.Path -like '*\Binaries\Win64\VoxShow*.exe' }) {
        throw 'Il gioco 3D è aperto, importazione sospesa.'
    }
    $lista = Join-Path $cartella 'lista.json'
    $esito = Join-Path $cartella 'esito.json'
    [IO.File]::WriteAllText($lista, (ConvertTo-Json @($esportati) -Depth 3), [Text.UTF8Encoding]::new($false))
    Remove-Item $esito -ErrorAction SilentlyContinue
    $log = Join-Path $Logs 'modelli.log'
    $opzioni = if ($finiture) { '' } else { '--riusa-materiali ' }
    $riga = "`"$(Get-VoxEditorCmd)`" `"$Uproject`" `"-ExecutePythonScript=$script $opzioni--lista $($lista -replace '\\', '/') " +
            "--esito $($esito -replace '\\', '/') --esci`" `"-abslog=$log`" -unattended -nullrhi -nosplash -nosound -NoP4"
    if ($FbxIngresso) { $riga += ' -NoSteam -NoLiveCoding -corelimit=6' }
    $codice = Invoke-VoxComando $riga (Join-Path $Logs 'modelli-console.log')
    $risultati = if (Test-Path $esito) { Get-Content $esito -Raw -Encoding UTF8 | ConvertFrom-Json } else { @() }
    if ($finiture) {
        if ($codice -eq 0 -and @($risultati | Where-Object { $_.ok }).Count -gt 0) {
            $impronte['Finiture'] = $improntaFiniture
        } else {
            $errori += "finiture comuni non confermate (codice $codice, registro in $log)"
        }
    }
    foreach ($e in $esportati) {
        $r = $risultati | Where-Object { $_.nome -eq $e.nome } | Select-Object -First 1
        if ($r -and $r.ok) {
            if ($FbxIngresso -and ($codice -ne 0 -or $r.asset -cne "/Game/VoxShow/Modelli/Ingresso/$($e.nome)" -or
                !$r.nanite -or $r.triangoli_fonte -ne $e.triangoli_fonte -or
                (Compare-Object @($e.materiali) @($r.agganciati) -CaseSensitive))) {
                $errori += "$($e.nome): importazione o materiali non confermati"
                continue
            }
            $importati += $r
            $slot[$e.nome] = @($r.agganciati)
            if ($figli.ContainsKey($e.nome)) {
                if ($r.collisioni -ne $figli[$e.nome].collisioni) { $errori += "$($e.nome): controllare i volumi UCX" }
            } else {
                $impronte[$e.nome] = ($modelli | Where-Object { $_.Nome -eq $e.nome }).Impronta
            }
        } elseif ($r) {
            $errori += "$($e.nome): $($r.errore)"
        } else {
            $errori += "$($e.nome): l'editor non l'ha importato (codice $codice, registro in $log)"
        }
    }
    if ($errori.Count) {
        foreach ($m in $daFare) { if ($m.Separa) { $impronte.Remove($m.Nome) } }
    }
    [IO.File]::WriteAllText($fileSlot, (ConvertTo-Json $slot), [Text.UTF8Encoding]::new($false))
    $ordinate = [ordered]@{}
    $impronte.Keys | Sort-Object | ForEach-Object { $ordinate[$_] = $impronte[$_] }
    [IO.File]::WriteAllText($fileImpronte, (ConvertTo-Json $ordinate), [Text.UTF8Encoding]::new($false))
}

$secondi = [int]((Get-Date) - $inizio).TotalSeconds
$personaggi = @($importati | Where-Object { $_.nome -like 'SK_*' }).Count
$conti = "$($importati.Count) rifatti ($($importati.Count - $personaggi) oggetti, $personaggi personaggi)"
if ($finiture -and $impronte['Finiture'] -eq $improntaFiniture) { $conti += ', finiture comuni aggiornate' }
if ($errori.Count -gt 0) {
    Write-Output "modelli: ERRORE, $conti, $($errori.Count) non riusciti in $secondi s: $($errori -join '; ')"
    exit 1
}
Write-Output "modelli: OK, $conti in $secondi s"
exit 0
