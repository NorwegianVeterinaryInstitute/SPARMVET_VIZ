@echo off
rem SPARMVET-VIZ with uv: double-click to start. uv fetches Python and the libraries the first time (internet needed then).
cd /d "%~dp0"
set PYTHONUTF8=1
set "UV=uv"
where uv >nul 2>nul || set "UV=%USERPROFILE%\.local\bin\uv.exe"
"%UV%" run --frozen --no-dev python launch.py %*
echo.
echo The app has stopped, or uv could not run (is uv installed? see README.txt). Press any key to close this window.
pause >nul
