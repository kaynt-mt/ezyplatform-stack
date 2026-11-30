# Windows PowerShell entry point for the 1.6.1 -> 1.6.0 rollback (scripts/rollback-1.6.1.sh).
#
# Forwards into scripts/rollback-1.6.1.sh through the best available POSIX bash on
# Windows. Default mode is --dry-run; pass --execute to perform the rollback.
#
#   .\scripts\rollback-1.6.1.ps1 --execute --both
#
# On macOS and Linux this file is unnecessary; run ./scripts/rollback-1.6.1.sh directly.

. (Join-Path $PSScriptRoot 'lib\Invoke-PosixEntrypoint.ps1')

$repoRoot = Split-Path $PSScriptRoot -Parent
Invoke-PosixScript -ScriptName 'rollback-1.6.1.sh' -RepoRoot $repoRoot -Arguments $args
