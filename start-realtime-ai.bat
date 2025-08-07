@echo off
echo ========================================
echo    Medora AI - Real-time Integration
echo ========================================
echo.

echo Starting Python AI Backend...
cd ai-backend
start "Medora AI Backend" cmd /k "python main.py"
cd ..

echo.
echo Starting React Frontend...
cd webapp
start "Medora AI Frontend" cmd /k "npm start"
cd ..

echo.
echo Starting Test Page...
start http://localhost:3000
start http://localhost:3000/test-realtime-ai.html

echo.
echo ========================================
echo    Services Starting...
echo ========================================
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
echo Test Page: http://localhost:3000/test-realtime-ai.html
echo WebSocket: ws://localhost:8000/ws
echo.
echo Press any key to exit...
pause > nul 