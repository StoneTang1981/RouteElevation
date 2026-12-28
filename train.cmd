@echo off
setlocal
set "ROOT=%~dp0"
set "PY=%ROOT%tools\python\python.exe"
if exist "%PY%" goto local
python -I -B -c "import pip,sys,struct;sys.exit(0 if (3,12) <= sys.version_info[:2] <= (3,14) and sys.version_info[:3] != (3,14,1) and struct.calcsize('P') == 8 else 1)" >nul 2>&1
if errorlevel 1 goto install
python -I -S -B -u -X utf8 "%ROOT%research\start.py" %*
exit /b %errorlevel%
:install
powershell.exe -NoProfile -NonInteractive -ExecutionPolicy RemoteSigned -File "%ROOT%research\bootstrap\python.ps1"
if errorlevel 1 exit /b 1
:local
"%PY%" -I -S -B -u -X utf8 "%ROOT%research\start.py" %*
exit /b %errorlevel%
