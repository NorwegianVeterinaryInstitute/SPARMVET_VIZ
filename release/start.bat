@echo off
rem SPARMVET-VIZ: double-click this file to start the app. Nothing is installed on your computer.
cd /d "%~dp0"
set PYTHONUTF8=1
rem -I: only this release's Python and libraries; never the user site-packages or a PYTHONPATH of the computer
"%~dp0python\python.exe" -I -X utf8 "%~dp0launch.py" %*
echo.
echo The app has stopped. Press any key to close this window.
pause >nul
