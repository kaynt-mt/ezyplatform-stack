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
        & $Exe @Prefix -c "import sys; raise SystemExit(sys.version_info < (3, 11))" > $null 2>&1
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

function Get-ProjectTargetIndex {
    param(
        [Parameter(Mandatory = $true)]
        [AllowEmptyCollection()]
        [string[]]$CommandArgs
    )
    if ($CommandArgs.Count -lt 2) { return -1 }
    if ($CommandArgs[0] -eq 'check') {
        if ($CommandArgs[1].StartsWith('-')) { return -1 }
        return 1
    }
    if ($CommandArgs[0] -ne 'new') { return -1 }

    $valueOptions = @('--mode', '--admin-url', '--site')
    $i = 1
    while ($i -lt $CommandArgs.Count) {
        $arg = $CommandArgs[$i]
        $optionName = ($arg -split '=', 2)[0]
        $matchingValueOptions = @($valueOptions | Where-Object { $_.StartsWith($optionName) })
        if ($matchingValueOptions.Count -eq 1) {
            if ($arg.Contains('=')) { $i += 1 } else { $i += 2 }
            continue
        }
        if ($arg.StartsWith('-')) {
            $i += 1
            continue
        }
        return $i
    }
    return -1
}

function ConvertTo-FallbackProjectPath {
    param(
        [Parameter(Mandatory = $true)][string]$Value,
        [Parameter(Mandatory = $true)][string]$Kind
    )
    if ($Value.StartsWith('/')) { return $Value }
    $path = $Value
    if ($path -notmatch '^[A-Za-z]:[\\/]' -and -not $path.StartsWith('\')) {
        $path = Join-Path (Get-Location).Path $path
    }
    try {
        $fullPath = [System.IO.Path]::GetFullPath($path)
    } catch {
        return $Value
    }
    if ($Kind -eq 'wsl') { return ConvertTo-WslPath $fullPath }
    if ($Kind -eq 'cygwin') { return ConvertTo-CygwinPath $fullPath }
    return ConvertTo-MsysPath $fullPath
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
    Write-Error "Python 3.11+ was not found on Windows, and no POSIX bash fallback is available. Install Python 3.11+ or Git for Windows. $($res.Reason)"
    exit 127
}

function Test-Python311VersionOutput {
    param([AllowNull()][object]$Output)
    $text = ($Output | Out-String)
    if ($text -match 'Python 3\.(\d+)\.') {
        return ([int]$Matches[1] -ge 11)
    }
    return $false
}

function Test-PosixPythonAvailable {
    param([Parameter(Mandatory = $true)][hashtable]$Resolution)
    try {
        foreach ($name in @('python3', 'python')) {
            if ($Resolution.Kind -eq 'wsl') {
                $output = & wsl.exe -e $name --version 2>&1
            } else {
                $output = & $Resolution.BashExe -c "$name --version 2>&1"
            }
            if ($LASTEXITCODE -eq 0 -and (Test-Python311VersionOutput $output)) {
                return $true
            }
        }
        return $false
    } catch {
        return $false
    }
}

if (-not (Test-PosixPythonAvailable $res) -and $res.Kind -ne 'wsl' -and (Test-WslAvailable)) {
    $wslResolution = @{ Kind = 'wsl'; BashExe = $null; Reason = $null }
    if (Test-PosixPythonAvailable $wslResolution) {
        $res = $wslResolution
    }
}
if (-not (Test-PosixPythonAvailable $res)) {
    Write-Error 'Python 3.11+ was not found on Windows or in the available POSIX fallback. Install Python 3.11+.'
    exit 127
}

$forwardedArguments = @() + $args
$projectTargetIndex = Get-ProjectTargetIndex $args
if ($projectTargetIndex -ge 0) {
    $forwardedArguments[$projectTargetIndex] = ConvertTo-FallbackProjectPath $args[$projectTargetIndex] $res.Kind
}

Write-Warning 'Windows Python 3 was not found; falling back to the POSIX ezy launcher. Install Python 3 on Windows for full native-path compatibility.'
Invoke-PosixScript -ScriptName 'ezy' -RepoRoot $repoRoot -Arguments $forwardedArguments -BashResolution $res
