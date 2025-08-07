@echo off
REM =====================================================
REM  LC MODA FEMININA - INICIALIZADOR PROFISSIONAL
REM  Versao para entrega ao cliente
REM =====================================================

title LC Moda Feminina

REM Ir para o diretorio do sistema
cd /d "%~dp0"

REM Verificar se Python existe
where python >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo ❌ Python nao encontrado!
    echo.
    echo Para usar este sistema, instale Python de: https://python.org
    echo IMPORTANTE: Marque "Add Python to PATH" durante a instalacao
    echo.
    pause
    exit /b 1
)

REM Instalar dependencias se necessario
if not exist "src\database\app.db" (
    echo 📦 Preparando sistema pela primeira vez...
    pip install -r requirements.txt > nul 2>&1
    echo 🗃️ Configurando banco de dados...
    python config_completo.py > nul 2>&1
)

REM Limpar tela e mostrar interface profissional
cls
echo.
echo  ╔════════════════════════════════════════════════╗
echo  ║            LC MODA FEMININA                    ║
echo  ║         Sistema de Gestao Comercial            ║
echo  ╠════════════════════════════════════════════════╣
echo  ║                                                ║
echo  ║  🚀 Sistema iniciando automaticamente...        ║
echo  ║  🌐 Navegador abrirá sozinho em 3 segundos      ║
echo  ║                                                ║
echo  ║  👤 Usuario: layane                            ║
echo  ║  🔑 Senha: 2024                                ║
echo  ║                                                ║
echo  ║  ✅ TUDO AUTOMÁTICO - SÓ AGUARDE!               ║
echo  ║  ⚠️  Não feche esta janela durante o uso        ║
echo  ║                                                ║
echo  ╚════════════════════════════════════════════════╝
echo.

REM Aguardar 3 segundos para o sistema carregar
timeout /t 3 /nobreak > nul

REM Abrir navegador
start http://localhost:5000

REM Iniciar servidor
python start.py

REM Quando sair do servidor
echo.
echo  ╔════════════════════════════════════════════════╗
echo  ║              SISTEMA ENCERRADO                 ║
echo  ║                                                ║
echo  ║  Para usar novamente, execute este arquivo.    ║
echo  ╚════════════════════════════════════════════════╝
echo.
pause
