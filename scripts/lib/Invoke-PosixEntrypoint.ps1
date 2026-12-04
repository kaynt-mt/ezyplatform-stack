# Shared POSIX entry-point invocation engine for the Windows wrappers.
#
# Invoke-PosixScript resolves a usable bash (via Resolve-Bash.ps1) and executes one of
# the stack's shell entry points with correct path conversion, environment passthrough,
# and exit-code propagation. Each public wrapper (up.ps1, parity.ps1, ...) is a thin
# shim over this function so the resolution and forwarding logic lives in exactly one
# place.

. (Join-Path $PSScriptRoot 'Resolve-Bash.ps1')

function Test-WindowsPathArgument {
    param([AllowNull()][string]$Value)
    if ([string]::IsNullOrWhiteSpace($Value) -or $Value.StartsWith('-')) { return $false }
    return (
        $Value -match '^[A-Za-z]:[\\/]' -or
        $Value -match '^\.{1,2}[\\/]' -or
        $Value.Contains('\')
    )
}

function ConvertTo-PosixArgument {
    param(
        [Parameter(Mandatory = $true)][string]$Value,
        [Parameter(Mandatory = $true)][string]$Kind
    )
    if (-not (Test-WindowsPathArgument $Value)) { return $Value }
    $path = $Value
    if ($path -notmatch '^[A-Za-z]:[\\/]' -and -not $path.StartsWith('\\') -and -not $path.StartsWith('\')) {
        $path = Join-Path (Get-Location).Path $path
    }
    try {
        $fullPath = [System.IO.Path]::GetFullPath($path)
    } catch {
        return $Value
    }
    switch ($Kind) {
        'wsl' { return ConvertTo-WslPath $fullPath }
        'cygwin' { return ConvertTo-CygwinPath $fullPath }
        default { return ConvertTo-MsysPath $fullPath }
    }
}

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
        [switch]$ConvertWindowsPathArguments
    )

    if (-not $RepoRoot) {
        # $PSScriptRoot is <repo>\scripts\lib; the repo root is two levels up.
        $RepoRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
    }
    $RepoRoot = [System.IO.Path]::GetFullPath($RepoRoot)

    $res = Resolve-Bash
    if (-not $res.Kind) {
        Write-Error $res.Reason
        exit 127
    }

    $scriptWindows = Join-Path $RepoRoot "scripts\$ScriptName"
    $forwardedArguments = @($Arguments)
    if ($ConvertWindowsPathArguments -and $Arguments.Count -gt 0 -and $Arguments[0] -eq 'new') {
        $forwardedArguments = @($Arguments | ForEach-Object { ConvertTo-PosixArgument $_ $res.Kind })
    }

    if ($res.Kind -eq 'wsl') {
        # WSL path conversion; the distro must reach the repo through /mnt/<drive>.
        $scriptPosix = ConvertTo-WslPath $scriptWindows
        $wslArgs = @('-e', 'bash', $scriptPosix) + $forwardedArguments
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
    foreach ($a in $forwardedArguments) {
        $bashParts += & $escape $a
    }
    $bashCommand = $bashParts -join ' '

    & $res.BashExe -c $bashCommand
    exit $LASTEXITCODE
}
