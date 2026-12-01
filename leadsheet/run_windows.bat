@echo off
REM Starts the KARMA BD Console on this computer. Open http://localhost:8501
cd /d %~dp0
python -m pip install -r requirements.txt
python -m streamlit run app.py
