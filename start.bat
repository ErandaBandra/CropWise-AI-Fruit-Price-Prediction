@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul || (echo Python launcher missing. Install Python 3.12 x64.& pause & exit /b 1)
where npm >nul 2>nul || (echo Node.js LTS/npm missing. Install from https://nodejs.org/& pause & exit /b 1)
if not exist "backend\.venv\Scripts\python.exe" (
  py -3.12 -m venv backend\.venv
  if errorlevel 1 (echo Python 3.12 not found. Install it first.& pause & exit /b 1)
)
if not exist "backend\.venv\Scripts\uvicorn.exe" (
  backend\.venv\Scripts\python.exe -m pip install --upgrade pip
  backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
  if errorlevel 1 (echo Backend install failed.& pause & exit /b 1)
)
if not exist "frontend\node_modules" (
  cd frontend
  call npm install
  if errorlevel 1 (echo Frontend install failed.& pause & exit /b 1)
  cd ..
)
if not exist "backend\.env" copy "backend\.env.example" "backend\.env" >nul
if not exist "frontend\.env" copy "frontend\.env.example" "frontend\.env" >nul
start "Crop Market Backend" cmd /k "cd /d ""%~dp0backend"" && .venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001"
timeout /t 3 /nobreak >nul
start "Crop Market Frontend" cmd /k "cd /d ""%~dp0frontend"" && npm run dev"
timeout /t 3 /nobreak >nul
start "" "http://localhost:5173"
echo Frontend http://localhost:5173 ^| Backend http://127.0.0.1:8001/docs
echo Keep both terminal windows open. Close them to stop services.
pause
