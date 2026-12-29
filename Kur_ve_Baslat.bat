@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Ag Gozlemci - Kurulum ve Baslatma

echo Ag Gozlemci arka plan servisi kuruluyor...
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0sistem\kurulum\windows_kur.ps1"
if errorlevel 1 (
    echo.
    echo [HATA] Kurulum sirasinda bir sorun olustu.
    pause
    exit /b 1
)

echo.
echo Panel tarayicida aciliyor: http://127.0.0.1:8080
timeout /t 2 /nobreak >nul
start "" "http://127.0.0.1:8080"
pause
