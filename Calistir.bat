@echo off
chcp 65001 >nul
cd /d "%~dp0"

rem 1) python.org kurulumu: %LOCALAPPDATA%\Python\pythoncore-*\pythonw.exe
set "PYW="
for /d %%D in ("%LOCALAPPDATA%\Python\pythoncore-*") do (
    if exist "%%D\pythonw.exe" set "PYW=%%D\pythonw.exe"
)
if defined PYW goto calistir

rem 2) Anaconda kurulumu
if exist "%USERPROFILE%\anaconda3\pythonw.exe" (
    set "PYW=%USERPROFILE%\anaconda3\pythonw.exe"
    goto calistir
)

rem 3) PATH'teki pythonw (bozuk Windows magaza kisayoluna denk gelebilir)
where pythonw >nul 2>nul
if not errorlevel 1 (
    start "" pythonw "main.py"
    exit /b
)

echo.
echo Python bulunamadi. Lutfen https://www.python.org/downloads/ adresinden kurun
echo ve kurulumda "Add python.exe to PATH" secenegini isaretleyin.
pause
exit /b

:calistir
start "" "%PYW%" "main.py"
