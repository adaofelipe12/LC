@echo off
REM Servidor invisível que roda em segundo plano
cd /d "%~dp0"

REM Verificar primeira execução
if not exist "src\database\app.db" (
    pip install -r requirements.txt >nul 2>&1
    python config_completo.py >nul 2>&1
)

REM Executar servidor invisível
pythonw servidor_permanente.py
