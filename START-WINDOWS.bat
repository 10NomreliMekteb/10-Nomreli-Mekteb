@echo off
chcp 65001 >nul
cd /d "%~dp0"
title M.Hadi AI - School Assistant

echo.
echo  M.HADI AI - Mekteb komekcisi
 echo ================================

if not exist ".env" (
    echo [INFO] .env fayli yaradilir...
    copy ".env.example" ".env" >nul
    echo.
    echo .env faylini ac ve GROQ_API_KEY setrinde oz API acarini yaz.
    echo Sonra bu fayli yeniden ise sal.
    start notepad ".env"
    pause
    exit /b 0
)

where py >nul 2>nul
if %errorlevel%==0 (
    set PYTHON_CMD=py
) else (
    where python >nul 2>nul
    if %errorlevel%==0 (
        set PYTHON_CMD=python
    ) else (
        echo Python tapilmadi. Python 3.10+ qurasdir.
        pause
        exit /b 1
    )
)

echo [1/2] Kitabxanalar yoxlanilir...
%PYTHON_CMD% -m pip install -r requirements.txt
if errorlevel 1 (
    echo Kitabxanalar yuklenmedi. Interneti yoxla.
    pause
    exit /b 1
)

echo [2/2] Sayt ise dusur...
echo Brauzerde ac: http://127.0.0.1:5000
echo Dayandirmaq ucun bu pencereni bagla.
start "" http://127.0.0.1:5000
%PYTHON_CMD% app.py
pause
