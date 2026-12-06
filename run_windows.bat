@echo off
setlocal
title KernelFT
pushd "%~dp0"

where py >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python 3.11 or newer is required.
    echo Install it from https://www.python.org/downloads/windows/ and enable "Add Python to PATH".
    pause
    exit /b 1
)

set "VENV=.venv-windows"
if not exist "%VENV%\Scripts\python.exe" (
    echo [INFO] Creating the Windows environment...
    py -3 -m venv "%VENV%"
    if errorlevel 1 (
        echo [ERROR] Could not create the virtual environment.
        pause
        exit /b 1
    )
)

echo [INFO] Checking dependencies...
"%VENV%\Scripts\python.exe" -m pip install -e ".[ai]"
if errorlevel 1 (
    echo [ERROR] Dependency installation failed.
    pause
    exit /b 1
)

echo [OK] Starting KernelFT...
"%VENV%\Scripts\python.exe" app.py
if errorlevel 1 (
    echo.
    echo [ERROR] KernelFT closed with an error.
    pause
)
popd
endlocal
