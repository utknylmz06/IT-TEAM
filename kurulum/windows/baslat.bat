@echo off
cd /d "%~dp0"
call kur.bat sessiz
if errorlevel 1 exit /b 1
start "" IT-TEAM-AI.exe
