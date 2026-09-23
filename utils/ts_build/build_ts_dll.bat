@echo off
setlocal
set "VSLANG=1033"
set "VCVARS=C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
if not exist "%VCVARS%" goto :novc
call "%VCVARS%" -vcvars_ver=14.29 >nul
if errorlevel 1 goto :failvc
cd /d "%~dp0"
if not exist "obj" mkdir "obj"

echo [1/4] compiling tree-sitter-python parser.c ...
cl /nologo /c /O2 /MT /std:c11 tree-sitter-python\src\parser.c /Fo:obj\py_parser.obj
if errorlevel 1 goto :failbuild

echo [2/4] compiling tree-sitter-python scanner.c ...
cl /nologo /c /O2 /MT /std:c11 tree-sitter-python\src\scanner.c /Fo:obj\py_scanner.obj
if errorlevel 1 goto :failbuild

echo [3/4] compiling tree-sitter-java parser.c ...
cl /nologo /c /O2 /MT /std:c11 tree-sitter-java\src\parser.c /Fo:obj\java_parser.obj
if errorlevel 1 goto :failbuild

echo [4/4] linking languages-win-x86_64.dll ...
link /nologo /DLL /OUT:languages-win-x86_64.dll /DEF:exports.def obj\py_parser.obj obj\py_scanner.obj obj\java_parser.obj
if errorlevel 1 goto :failbuild

echo [OK] Built languages-win-x86_64.dll
dir /b "%~dp0languages-win-x86_64.dll"
endlocal
exit /b 0

:novc
echo [ERROR] vcvars64.bat not found.
exit /b 1

:failvc
echo [ERROR] vcvars64 initialization failed.
exit /b 1

:failbuild
echo [ERROR] Build failed.
exit /b 1
