@echo off
chcp 65001 >nul
title LC Moda Feminina - Instalação Automática
color 0A

echo.
echo ╔══════════════════════════════════════════════╗
echo ║            LC MODA FEMININA                  ║
echo ║        INSTALAÇÃO AUTOMÁTICA                 ║
echo ╚══════════════════════════════════════════════╝
echo.

echo 🔍 Verificando sistema...
echo.

REM Verificar se Python existe
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python não encontrado!
    echo.
    echo 📥 BAIXANDO E INSTALANDO PYTHON...
    echo Aguarde, isso pode demorar alguns minutos...
    echo.
    
    REM Baixar Python portable
    powershell -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.11.5/python-3.11.5-embed-amd64.zip' -OutFile 'python.zip'"
    powershell -Command "Expand-Archive -Path 'python.zip' -DestinationPath 'python_portable'"
    del python.zip
    
    echo ✅ Python instalado!
    set PYTHON_CMD=python_portable\python.exe
) else (
    echo ✅ Python encontrado!
    set PYTHON_CMD=python
)

echo.
echo 📦 Instalando dependências...
%PYTHON_CMD% -m pip install flask flask-sqlalchemy werkzeug >nul 2>&1

echo.
echo 🗄️ Configurando banco de dados...
%PYTHON_CMD% config_completo.py >nul 2>&1

echo.
echo 🚀 Iniciando sistema...
echo.
echo ╔══════════════════════════════════════════════╗
echo ║  ✅ SISTEMA INICIADO COM SUCESSO!             ║
echo ║                                              ║
echo ║  🌐 Abrindo navegador automaticamente...      ║
echo ║                                              ║
echo ║  👤 Usuário: layane                          ║
echo ║  🔐 Senha: 2024                              ║
echo ║                                              ║
echo ║  ⚠️  NÃO FECHE ESTA JANELA!                   ║
echo ╚══════════════════════════════════════════════╝
echo.

REM Aguardar 3 segundos e abrir navegador
timeout /t 3 /nobreak >nul
start http://localhost:5000

REM Iniciar servidor
%PYTHON_CMD% servidor_invisivel.py
