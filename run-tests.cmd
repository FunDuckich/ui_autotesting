@echo off
setlocal
chcp 65001 >nul
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0run-tests.ps1"
set "EXIT_CODE=%ERRORLEVEL%"
if not defined COLORLON_NO_OPEN pause
exit /b %EXIT_CODE%
