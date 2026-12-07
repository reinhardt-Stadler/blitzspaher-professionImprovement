# Sync skill/ (single source of truth) into bundle/skills/project-review/.
# Usage: pwsh scripts/sync-bundle.ps1
$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $PSScriptRoot
$src  = Join-Path $root 'skill'
$dst  = Join-Path $root 'bundle\skills\project-review'

if (-not (Test-Path $src)) { throw "skill/ not found: $src" }
if (-not (Test-Path (Join-Path $src 'SKILL.md'))) { throw "SKILL.md not found under $src" }

if (Test-Path $dst) { Remove-Item $dst -Recurse -Force }
New-Item -ItemType Directory -Path $dst -Force | Out-Null

robocopy $src $dst /E /XD __pycache__ /XF *.pyc /NFL /NDL /NJH /NJS /NP | Out-Null
if ($LASTEXITCODE -ge 8) { throw "robocopy failed with exit code $LASTEXITCODE" }

Write-Host "synced: $src -> $dst"
