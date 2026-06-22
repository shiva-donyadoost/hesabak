@echo off
chcp 65001 >nul
title مدیریت مالی شخصی

echo ====================================
echo    مدیریت مالی شخصی
echo    Personal Finance Manager
echo ====================================
echo.

:: Set working directory to script location
cd /d "%~dp0"

:: Activate virtual environment
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
) else (
    echo [خطا] محیط مجازی یافت نشد.
    echo لطفا ابتدا: python -m venv venv
    echo سپس: pip install -r requirements.txt
    pause
    exit /b 1
)

:: Check dependencies
python -c "import fastapi" 2>nul
if %errorlevel% neq 0 (
    echo [خطا] وابستگی‌ها نصب نشده‌اند.
    echo در حال نصب...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [خطا] نصب با مشکل مواجه شد.
        pause
        exit /b 1
    )
)

echo.
echo [✓] سرور در حال اجرا...
echo.
echo    آدرس: http://localhost:8000
echo.
echo    برای توقف: پنجره را ببندید یا Ctrl+C بزنید
echo.
echo ====================================

:: Open browser after a short delay
timeout /t 2 /nobreak >nul
start http://localhost:8000

:: Start server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

pause
