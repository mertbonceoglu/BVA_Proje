@echo off
cd /d "%~dp0"
echo ============================================================
echo   Proje 12: Buyuk Olcekli Is Ilanlari ve Beceri Analizi
echo   Streamlit Web Dashboard Baslatiliyor...
echo ============================================================

if exist ".venv\Scripts\streamlit.exe" goto RUN_APP

echo [1/3] Sanal ortam (.venv) bulunamadi. Ilk kurulum baslatiliyor...
set "PY_CMD="
where python >nul 2>nul
if not errorlevel 1 (
    set "PY_CMD=python"
    goto FOUND_PYTHON
)
where py >nul 2>nul
if not errorlevel 1 (
    set "PY_CMD=py -3"
    goto FOUND_PYTHON
)

echo [HATA] Python 3.10+ bulunamadi. Lutfen https://www.python.org adresinden Python kurun.
pause
exit /b 1

:FOUND_PYTHON
echo [2/3] Sanal ortam olusturuluyor...
%PY_CMD% -m venv .venv
if errorlevel 1 (
    echo [HATA] .venv olusturulamadi!
    pause
    exit /b 1
)
echo [3/3] Gerekli kutuphaneler yukleniyor (requirements.txt)...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 (
    echo [HATA] Kutuphaneler yuklenemedi!
    pause
    exit /b 1
)

:RUN_APP
call .venv\Scripts\streamlit.exe run app.py --server.port 8501 --browser.gatherUsageStats false
pause
