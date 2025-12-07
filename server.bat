@echo off
REM Wrapper for server.py
setlocal enableextensions

set "SCRIPT_DIR=%~dp0"
set "PY=python"

REM Detect Python
for %%P in (python python3 py) do (
    where %%P >nul 2>&1 && set "PY=%%P" && goto :foundpy
)
echo Python not found in PATH
exit /b 1

:foundpy

set "ARGS="
set "PORT_SET="

:parse_args
if "%~1"=="" goto :run

REM Check if first non-flag arg is numeric (port)
if not defined PORT_SET (
    echo %~1 | findstr /R "^[0-9][0-9]*$" >nul
    if not errorlevel 1 (
        set "ARGS=%ARGS% %~1"
        set "PORT_SET=1"
        shift
        goto :parse_args
    )
)

REM Handle flags
if "%~1"=="-f" (
    set "ARGS=%ARGS% --force-listing"
) else if "%~1"=="--force" (
    set "ARGS=%ARGS% --force-listing"
) else if "%~1"=="--bind-local" (
    set "ARGS=%ARGS% --bind-local"
) else (
    REM It's a directory path
    set "ARGS=%ARGS% --dir "%~1""
)
shift
goto :parse_args

:run
"%PY%" "%SCRIPT_DIR%server.py"%ARGS%

endlocal