@echo off
REM Windows CMD entry point for the EzyPlatform stack.
REM
REM Thin launcher for users who only have cmd.exe. It delegates to the PowerShell
REM wrapper (scripts\up.ps1), which resolves a POSIX bash and forwards into
REM scripts\up.sh. Arguments pass straight through.
REM
REM Usage:
REM   scripts\up.bat
REM
REM On macOS and Linux this file is unnecessary; run ./scripts/up.sh directly.

setlocal
set "SCRIPT_DIR=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%up.ps1" %*
exit /b %ERRORLEVEL%
