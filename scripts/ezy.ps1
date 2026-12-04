# Windows PowerShell entry point for the pinned ezy CLI (scripts/ezy).
#
# Equivalent of ./scripts/ezy for Windows users. It resolves a POSIX bash
# (Git-Bash preferred, then MSYS2/Cygwin bash on PATH, then WSL) and forwards every
# argument into scripts/ezy unchanged.
#
# Usage:
#   .\scripts\ezy.ps1 --version
#   .\scripts\ezy.ps1 new ..\my-app --mode local
#
# On macOS and Linux this file is unnecessary; run ./scripts/ezy directly.

. (Join-Path $PSScriptRoot 'lib\Invoke-PosixEntrypoint.ps1')

$repoRoot = Split-Path $PSScriptRoot -Parent
Invoke-PosixScript -ScriptName 'ezy' -RepoRoot $repoRoot -Arguments $args -ConvertWindowsPathArguments
