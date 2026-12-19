param(
    [Parameter(Mandatory = $true)][string]$Brief,
    [Parameter(Mandatory = $true)][ValidatePattern('^[A-Za-z0-9][A-Za-z0-9_-]*$')][string]$Name,
    [string]$Root,
    [string]$Model = 'opencode-go/deepseek-v4.1-flash',
    [ValidateRange(0, 86400)][int]$DelaiSansSortie = 900,
    [string]$JournalOpenCode,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$blocage = Join-Path $env:USERPROFILE '.codex\opencode_bloque.flag'
if ((Test-Path -LiteralPath $blocage) -and -not $DryRun) {
    [Console]::Error.WriteLine("Delegation a OpenCode bloquee par l'utilisateur ($blocage). Ne pas contourner : router vers Ollama ou un sous-agent Claude.")
    exit 3
}
function Get-OpenCodeFinalMessage {
    param([string]$LogText)

    $cleanText = $LogText -replace '\x1B\][^\x07\x1B]*(?:\x07|\x1B\\)', ''
    $cleanText = $cleanText -replace '\x1B\[[0-?]*[ -/]*[@-~]', ''
    $lines = @($cleanText -split '\r?\n')
    $parts = @()
    $messageId = $null
    $hasEvents = $false
    foreach ($line in $lines) {
        try { $event = $line | ConvertFrom-Json -ErrorAction Stop } catch { continue }
        if ($event.type -in @('step_start', 'step_finish', 'tool_use', 'text', 'error')) {
            $hasEvents = $true
        }
        if ($event.type -eq 'text' -and $null -ne $event.part.text) {
            if ($event.part.messageID -ne $messageId) {
                $parts = @()
                $messageId = $event.part.messageID
            }
            $parts += [string]$event.part.text
        }
    }
    if ($hasEvents) {
        $text = ($parts -join "`n") -replace '\x1B\][^\x07\x1B]*(?:\x07|\x1B\\)', ''
        return ($text -replace '\x1B\[[0-?]*[ -/]*[@-~]', '').Trim()
    }

    $statusLines = @($lines | Select-String -Pattern '^\s*STATUT\s*:')
    if ($statusLines.Count -eq 0) { return '' }
    $statusIndex = $statusLines[-1].LineNumber - 1
    $start = 0
    for ($i = 0; $i -lt $statusIndex; $i++) {
        if ($lines[$i] -match '^(?:[^\p{L}\p{N}\s]+|\u00D4\S+)\s+(?:Read|Grep|Glob|Bash|Write|Edit|Task)\b|^\$\s|^>\s+(?:build|plan)\b') {
            $start = $i + 1
        }
    }
    return ($lines[$start..($lines.Count - 1)] -join "`n").Trim()
}

function Get-TailleFichier {
    param([string]$Chemin)

    if (-not $Chemin -or -not (Test-Path -LiteralPath $Chemin -PathType Leaf)) { return 0L }
    $flux = $null
    try {
        $flux = New-Object IO.FileStream($Chemin, [IO.FileMode]::Open, [IO.FileAccess]::Read, ([IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete))
        return [long]$flux.Length
    } catch { return 0L } finally { if ($flux) { $flux.Dispose() } }
}

function Read-SuiteJournal {
    param([string]$Chemin, [ref]$Position)

    if (-not $Chemin -or -not (Test-Path -LiteralPath $Chemin -PathType Leaf)) { return '' }
    $flux = $null
    try {
        $flux = New-Object IO.FileStream($Chemin, [IO.FileMode]::Open, [IO.FileAccess]::Read, ([IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete))
        if ($flux.Length -lt $Position.Value) { $Position.Value = 0L }
        $taille = [int][Math]::Min($flux.Length - $Position.Value, 4194304L)
        if ($taille -le 0) { return '' }
        [void]$flux.Seek($Position.Value, [IO.SeekOrigin]::Begin)
        $octets = New-Object byte[] $taille
        $lu = 0
        while ($lu -lt $taille) {
            $n = $flux.Read($octets, $lu, $taille - $lu)
            if ($n -le 0) { break }
            $lu += $n
        }
        $fin = [Array]::LastIndexOf($octets, [byte]10, $lu - 1)
        if ($fin -lt 0) { return '' }
        $Position.Value = $Position.Value + $fin + 1
        return [Text.Encoding]::UTF8.GetString($octets, 0, $fin + 1)
    } catch { return '' } finally { if ($flux) { $flux.Dispose() } }
}

function Stop-ArbreProcessus {
    param([Diagnostics.Process]$Processus)

    $preference = $ErrorActionPreference
    try {
        $ErrorActionPreference = 'Continue'
        & taskkill /PID $Processus.Id /T /F *> $null
    } catch { } finally { $ErrorActionPreference = $preference }
    if (-not $Processus.WaitForExit(10000)) {
        try { $Processus.Kill() } catch { }
        [void]$Processus.WaitForExit(5000)
    }
}

function Get-PlafondOpenCode {
    param([string]$Texte, [string]$Modele)

    if (-not $Texte) { return $null }
    $morceaux = $Modele -split '/', 2
    if ($morceaux.Count -ne 2) { return $null }
    $fournisseur = 'providerID=' + [regex]::Escape($morceaux[0]) + '(?:\s|$)'
    $nom = 'modelID=' + [regex]::Escape($morceaux[1]) + '(?:\s|$)'
    foreach ($ligne in ($Texte -split '\r?\n')) {
        if ($ligne -notmatch 'level=ERROR' -or $ligne -notmatch 'usage limit reached') { continue }
        if ($ligne -match $fournisseur -and $ligne -match $nom) {
            if ($ligne -match 'error\.error="([^"]*)') { return $Matches[1] }
            return $ligne
        }
    }
    return $null
}

if (-not $Root) { $Root = Split-Path -Parent $MyInvocation.MyCommand.Path | Split-Path -Parent }
$Root = (Resolve-Path -LiteralPath $Root).ProviderPath
$utf8 = New-Object Text.UTF8Encoding $false
$briefText = if (Test-Path -LiteralPath $Brief -PathType Leaf) {
    [IO.File]::ReadAllText((Resolve-Path -LiteralPath $Brief).ProviderPath)
} else { $Brief }
$preamble = [IO.File]::ReadAllText((Join-Path $PSScriptRoot 'PREAMBULE.md'))
$dir = Join-Path $Root ("_codex\runs\{0}_oc_{1}_{2}" -f (Get-Date -Format 'yyyyMMdd_HHmmss_fff'), $Name, ([guid]::NewGuid().ToString('N').Substring(0, 8)))
$briefFile = Join-Path $dir 'brief.md'
$log = Join-Path $dir 'log.txt'
$report = Join-Path $dir 'rapport.md'
$command = Get-Command opencode -CommandType Application, ExternalScript -ErrorAction SilentlyContinue | Select-Object -First 1
$executable = if ($command) { $command.Source } else { 'opencode' }
$message = 'Execute le brief joint (brief.md) et termine par le rapport final au format demande.'
$arguments = @('run', $message, '-m', $Model, '--dir', $Root, '-f', $briefFile, '--format', 'json')
$quoted = @($executable) + $arguments | ForEach-Object { "'" + $_.Replace("'", "''") + "'" }
$ligneCommande = '@() | & ' + ($quoted -join ' ') + " *> '$($log.Replace("'", "''"))'"
if ($DryRun) {
    Write-Output $ligneCommande
    return
}
if (-not $command) { throw 'OpenCode introuvable : installer OpenCode et l''ajouter au PATH.' }
New-Item -ItemType Directory -Path $dir | Out-Null
[IO.File]::WriteAllText($briefFile, "$preamble`n`n# Brief`n$briefText", $utf8)
if (-not $JournalOpenCode) { $JournalOpenCode = Join-Path $env:USERPROFILE '.local\share\opencode\log\opencode.log' }
$positionJournal = Get-TailleFichier $JournalOpenCode
$enfant = "`$ErrorActionPreference = 'Continue'; $ligneCommande; exit `$LASTEXITCODE"
$info = New-Object Diagnostics.ProcessStartInfo
$info.FileName = (Get-Process -Id $PID).Path
$info.Arguments = '-NoProfile -NonInteractive -ExecutionPolicy Bypass -EncodedCommand ' + [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($enfant))
$info.WorkingDirectory = (Get-Location).ProviderPath
$info.UseShellExecute = $false
$info.CreateNoWindow = $true
$info.RedirectStandardInput = $true
$processus = [Diagnostics.Process]::Start($info)
$processus.StandardInput.Close()
$arret = $null
$plafond = $null
$tailleLog = -1L
$derniereSortie = Get-Date
try {
    while (-not $processus.WaitForExit(1000)) {
        $taille = Get-TailleFichier $log
        if ($taille -ne $tailleLog) { $tailleLog = $taille; $derniereSortie = Get-Date }
        $plafond = Get-PlafondOpenCode -Texte (Read-SuiteJournal -Chemin $JournalOpenCode -Position ([ref]$positionJournal)) -Modele $Model
        if ($plafond) { $arret = 'plafond'; break }
        if ($DelaiSansSortie -gt 0 -and ((Get-Date) - $derniereSortie).TotalSeconds -ge $DelaiSansSortie) { $arret = 'delai'; break }
    }
    if ($arret) {
        Stop-ArbreProcessus $processus
        $code = if ($arret -eq 'plafond') { 6 } else { 7 }
    } else {
        $processus.WaitForExit()
        $code = $processus.ExitCode
        $plafond = Get-PlafondOpenCode -Texte (Read-SuiteJournal -Chemin $JournalOpenCode -Position ([ref]$positionJournal)) -Modele $Model
    }
} finally {
    if (-not $processus.HasExited) { Stop-ArbreProcessus $processus }
    $processus.Dispose()
}
$logText = if (Test-Path -LiteralPath $log -PathType Leaf) { [string](Get-Content -LiteralPath $log -Raw) } else { '' }
[IO.File]::WriteAllText($log, $logText, $utf8)
$finalMessage = Get-OpenCodeFinalMessage -LogText $logText
$reportLines = @($finalMessage -split '\r?\n')
$rapportValide = [bool]($reportLines -match '^\s*STATUT\s*:')
if ($arret -eq 'delai') {
    $reportLines = @('STATUT: ECHEC', 'FICHIERS: inconnus', "VERIFS: executant arrete -> code $code", "OUVERT: aucune sortie pendant $DelaiSansSortie s, executant arrete ; consulter $log")
    [Console]::Error.WriteLine("OpenCode arrete : aucune sortie pendant $DelaiSansSortie s ($Model).")
} elseif ($plafond -and ($arret -or -not $rapportValide)) {
    $code = 6
    $reportLines = @('STATUT: ECHEC', 'FICHIERS: inconnus', "VERIFS: executant arrete -> code $code", "OUVERT: plafond d'usage atteint pour $Model ($plafond) ; relancer avec un autre modele (-Model)")
    [Console]::Error.WriteLine("OpenCode arrete : plafond d'usage atteint pour $Model. Relancer avec un autre modele (-Model).")
} elseif (-not $rapportValide) {
    $reportLines = @('STATUT: ECHEC', 'FICHIERS: inconnus', "VERIFS: executant -> code $code", "OUVERT: rapport absent ou incomplet ; consulter $log")
    if ($code -eq 0) { $code = 1 }
}
[IO.File]::WriteAllLines($report, [string[]]$reportLines, $utf8)
Get-Content -LiteralPath $report -Encoding UTF8
exit $code
