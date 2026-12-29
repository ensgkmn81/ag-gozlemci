@echo off
chcp 65001 >nul
cd /d "%~dp0"
title Ag Gozlemci - Kaldirma

echo Ag Gozlemci arka plan gorevleri durduruluyor ve kaldiriliyor...
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0sistem\kurulum\windows_kaldir.ps1"
echo.
echo Tamamlandi. (Veritabani dosyalari silinmedi.)
pause
