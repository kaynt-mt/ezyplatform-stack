@echo off
REM Windows CMD entry point for the pinned ezy CLI.
REM
REM Thin launcher for users who only have cmd.exe. It delegates to the PowerShell
REM wrapper (scripts\ezy.ps1), which resolves a POSIX bash and forwards into
REM scripts/ezy. Arguments pass straight through.
REM
REM Usage:
REM   scripts\ezy.bat --version
REM
REM On macOS and Linux this file is unnecessary; run ./scripts/ezy directly.

setlocal
set "SCRIPT_DIR=%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "%SCRIPT_DIR%ezy.ps1" %*
exit /b %ERRORLEVEL%
