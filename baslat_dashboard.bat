@echo off
cd /d "%~dp0"
echo ============================================================
echo   Proje 12: Buyuk Olcekli Is Ilanlari ve Beceri Analizi
echo   Streamlit Web Dashboard Baslatiliyor...
echo ============================================================
call .venv\Scripts\streamlit.exe run app.py --server.port 8501 --browser.gatherUsageStats false
pause
