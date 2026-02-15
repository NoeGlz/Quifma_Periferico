@echo off
chcp 65001 >nul
title QUIFMA - Instalador
mode con: cols=90 lines=32
color 3

:: ==========================
:: CONFIGURACION
:: ==========================
set PYTHON_VERSION=3.12.2
set PYTHON_URL=https://www.python.org/ftp/python/%PYTHON_VERSION%/python-%PYTHON_VERSION%-amd64.exe
set PYTHON_INSTALLER=python-installer.exe

:: TU SCRIPT (DRIVER)
set SCRIPT_PY=script.py

:: ==========================
:: INICIO
:: ==========================
:inicio
cls
echo.
echo  ************************************************************
echo  *                                                          *
echo  *   ██████╗ ██╗   ██╗██╗███████╗███╗   ███╗ █████╗         *
echo  *  ██╔═══██╗██║   ██║██║██╔════╝████╗ ████║██╔══██╗        *
echo  *  ██║   ██║██║   ██║██║█████╗  ██╔████╔██║███████║        *
echo  *  ██║▄▄ ██║██║   ██║██║██╔══╝  ██║╚██╔╝██║██╔══██║        *
echo  *  ╚██████╔╝╚██████╔╝██║██║     ██║ ╚═╝ ██║██║  ██║        *
echo  *   ╚══▀▀═╝  ╚═════╝ ╚═╝╚═╝     ╚═╝     ╚═╝╚═╝  ╚═╝        *
echo  *                                                          *
echo  *                PERIFERICO QUIFMA                         *
echo  *                                                          *
echo  ************************************************************
echo.
echo  1) Instalar Driver (script.py)
echo  2) Reparar (reinstalar dependencias y ejecutar)
echo  3) Verificar instalacion
echo  4) Salir
echo.
set /p opcion= Selecciona una opcion: 

if "%opcion%"=="1" goto instalar_driver
if "%opcion%"=="2" goto reparar
if "%opcion%"=="3" goto verificar
if "%opcion%"=="4" exit
goto inicio

:: ==========================
:: VERIFICAR / INSTALAR PYTHON
:: ==========================
:verificar_python
python --version >nul 2>&1
if %errorlevel%==0 exit /b

cls
echo [INFO] Python no detectado. Instalando Python %PYTHON_VERSION% ...
powershell -Command "Invoke-WebRequest -Uri '%PYTHON_URL%' -OutFile '%PYTHON_INSTALLER%'"

if not exist "%PYTHON_INSTALLER%" (
    echo [ERROR] No se pudo descargar Python.
    pause
    exit /b 1
)

"%PYTHON_INSTALLER%" /quiet InstallAllUsers=1 PrependPath=1 Include_test=0
timeout /t 10 >nul

python --version >nul 2>&1
if not %errorlevel%==0 (
    echo [ERROR] Python no se instalo correctamente.
    pause
    exit /b 1
)

exit /b

:: ==========================
:: INSTALAR DEPENDENCIAS
:: ==========================
:instalar_deps
echo [INFO] Instalando dependencias...
python -m pip install --upgrade pip
python -m pip install fastapi uvicorn pyserial pynput
exit /b

:: ==========================
:: OPCION 1 - INSTALAR DRIVER
:: ==========================
:instalar_driver
call :verificar_python
call :instalar_deps

cls
echo [OK] Ejecutando driver (script.py)...
python "%SCRIPT_PY%"
pause
goto inicio

:: ==========================
:: OPCION 2 - REPARAR
:: ==========================
:reparar
call :verificar_python
call :instalar_deps

cls
echo [OK] Reparacion completada. Ejecutando driver...
python "%SCRIPT_PY%"
pause
goto inicio

:: ==========================
:: OPCION 3 - VERIFICAR
:: ==========================
:verificar
call :verificar_python

cls
echo ===== ESTADO DEL SISTEMA =====
echo.
python --version
echo.
echo ===== LIBRERIAS INSTALADAS =====
python -m pip show fastapi
python -m pip show pyserial
python -m pip show pynput
pause
goto inicio
