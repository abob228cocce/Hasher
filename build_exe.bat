@echo off
cd /d "%~dp0"
py -3 -m pip install -r requirements.txt pyinstaller
if errorlevel 1 (
  echo Dependency installation failed.
  pause
  exit /b 1
)
py -3 -m PyInstaller --noconfirm --clean --onefile --windowed --name Hasher main.py
if errorlevel 1 (
  echo Build failed.
  pause
  exit /b 1
)
echo.
echo EXE created at: %CD%\dist\Hasher.exe
pause
