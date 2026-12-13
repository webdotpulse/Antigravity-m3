@echo off
setlocal EnableDelayedExpansion

set "SCRIPT_DIR=%~dp0"

if defined AGY_M3_PYTHON (
    "%AGY_M3_PYTHON%" -B "%SCRIPT_DIR%m3_cli.py" %*
    exit /b %ERRORLEVEL%
)

where py >nul 2>nul
if %ERRORLEVEL%==0 (
    py -3 -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
    if %ERRORLEVEL%==0 (
        py -3 -B "%SCRIPT_DIR%m3_cli.py" %*
        exit /b %ERRORLEVEL%
    )
)

for %%P in (python3 python) do (
    where %%P >nul 2>nul
    if !ERRORLEVEL!==0 (
        %%P -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
        if !ERRORLEVEL!==0 (
            %%P -B "%SCRIPT_DIR%m3_cli.py" %*
            exit /b !ERRORLEVEL!
        )
    )
)

echo error: Antigravity M3 requires Python 3.10+ on PATH (or set AGY_M3_PYTHON). 1>&2
exit /b 1
