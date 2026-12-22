@echo off
setlocal
title Hiraya Wildlands - local playtest (keep this window open)
cd /d "%~dp0"
echo %~dp0 | findstr /i /c:"\AppData\Local\Temp\" /c:"Rar$" >nul && (
  echo It looks like you started this from inside the ZIP file.
  echo Please right-click the ZIP, choose "Extract All...", and start START_GAME.bat from the extracted folder.
  pause
  exit /b 1
)
if not exist "runtime\node\node.exe" (
  echo The package is incomplete: runtime\node\node.exe is missing. Extract the whole ZIP again.
  pause
  exit /b 1
)
"runtime\node\node.exe" "app\launcher.mjs" start
echo.
echo The game has stopped. You can close this window.
pause
