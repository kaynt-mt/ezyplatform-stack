@echo off
REM Windows CMD entry point for the 1.6.1 -> 1.6.0 rollback.
REM Delegates to scripts\rollback-1.6.1.ps1. Default mode is --dry-run.
REM On macOS and Linux run ./scripts/rollback-1.6.1.sh directly.
setlocal
set "SCRIPT_DIR=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%rollback-1.6.1.ps1" %*
exit /b %ERRORLEVEL%
