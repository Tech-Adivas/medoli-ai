@echo off
REM Activate the virtual environment
call venv\Scripts\activate

REM Install dependencies (optional, comment out if not needed every time)
pip install --upgrade pip
pip install -r requirements.txt
pip install "uvicorn[standard]" websockets wsproto

REM Start the FastAPI backend server
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload 