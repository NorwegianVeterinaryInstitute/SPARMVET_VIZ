@echo off
rem SPARMVET-VIZ: double-click this file to start the app. Nothing is installed on your computer.
cd /d "%~dp0"
set PYTHONUTF8=1
"%~dp0python\python.exe" "%~dp0launch.py" %*
echo.
echo The app has stopped. Press any key to close this window.
pause >nul
