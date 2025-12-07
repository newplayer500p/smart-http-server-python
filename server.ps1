# PowerShell wrapper for server.py
# Usage: server [port] [path] [-f|--force] [--bind-local]

param([Parameter(ValueFromRemainingArguments=$true)]$Args)

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition

# Detect Python (compatible PS 5.1)
$py = Get-Command python -EA SilentlyContinue
if (-not $py) { $py = Get-Command python3 -EA SilentlyContinue }
if (-not $py) { $py = Get-Command py -EA SilentlyContinue }

if (-not $py) { Write-Error "PYTHON non trouvé dans PATH"; exit 1 }
$PY = $py.Path

# Defaults
$PORT="5000"
$DIR=$null
$FORCE=$false
$BINDLOCAL=$false

foreach($a in $Args){
    switch($a){
        "-f" { $FORCE=$true; continue }
        "--force" { $FORCE=$true; continue }
        "--bind-local" { $BINDLOCAL=$true; continue }

        default {
            if($PORT -eq "5000" -and $Args[0] -match "^[0-9]+$"){
                $PORT=$a
            } elseif(-not $DIR) {
                $DIR=$a
            }
        }
    }
}

# ---------- Build arguments list ----------
$pyArgs = @((Join-Path $scriptDir "server.py"), $PORT)

if($DIR)        { $pyArgs += @("--dir", $DIR) }
if($FORCE)      { $pyArgs += "--force-listing" }
if($BINDLOCAL)  { $pyArgs += "--bind-local" }

# ----------- RUN -------------
$dirMsg = if($DIR) { $DIR } else { "courant" }
Write-Host "🚀 Serveur lancé sur port $PORT  (Dir=$dirMsg)"

# ✅ Correct way to call with arguments
& $PY @pyArgs