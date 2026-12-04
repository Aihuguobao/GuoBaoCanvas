@echo off
rem Double-click to open the canvas (no console window).
rem All real logic lives in tools\launch_canvas.py
rem Pass-through args:  this-file --port 8770   or   set CANVAS_PORT=8770
rem
rem ---- which python ----
rem The canvas does not ship a python. It prefers the interpreter that comes with
rem the ComfyUI package; tools\find_python.bat also accepts a plain python on PATH.
cd /d "%~dp0"

call "%~dp0tools\find_python.bat"
if defined PYW (
  start "" "%PYW%" tools\launch_canvas.py %*
  exit /b 0
)
if defined PY (
  start "" "%PY%" tools\launch_canvas.py %*
  exit /b 0
)

echo Python not found.
echo Run the dependency installer first: it can use the Python inside ComfyUI
echo or install one for you.
echo This window closes in 20 seconds.
timeout /t 20 >nul
exit /b 1
