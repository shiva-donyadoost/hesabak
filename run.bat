@echo off
chcp 65001 >nul
title Personal Finance Manager

echo ====================================
echo    Personal Finance Manager
echo ====================================
echo.

cd /d "%~dp0"

set VENV_PYTHON=%~dp0venv\Scripts\python.exe

if not exist "%VENV_PYTHON%" (
    echo [ERROR] Virtual environment not found.
    echo Please run: python -m venv venv
    echo Then: pip install -r requirements.txt
    pause
    exit /b 1
)

"%VENV_PYTHON%" -c "import fastapi" 2>nul
if %errorlevel% neq 0 (
    echo [INFO] Dependencies not installed. Installing...
    "%VENV_PYTHON%" -m pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Installation failed.
        pause
        exit /b 1
    )
)

echo.
echo [OK] Server starting...
echo.
echo    Address: http://localhost:8000
echo.
echo    To stop: Close window or press Ctrl+C
echo.
echo ====================================

timeout /t 2 /nobreak >nul
start http://localhost:8000

"%VENV_PYTHON%" -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

pause
