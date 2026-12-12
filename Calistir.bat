@echo off
chcp 65001 >nul
cd /d "%~dp0"

rem Once PATH'teki pythonw'yu dene (konsol penceresi acilmaz).
where pythonw >nul 2>nul
if not errorlevel 1 (
    start "" pythonw "main.py"
    exit /b
)

rem Anaconda kurulumu (kullanicinin bilgisayari).
if exist "%USERPROFILE%\anaconda3\pythonw.exe" (
    start "" "%USERPROFILE%\anaconda3\pythonw.exe" "main.py"
    exit /b
)

rem Hata olursa konsolda calistir ki mesaj gorunsun.
python "main.py"
pause
