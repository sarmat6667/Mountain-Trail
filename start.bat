@echo off
cd /d "%~dp0"
set "RUDZYNG_API=http://127.0.0.1:9001/api"
set "PORT=5000"
set "PY=py -3"
where py >nul 2>nul || set "PY=python"
%PY% -m pip install -r requirements.txt
if errorlevel 1 (
    pause
    exit /b 1
)
start "Rudzyng test" %PY% testAPIserver.py
start "Mountain Trail" %PY% server.py
timeout /t 3 /nobreak >nul
start "" http://127.0.0.1:9001/
