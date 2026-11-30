# Windows PowerShell entry point for the AgentKit/Ezy skill sync (scripts/sync-agent-skills.sh).
#
# Forwards into scripts/sync-agent-skills.sh through the best available POSIX bash on
# Windows. Uses a licensed AgentKit when AGENTKIT_API_KEY is set, otherwise the Ezy-only
# skill set, exactly like the shell version.
#
# On macOS and Linux this file is unnecessary; run ./scripts/sync-agent-skills.sh directly.

. (Join-Path $PSScriptRoot 'lib\Invoke-PosixEntrypoint.ps1')

$repoRoot = Split-Path $PSScriptRoot -Parent
Invoke-PosixScript -ScriptName 'sync-agent-skills.sh' -RepoRoot $repoRoot -Arguments $args
