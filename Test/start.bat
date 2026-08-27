@echo off
setlocal
cd /d "%~dp0server"

echo ============================================
echo   SBAgent - Asistente del Segundo Cerebro
echo ============================================
echo.

REM ¿Falta la clave? (solo la línea de la clave, no los comentarios)
findstr /C:"ANTHROPIC_API_KEY=PEGA-AQUI-TU-CLAVE" ".env" >nul 2>&1
if %errorlevel%==0 (
  echo [!] Edita Test\server\.env y pon tu ANTHROPIC_API_KEY antes de continuar.
  echo.
  pause
  exit /b 1
)

echo Instalando dependencias (si faltan)...
python -m pip install -q -r requirements.txt
if errorlevel 1 (
  echo [!] Fallo instalando dependencias. Revisa que Python este en el PATH.
  pause
  exit /b 1
)

echo.
echo Arrancando servidor web local en http://127.0.0.1:8787
echo (Cierra esta ventana o pulsa Ctrl+C para parar)
echo.
start "" http://127.0.0.1:8787
python main.py

endlocal
