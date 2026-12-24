@echo off
chcp 65001 >nul
title Red Eye Daemon
cd /d "%~dp0"

echo ============================================
echo    Red Eye Daemon - installation + lancement
echo ============================================
echo.

REM --- 1) On cherche Python (py ou python) ---
set "PY="
where py >nul 2>&1
if not errorlevel 1 set "PY=py"

if not defined PY (
    where python >nul 2>&1
    if not errorlevel 1 set "PY=python"
)

if not defined PY (
    echo [ERREUR] Python n'est pas installe sur ce PC.
    echo Telecharge-le ici : https://www.python.org/downloads/
    echo Pense a cocher "Add Python to PATH" pendant l'installation,
    echo puis relance ce fichier.
    echo.
    pause
    exit /b 1
)

REM --- 2) On installe les modules (numpy, pillow, keyboard) ---
REM     (seulement s'il en manque un : le lancement est bien plus rapide)
echo [1/2] Verification des modules...
%PY% -c "import numpy, keyboard, PIL.ImageTk" >nul 2>&1
if errorlevel 1 %PY% -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo [ERREUR] L'installation des modules a echoue.
    pause
    exit /b 1
)

REM --- 3) On lance le programme ---
echo.
echo [2/2] Lancement... (tape "stop" pour arreter)
%PY% eye_daemon.py %*

pause
