@echo off
rem Sets PY (and PYW when pythonw.exe sits next to it) by calling find_python.ps1.
rem Call this from the launchers:  call "%~dp0tools\find_python.bat"
rem Uses a temp file because cmd cannot capture PowerShell output reliably in GBK.
set "PY="
set "PYW="
set "TMPF=%TEMP%\canvas_py_%RANDOM%%RANDOM%.txt"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0find_python.ps1" -Out "%TMPF%" >nul 2>nul
if exist "%TMPF%" set /p PY=<"%TMPF%"
if exist "%TMPF%" del "%TMPF%" >nul 2>nul
if not defined PY exit /b 1
if not exist "%PY%" (
  set "PY="
  exit /b 1
)
for %%d in ("%PY%") do if exist "%%~dpdpythonw.exe" set "PYW=%%~dpdpythonw.exe"
exit /b 0
