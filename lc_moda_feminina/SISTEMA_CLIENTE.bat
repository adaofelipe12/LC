@echo off
REM =====================================================
REM  SISTEMA INVISÍVEL - SEM TELAS DE COMANDO
REM =====================================================

REM Ir para o diretório do sistema
cd /d "%~dp0"

REM Verificar se é primeira execução
if not exist "src\database\app.db" (
    REM Instalar dependências silenciosamente
    pip install -r requirements.txt >nul 2>&1
    
    REM Configurar sistema silenciosamente  
    python config_completo.py >nul 2>&1
)

REM Abrir navegador PRIMEIRO
start http://localhost:5000

REM Iniciar servidor INVISÍVEL (sem mostrar tela)
python start.py >nul 2>&1
