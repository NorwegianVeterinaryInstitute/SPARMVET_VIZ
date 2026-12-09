@echo off
rem SPARMVET-VIZ with uv: double-click to start. uv fetches Python and the libraries the first time (internet needed then).
cd /d "%~dp0"
set PYTHONUTF8=1
set "UV=uv"
where uv >nul 2>nul || set "UV=%USERPROFILE%\.local\bin\uv.exe"
rem -I: only the libraries of uv.lock; never the user site-packages or a PYTHONPATH of the computer. --fetch-quarto, --fetch-tinytex and --fetch-chromium: the pinned Quarto, LaTeX (TinyTeX) and headless browser are downloaded at the first start.
"%UV%" run --frozen --no-dev python -I -X utf8 launch.py --fetch-quarto --fetch-tinytex --fetch-chromium %*
echo.
echo The app has stopped, or uv could not run (is uv installed? see README.txt). Press any key to close this window.
pause >nul
