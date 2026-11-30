@echo off
REM Windows CMD entry point for the parity checker.
REM Delegates to scripts\parity.ps1. Arguments pass straight through.
REM On macOS and Linux run ./scripts/parity.sh directly.
setlocal
set "SCRIPT_DIR=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%parity.ps1" %*
exit /b %ERRORLEVEL%
