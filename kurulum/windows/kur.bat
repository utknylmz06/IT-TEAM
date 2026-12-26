@echo off
setlocal
cd /d "%~dp0"
set "URL=https://github.com/utknylmz06/IT-TEAM/releases/download/v1.0.0/itteam-q4.gguf"
call :bul
if defined OLLAMA goto :sunucu
set "MSG=Disk yeri az. En az 5 GB bos yer acin."
powershell -NoProfile -Command "if((Get-PSDrive $env:SystemDrive[0]).Free -lt 5GB){exit 1}"
if errorlevel 1 goto :hata
set "MSG=Ollama indirilemedi. Interneti kontrol edin."
curl -fL --retry 3 --retry-delay 5 -o "%TEMP%\OllamaSetup.exe" https://ollama.com/download/OllamaSetup.exe
if errorlevel 1 goto :hata
"%TEMP%\OllamaSetup.exe" /SILENT
set "MSG=Ollama kurulamadi."
call :bul
if not defined OLLAMA goto :hata
:sunucu
set "MSG=Ollama baslatilamadi."
curl -s http://localhost:11434 >nul && goto :model
start "" /min "%OLLAMA%" serve
timeout /t 10 >nul
curl -s http://localhost:11434 >nul || goto :hata
:model
"%OLLAMA%" show itteam-q4 >nul 2>&1 && goto :tamam
if exist itteam-q4.gguf goto :olustur
set "MSG=Model indirilemedi. Interneti kontrol edin."
curl -fL --retry 3 -C - -o itteam-q4.part "%URL%"
if errorlevel 1 goto :hata
ren itteam-q4.part itteam-q4.gguf
:olustur
set "MSG=Model hazirlanamadi."
"%OLLAMA%" create itteam-q4 -f Modelfile >>hata.log 2>&1
if errorlevel 1 goto :hata
:tamam
if "%1"=="sessiz" exit /b 0
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\IT TEAM AI.lnk');$s.TargetPath='%~dp0baslat.bat';$s.WorkingDirectory='%~dp0';$s.Save()"
echo Kurulum tamam. Masaustundeki IT TEAM AI kisayolunu kullanin.
pause
exit /b 0
:hata
echo %MSG%
echo %date% %time% %MSG%>>hata.log
echo Sorun devam ederse hata.log dosyasini gelistiriciye gonderin.
pause
exit /b 1
:bul
set "OLLAMA=%LOCALAPPDATA%\Programs\Ollama\ollama.exe"
if exist "%OLLAMA%" exit /b 0
set "OLLAMA="
for /f "delims=" %%i in ('where ollama 2^>nul') do set "OLLAMA=%%i"
exit /b 0
