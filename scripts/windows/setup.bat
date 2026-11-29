@echo off
rem FastTranslate - Windows setup: create .venv and install dependencies
setlocal
cd /d "%~dp0..\.."

if not exist ".venv\Scripts\python.exe" (
    echo ==^> Tao moi truong ao .venv
    py -3 -m venv .venv || python -m venv .venv
)

echo ==^> Cai dat thu vien
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if %ERRORLEVEL% NEQ 0 exit /b %ERRORLEVEL%

echo.
echo Cai dat xong! Chay: scripts\windows\run.bat  (hoac run_debug.bat de xem log)
endlocal
