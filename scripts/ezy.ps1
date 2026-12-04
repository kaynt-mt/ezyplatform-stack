# Windows PowerShell entry point for the pinned ezy CLI (scripts/ezy).
#
# The CLI itself is Python and already selects its Windows-specific implementation
# where one is needed (for example `ezy dev` runs ezydev.ps1). Invoking it directly
# keeps Windows paths native instead of routing them through WSL/MSYS path rewrites.
#
# Usage:
#   .\scripts\ezy.ps1 --version
#   .\scripts\ezy.ps1 new ..\my-app --mode local
#
# On macOS and Linux this file is unnecessary; run ./scripts/ezy directly.

$repoRoot = Split-Path $PSScriptRoot -Parent
$runner = Join-Path $repoRoot 'scripts\ezy_runner.py'

$pythonExe = $null
$pythonPrefix = @()
$py = Get-Command py -ErrorAction SilentlyContinue
if ($py) {
    $pythonExe = $py.Source
    $pythonPrefix = @('-3')
} else {
    foreach ($name in @('python', 'python3')) {
        $candidate = Get-Command $name -ErrorAction SilentlyContinue
        if ($candidate -and $candidate.Source -notmatch '\\WindowsApps\\python(3)?\.exe$') {
            $pythonExe = $candidate.Source
            break
        }
    }
}
if (-not $pythonExe) {
    Write-Error 'Python 3 was not found. Install Python 3 or enable the py launcher.'
    exit 127
}

$pythonArgs = @($pythonPrefix) + @('-I', $runner, $repoRoot) + @($args)
& $pythonExe @pythonArgs
exit $LASTEXITCODE
