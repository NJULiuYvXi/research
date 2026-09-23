@echo off
setlocal
set "ROOT=%~dp0"
set "PY=C:\Users\a\.workbuddy\binaries\python\envs\graphlocator\Scripts\python.exe"
if not exist "%PY%" goto :nopy

if exist "%ROOT%keys.bat" call "%ROOT%keys.bat"

set "PYTHONPATH=%ROOT%code;%PYTHONPATH%"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
cd /d "%ROOT%code"

"%PY%" %*
endlocal
exit /b %errorlevel%

:nopy
echo [ERROR] venv python not found:
echo         C:\Users\a\.workbuddy\binaries\python\envs\graphlocator\Scripts\python.exe
echo Rebuild it with the instructions in WINDOWS_SETUP.md
exit /b 1
