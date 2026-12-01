@echo off
REM Starts the console AND a free public https link (no domain needed) using Cloudflare's quick tunnel.
REM Needs cloudflared: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/
REM The link changes each time. Set APP_PASSWORD first (see .streamlit\secrets.toml.example).
cd /d %~dp0
python -m pip install -r requirements.txt
start "console" python -m streamlit run app.py --server.port 8501
timeout /t 6 >nul
cloudflared tunnel --url http://localhost:8501
