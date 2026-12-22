@echo off
setlocal
title Hiraya Wildlands - stop
cd /d "%~dp0"
"runtime\node\node.exe" "app\launcher.mjs" stop
echo.
pause
