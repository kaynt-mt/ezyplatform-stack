# Windows PowerShell entry point for the parity checker (scripts/parity.sh).
#
# Forwards into scripts/parity.sh through the best available POSIX bash on Windows.
# Arguments pass straight through, for example:
#   .\scripts\parity.ps1 --cloud C:\path\to\cloud --local C:\path\to\local
#
# On macOS and Linux this file is unnecessary; run ./scripts/parity.sh directly.

. (Join-Path $PSScriptRoot 'lib\Invoke-PosixEntrypoint.ps1')

$repoRoot = Split-Path $PSScriptRoot -Parent
Invoke-PosixScript -ScriptName 'parity.sh' -RepoRoot $repoRoot -Arguments $args
