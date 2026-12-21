@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHON=%USERPROFILE%\AppData\Local\Programs\Python\Python312\python.exe"
if not exist "%PYTHON%" (
  echo Python 3.12 was not found at "%PYTHON%".
  pause
  exit /b 1
)
echo FreeSail trial 5 - station and boat experiment
echo Saves in "%~dp0saves"
"%PYTHON%" -B -m freesail --saves "%~dp0saves" %*
if errorlevel 1 pause
