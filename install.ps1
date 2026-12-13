# Copies the agents into your Claude Code agents folder. Existing files are kept.
param([string]$Lang = "en")
$src = if ($Lang -eq "ko") { Join-Path $PSScriptRoot "ko\agents" } else { Join-Path $PSScriptRoot "agents" }
$base = if ($env:CLAUDE_CONFIG_DIR) { $env:CLAUDE_CONFIG_DIR } else { Join-Path $HOME ".claude" }
$dst = Join-Path $base "agents"
New-Item -ItemType Directory -Force $dst | Out-Null
Get-ChildItem $src -Filter *.md | ForEach-Object {
  $t = Join-Path $dst $_.Name
  if (Test-Path $t) { "skip (exists): $t" } else { Copy-Item $_.FullName $t; "installed: $t" }
}
