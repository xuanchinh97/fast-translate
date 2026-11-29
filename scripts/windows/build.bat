@echo off
setlocal
cd /d "%~dp0..\.."

echo ========================================================
echo        FastTranslate - Dong goi ung dung Windows (.exe)
echo ========================================================
echo.

if not exist ".venv\Scripts\pyinstaller.exe" (
    echo PyInstaller chua co trong .venv, dang cai dat...
    ".venv\Scripts\python.exe" -m pip install -e ".[build]"
    if %ERRORLEVEL% NEQ 0 exit /b %ERRORLEVEL%
)

echo [1/2] Dang build file FastTranslate.exe bang PyInstaller...
".venv\Scripts\pyinstaller.exe" packaging\fast_translate.spec --clean --noconfirm

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERROR] Build that bai voi ma loi %ERRORLEVEL%!
    exit /b %ERRORLEVEL%
)

echo.
echo [2/2] Build thanh cong!
echo File thuc thi: dist\FastTranslate.exe
echo.
echo ========================================================
endlocal
