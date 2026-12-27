@echo off
cd /d "%~dp0"
if not exist venv\Scripts\python.exe python -m venv venv || goto :fail
venv\Scripts\python -m pip install -r requirements.txt || goto :fail
venv\Scripts\python -m PyInstaller --noconfirm --clean --windowed --name APKAnalyzer --icon assets\QNIC.ico --add-data "assets;assets" --collect-data androguard --exclude-module androguard.pentest --collect-all reportlab app.py || goto :fail
set "ISCC="
for %%P in ("%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" "%ProgramFiles%\Inno Setup 6\ISCC.exe" "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" "%ProgramFiles%\Inno Setup 7\ISCC.exe" "%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe" "%LOCALAPPDATA%\Programs\Inno Setup 7\ISCC.exe") do if exist %%P set "ISCC=%%~P"
if not defined ISCC goto :noinno
"%ISCC%" setup.iss || goto :fail
echo.
echo Setup ban gaya: Output\QNIC_APK_Analyzer_Setup_1.37.1.exe
explorer Output
pause
exit /b 0
:noinno
echo Inno Setup nahi mila. Install karo, ya setup.iss ko khud kholkar F9 dabao.
pause
exit /b 1
:fail
echo Build fail ho gaya. Upar ka error dekho.
pause
exit /b 1
