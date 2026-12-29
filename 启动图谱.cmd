@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "VENV_PY=.venv\Scripts\python.exe"

if exist "%VENV_PY%" goto check
echo Creating .venv for the graph viewer...
where uv >nul 2>&1
if errorlevel 1 goto local
uv venv --no-project --allow-existing --python 3.14 --seed .venv
if not errorlevel 1 goto check
echo Trying local Python instead...

:local
for %%P in ("py -3.14" "py -3" "python") do (
    %%~P -c "import sys, venv; sys.exit(sys.version_info[:2] < (3,12) or sys.version_info[:3] == (3,14,1))" >nul 2>&1
    if not errorlevel 1 (
        %%~P -m venv .venv
        if errorlevel 1 goto failed
        goto check
    )
)
echo Install Python 3.14.0 or uv, then run this file again.
goto failed

:check
"%VENV_PY%" -c "import sys; sys.exit(sys.prefix == sys.base_prefix)"
if errorlevel 1 (
    echo Invalid .venv. Rename it and run this file again.
    goto failed
)
"%VENV_PY%" -c "import networkx; import sys; sys.exit(networkx.__version__ != '3.7')" >nul 2>&1
if not errorlevel 1 goto start
echo Installing NetworkX 3.7...
where uv >nul 2>&1
if errorlevel 1 goto pip
uv pip install --python "%VENV_PY%" networkx==3.7
if not errorlevel 1 goto start

:pip
"%VENV_PY%" -m pip --version >nul 2>&1
if errorlevel 1 "%VENV_PY%" -m ensurepip --upgrade
"%VENV_PY%" -m pip install networkx==3.7
if errorlevel 1 goto failed

:start
echo http://127.0.0.1:8501/
"%VENV_PY%" -m frontend
if not errorlevel 1 exit /b 0

:failed
echo Graph viewer could not start. See the error above.
pause
exit /b 1
