# Shared bash resolver for the Windows entry-point wrappers.
#
# Locates a POSIX bash capable of running the stack's shell entry points
# (up.sh, parity.sh, sync-agent-skills.sh, rollback-*.sh) on Windows and
# converts the invocation into the correct bash command line.
#
# Resolution order (first working candidate wins):
#   1. Git-Bash   (preferred: lightweight, predictable, ships docker/python/curl access
#                  and MSYS2 path conversion; installed with Git for Windows)
#   2. bash on PATH that is NOT the WSL shim  (e.g. a user-pinned MSYS2/Cygwin bash)
#   3. WSL        (fallback: uses the default distro; requires the repo to be reachable
#                  through /mnt/<drive> and docker/python available inside the distro)
#
# The resolver never picks the bare WSL shim (C:\Windows\System32\bash.exe) ahead of
# Git-Bash because that shim enters the default WSL distro, which for Docker Desktop
# users is the minimal docker-desktop distro that cannot drive the user's compose project.

function Get-GitBashPath {
    $candidates = @()
    $git = Get-Command git -ErrorAction SilentlyContinue
    if ($git) {
        # git.exe lives in <root>\cmd\git.exe; bash is at <root>\bin\bash.exe
        $gitRoot = Split-Path (Split-Path $git.Source)
        $candidates += (Join-Path $gitRoot 'bin\bash.exe')
    }
    $candidates += @(
        (Join-Path $env:ProgramFiles 'Git\bin\bash.exe'),
        (Join-Path ${env:ProgramFiles(x86)} 'Git\bin\bash.exe'),
        (Join-Path $env:LOCALAPPDATA 'Programs\Git\bin\bash.exe')
    )
    foreach ($c in $candidates) {
        if ($c -and (Test-Path $c)) { return $c }
    }
    return $null
}

function Test-IsWslShim {
    param([string]$Path)
    return ($Path -replace '/', '\') -match '\\(Windows|WINDOWS)\\(System32|system32)\\bash\.exe$'
}

function Get-PathBash {
    $bash = Get-Command bash -ErrorAction SilentlyContinue
    if ($bash -and -not (Test-IsWslShim $bash.Source)) {
        return $bash.Source
    }
    return $null
}

function Get-BashKind {
    param([Parameter(Mandatory = $true)][string]$BashExe)
    try {
        $kind = (& $BashExe -c 'case "$OSTYPE" in cygwin*) printf cygwin;; *) printf msys;; esac' 2>$null | Select-Object -First 1)
        if ($kind -eq 'cygwin') { return 'cygwin' }
    } catch {
        # A non-Cygwin MSYS2 bash uses the same path form as Git-Bash, so keep that default.
    }
    return 'msys'
}

function Test-WslAvailable {
    $wsl = Get-Command wsl.exe -ErrorAction SilentlyContinue
    if (-not $wsl) { return $false }
    try {
        $null = & wsl.exe -e true 2>$null
        return ($LASTEXITCODE -eq 0)
    } catch {
        return $false
    }
}

function Resolve-Bash {
    <#
    .SYNOPSIS
        Returns a hashtable describing the best available bash invocation, or $null
        with a human-readable reason when no POSIX bash can drive the stack.
    #>
    $gitBash = Get-GitBashPath
    if ($gitBash) {
        return @{ Kind = 'gitbash'; BashExe = $gitBash; Reason = $null }
    }
    $pathBash = Get-PathBash
    if ($pathBash) {
        return @{ Kind = (Get-BashKind $pathBash); BashExe = $pathBash; Reason = $null }
    }
    if (Test-WslAvailable) {
        return @{ Kind = 'wsl'; BashExe = $null; Reason = $null }
    }
    return @{
        Kind    = $null
        BashExe = $null
        Reason  = 'No POSIX bash found. Install Git for Windows (Git-Bash) or enable WSL2.'
    }
}

function ConvertTo-MsysPath {
    <#
    .SYNOPSIS
        Converts a Windows path like D:\ezyplatform-stack into the MSYS2/Git-Bash
        form /d/ezyplatform-stack used by Git-Bash and MSYS2 bash.
    #>
    param([Parameter(Mandatory = $true)][string]$WindowsPath)
    $p = $WindowsPath -replace '\\', '/'
    if ($p -match '^([A-Za-z]):(.*)$') {
        $drive = $Matches[1].ToLower()
        $rest = $Matches[2]
        return "/$drive$rest"
    }
    return $p
}

function ConvertTo-CygwinPath {
    <#
    .SYNOPSIS
        Converts a Windows path like D:\ezyplatform-stack into the Cygwin form
        /cygdrive/d/ezyplatform-stack.
    #>
    param([Parameter(Mandatory = $true)][string]$WindowsPath)
    $p = $WindowsPath -replace '\\', '/'
    if ($p -match '^([A-Za-z]):(.*)$') {
        $drive = $Matches[1].ToLower()
        $rest = $Matches[2]
        return "/cygdrive/$drive$rest"
    }
    return $p
}

function ConvertTo-WslPath {
    <#
    .SYNOPSIS
        Converts a Windows path like D:\ezyplatform-stack into the WSL form
        /mnt/d/ezyplatform-stack.
    #>
    param([Parameter(Mandatory = $true)][string]$WindowsPath)
    $p = $WindowsPath -replace '\\', '/'
    if ($p -match '^([A-Za-z]):(.*)$') {
        $drive = $Matches[1].ToLower()
        $rest = $Matches[2]
        return "/mnt/$drive$rest"
    }
    return $p
}
