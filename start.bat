@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Dang khoi dong may chu tai http://localhost:8000 ...
echo Nhan Ctrl+C trong cua so nay de tat.
start "" "http://localhost:8000"
py -m http.server 8000
