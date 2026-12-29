@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Ag Gozlemci - Yeniden Baslatma

echo Ag Gozlemci arka plan gorevleri yeniden baslatiliyor...
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0sistem\kurulum\windows_yeniden_baslat.ps1"
if errorlevel 1 (
    echo.
    echo [HATA] Yeniden baslatma sirasinda bir sorun olustu.
    pause
    exit /b 1
)

echo.
echo Panel tarayicida aciliyor: http://127.0.0.1:8080
powershell -NoProfile -Command "Start-Sleep -Milliseconds 1250"
start "" "http://127.0.0.1:8080"
pause
