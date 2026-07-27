@echo off
setlocal

if "%~1"=="" (
  echo Uso: genpdf.bat documento
  echo.
  echo Requiere:
  echo   documento.md
  echo   documento.layout.json
  echo Genera:
  echo   documento.pdf
  exit /b 1
)

set "BASE=%~1"
set "DIR=%~dp1"
set "NAME=%~n1"

if "%DIR%"=="" set "DIR=.\"

set "MARKDOWN=%DIR%%NAME%.md"
set "LAYOUT=%DIR%%NAME%.layout.json"
set "LEGACY_LAYOUT=%DIR%%NAME%.layaout.json"
set "OUTPUT=%DIR%%NAME%.pdf"
set "SOURCE="

if exist "%DIR%%NAME%.docx" set "SOURCE=%DIR%%NAME%.docx"
if not defined SOURCE if exist "%DIR%%NAME%.pdf" set "SOURCE=%DIR%%NAME%.pdf"
if not defined SOURCE if exist "%DIR%%NAME%.md" set "SOURCE=%DIR%%NAME%.md"

if not exist "%MARKDOWN%" (
  echo ERROR: no existe "%MARKDOWN%"
  exit /b 1
)

if not exist "%LAYOUT%" (
  if exist "%LEGACY_LAYOUT%" (
    set "LAYOUT=%LEGACY_LAYOUT%"
  ) else (
    echo ERROR: no existe "%LAYOUT%"
    exit /b 1
  )
)

if not defined SOURCE (
  echo ERROR: no existe fuente "%DIR%%NAME%.docx", "%DIR%%NAME%.pdf" ni "%DIR%%NAME%.md"
  exit /b 1
)

python "%~dp0genpdf_render.py" --source "%SOURCE%" --layout "%LAYOUT%" --markdown "%MARKDOWN%" --output "%OUTPUT%"
exit /b %ERRORLEVEL%
