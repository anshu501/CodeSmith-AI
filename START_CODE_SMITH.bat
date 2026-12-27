@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher 'py' was not found. Install Python 3.10+ and try again.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  py -3 -m venv .venv
  if errorlevel 1 goto :failed
)
echo Installing or checking dependencies...
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :failed
echo.
echo Make sure the Ollama application is running.
echo Dashboard: http://127.0.0.1:8000/dashboard
echo API docs:  http://127.0.0.1:8000/docs
echo Press Ctrl+C to stop CodeSmith AI.
echo.
".venv\Scripts\python.exe" -m uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
if errorlevel 1 goto :failed
exit /b 0
:failed
echo.
echo Startup failed. Read the error above, check Python/Git/Ollama, and try again.
pause
exit /b 1
