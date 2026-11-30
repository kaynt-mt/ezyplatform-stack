# Windows PowerShell entry point for the EzyPlatform stack.
#
# Equivalent of ./scripts/up.sh for Windows users. It resolves a POSIX bash
# (Git-Bash preferred, then MSYS2/Cygwin bash on PATH, then WSL) and forwards every
# argument and environment variable into scripts/up.sh unchanged.
#
# Usage:
#   powershell -ExecutionPolicy Bypass -File scripts\up.ps1
#   .\scripts\up.ps1                     (from an elevated or policy-permitting shell)
#   .\scripts\up.ps1 -EZY_ADMIN_PORT ... (arguments pass straight through to up.sh)
#
# On macOS and Linux this file is unnecessary; run ./scripts/up.sh directly.

. (Join-Path $PSScriptRoot 'lib\Invoke-PosixEntrypoint.ps1')

$repoRoot = Split-Path $PSScriptRoot -Parent
Invoke-PosixScript -ScriptName 'up.sh' -RepoRoot $repoRoot -Arguments $args
