@echo off
setlocal
set "VCVARS=C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
if not exist "%VCVARS%" goto :novc
call "%VCVARS%" -vcvars_ver=14.29 >nul
if errorlevel 1 goto :failvc
set "DISTUTILS_USE_SDK=1"
set "MSSdk=1"
set "PY=C:\Users\a\.workbuddy\binaries\python\envs\graphlocator\Scripts\python.exe"
"%PY%" -m pip install --no-build-isolation "tree_sitter==0.20.4"
if errorlevel 1 goto :failpip
echo [OK] tree_sitter installed.
"%PY%" -c "import tree_sitter, sys; print('tree_sitter OK, python', sys.version.split()[0])"
endlocal
exit /b 0

:novc
echo [ERROR] vcvars64.bat not found.
exit /b 1

:failvc
echo [ERROR] vcvars64 initialization failed.
exit /b 1

:failpip
echo [ERROR] tree_sitter install failed.
exit /b 1
