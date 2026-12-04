# Windows PowerShell entry point for the pinned ezy CLI (scripts/ezy).
#
# The CLI itself is Python and already selects its Windows-specific implementation
# where one is needed (for example `ezy dev` runs ezydev.ps1). A working Windows
# Python is preferred so project paths stay native. When no Windows Python exists,
# the wrapper falls back to the POSIX launcher through the shared bash resolver;
# explicit project directories for `new` and `check` are translated for WSL/Cygwin.
#
# Usage:
#   .\scripts\ezy.ps1 --version
#   .\scripts\ezy.ps1 new ..\my-app --mode local
#
# On macOS and Linux this file is unnecessary; run ./scripts/ezy directly.

if ($args.Count -gt 0 -and $args[0] -in @('update', 'upgrade', 'uninstall')) {
    Write-Error "ezy $($args[0]): this stack pins the CLI in upstream.lock.json; update the pin and run python3 scripts/sync-upstream.py (see README)."
    exit 2
}

$repoRoot = Split-Path $PSScriptRoot -Parent
$runner = Join-Path $repoRoot 'scripts\ezy_runner.py'

function Test-PythonInvocation {
    param(
        [Parameter(Mandatory = $true)][string]$Exe,
        [string[]]$Prefix = @()
    )
    try {
        & $Exe @Prefix --version > $null 2>&1
        return ($LASTEXITCODE -eq 0)
    } catch {
        return $false
    }
}

function Get-PythonInvocation {
    $py = Get-Command py -ErrorAction SilentlyContinue
    if ($py -and (Test-PythonInvocation $py.Source @('-3'))) {
        return @{ Exe = $py.Source; Prefix = @('-3') }
    }
    foreach ($name in @('python', 'python3')) {
        $candidate = Get-Command $name -ErrorAction SilentlyContinue
        if ($candidate -and (Test-PythonInvocation $candidate.Source)) {
            return @{ Exe = $candidate.Source; Prefix = @() }
        }
    }
    return $null
}

function Test-FallbackProjectPath {
    param([AllowNull()][string]$Value)
    if ([string]::IsNullOrWhiteSpace($Value) -or $Value.StartsWith('-')) { return $false }
    return (
        $Value -match '^[A-Za-z]:[\\/]' -or
        $Value -match '^\.{1,2}[\\/]' -or
        $Value.StartsWith('\')
    )
}

function ConvertTo-FallbackProjectPath {
    param(
        [Parameter(Mandatory = $true)][string]$Value,
        [Parameter(Mandatory = $true)][string]$Kind
    )
    $path = $Value
    if ($path -match '^\.{1,2}[\\/]') {
        $path = Join-Path (Get-Location).Path $path
    }
    try {
        $fullPath = [System.IO.Path]::GetFullPath($path)
    } catch {
        return $Value
    }
    if ($Kind -eq 'wsl') { return ConvertTo-WslPath $fullPath }
    if ($Kind -eq 'cygwin') { return ConvertTo-CygwinPath $fullPath }
    return $Value
}

$python = Get-PythonInvocation
if ($python) {
    $pythonArgs = $python.Prefix + @('-I', $runner, $repoRoot) + $args
    & $python.Exe @pythonArgs
    exit $LASTEXITCODE
}

. (Join-Path $PSScriptRoot 'lib\Invoke-PosixEntrypoint.ps1')
$res = Resolve-Bash
if (-not $res.Kind) {
    Write-Error "Python 3 was not found on Windows, and no POSIX bash fallback is available. Install Python 3 or Git for Windows. $($res.Reason)"
    exit 127
}

$forwardedArguments = @() + $args
if (($res.Kind -eq 'wsl' -or $res.Kind -eq 'cygwin') -and
    $args.Count -gt 1 -and $args[0] -in @('new', 'check') -and
    (Test-FallbackProjectPath $args[1])) {
    $forwardedArguments[1] = ConvertTo-FallbackProjectPath $args[1] $res.Kind
}

Write-Warning 'Windows Python 3 was not found; falling back to the POSIX ezy launcher. Install Python 3 on Windows for full native-path compatibility.'
Invoke-PosixScript -ScriptName 'ezy' -RepoRoot $repoRoot -Arguments $forwardedArguments
