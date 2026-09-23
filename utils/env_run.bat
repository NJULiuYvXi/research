@echo off
setlocal
rem This file lives in utils\ ; ROOT = repository root (one level up)
set "HERE=%~dp0"
set "ROOT=%HERE%..\"
set "PY=C:\Users\a\.workbuddy\binaries\python\envs\graphlocator\Scripts\python.exe"
if not exist "%PY%" goto :nopy

if exist "%HERE%keys.bat" call "%HERE%keys.bat"

set "PYTHONPATH=%ROOT%src;%PYTHONPATH%"
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
cd /d "%ROOT%src"

"%PY%" %*
endlocal
exit /b %errorlevel%

:nopy
echo [ERROR] venv python not found:
echo         C:\Users\a\.workbuddy\binaries\python\envs\graphlocator\Scripts\python.exe
echo Rebuild it with the instructions in docs\WINDOWS_SETUP.md
exit /b 1
