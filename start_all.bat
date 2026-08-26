@echo off
title IR Coursework - Launcher
echo ========================================================
echo Starting ST7071CEM Information Retrieval Coursework Stack
echo ========================================================

:: 1. Start Task 1 Backend (Port 5002)
echo Starting Task 1 Backend (Search Engine)...
start "Task 1 Backend (Port 5002)" cmd /k "cd /d "%~dp0task1_vertical_search_engine\backend" && ..\..\venv\Scripts\activate.bat && python app.py"

:: 2. Start Task 2 Backend (Port 5003)
echo Starting Task 2 Backend (Document Clustering)...
start "Task 2 Backend (Port 5003)" cmd /k "cd /d "%~dp0task2_document_clustering\backend" && ..\..\venv\Scripts\activate.bat && python app.py"

:: 3. Start Frontend (Port 5173)
echo Starting React Frontend...
start "Frontend (Port 5173)" cmd /k "cd /d "%~dp0frontend" && npm run dev"

echo.
echo All services launched!
echo - Frontend: http://localhost:5173
echo - Task 1 API: http://localhost:5002
echo - Task 2 API: http://localhost:5003
echo ========================================================
pause
