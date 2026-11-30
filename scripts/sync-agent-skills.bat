@echo off
REM Windows CMD entry point for the AgentKit/Ezy skill sync.
REM Delegates to scripts\sync-agent-skills.ps1. Arguments pass straight through.
REM On macOS and Linux run ./scripts/sync-agent-skills.sh directly.
setlocal
set "SCRIPT_DIR=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%sync-agent-skills.ps1" %*
exit /b %ERRORLEVEL%
