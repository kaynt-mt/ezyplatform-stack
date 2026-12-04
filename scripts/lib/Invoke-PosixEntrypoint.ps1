# Shared POSIX entry-point invocation engine for the Windows wrappers.
#
# Invoke-PosixScript resolves a usable bash (via Resolve-Bash.ps1) and executes one of
# the stack's shell entry points with correct path conversion, environment passthrough,
# and exit-code propagation. Each public wrapper (up.ps1, parity.ps1, ...) is a thin
# shim over this function so the resolution and forwarding logic lives in exactly one
# place.

. (Join-Path $PSScriptRoot 'Resolve-Bash.ps1')

function Invoke-PosixScript {
    <#
    .SYNOPSIS
        Runs a repository bash entry point under the best available POSIX bash on Windows.

    .PARAMETER ScriptName
        File name of the shell script inside <repo>\scripts (for example "up.sh").

    .PARAMETER Arguments
        Arguments to pass through to the script, preserving order and quoting.

    .PARAMETER RepoRoot
        Repository root; defaults to the parent of the scripts directory.
    #>
    param(
        [Parameter(Mandatory = $true)][string]$ScriptName,
        [Parameter(ValueFromRemainingArguments = $true)][string[]]$Arguments,
        [string]$RepoRoot,
        [hashtable]$BashResolution
    )

    if (-not $RepoRoot) {
        # $PSScriptRoot is <repo>\scripts\lib; the repo root is two levels up.
        $RepoRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
    }
    $RepoRoot = [System.IO.Path]::GetFullPath($RepoRoot)

    $res = if ($BashResolution) { $BashResolution } else { Resolve-Bash }
    if (-not $res.Kind) {
        Write-Error $res.Reason
        exit 127
    }

    $scriptWindows = Join-Path $RepoRoot "scripts\$ScriptName"


    if ($res.Kind -eq 'wsl') {
        # WSL path conversion; the distro must reach the repo through /mnt/<drive>.
        $scriptPosix = ConvertTo-WslPath $scriptWindows
        $wslArgs = @('-e', 'bash', $scriptPosix) + $Arguments
        & wsl.exe @wslArgs
        exit $LASTEXITCODE
    }

    # gitbash / msys / cygwin path conversion.
    $scriptPosix = if ($res.Kind -eq 'cygwin') {
        ConvertTo-CygwinPath $scriptWindows
    } else {
        ConvertTo-MsysPath $scriptWindows
    }

    # Build a single bash -c command so that arguments with spaces survive intact.
    # Each argument is single-quoted for bash after escaping embedded single quotes.
    $escape = { param($s) "'" + ($s -replace "'", "'\''") + "'" }
    $bashParts = @(& $escape $scriptPosix)
    foreach ($a in $Arguments) {
        $bashParts += & $escape $a
    }
    $bashCommand = $bashParts -join ' '

    & $res.BashExe -c $bashCommand
    exit $LASTEXITCODE
}
