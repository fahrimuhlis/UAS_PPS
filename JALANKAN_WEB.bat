@echo off
title Content Hub - Local Server
cd /d "%~dp0uas_sdi_auth_app"
echo ====================================================
echo   Menjalankan Content Hub di http://localhost:3000
echo   Biarkan jendela ini tetap terbuka saat digunakan.
echo   Tekan Ctrl+C untuk menghentikan server.
echo ====================================================
echo.
start "" http://localhost:3000
node src/server.js
pause
