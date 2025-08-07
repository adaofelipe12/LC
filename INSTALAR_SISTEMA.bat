@echo off
title LC Moda Feminina - Instalador
color 0A

echo.
echo  ===============================================
echo  ^|          LC MODA FEMININA                 ^|
echo  ^|           INSTALADOR AUTOMATICO           ^|
echo  ^|                                           ^|
echo  ^|   Este instalador preparara o sistema     ^|
echo  ^|   para funcionar automaticamente          ^|
echo  ===============================================
echo.

REM Verificar se Python esta instalado
echo 🔍 Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python nao encontrado!
    echo.
    echo 📥 INSTRUCOES PARA INSTALAR PYTHON:
    echo 1. Va para: https://python.org/downloads
    echo 2. Baixe a versao mais recente
    echo 3. Durante a instalacao, MARQUE "Add Python to PATH"
    echo 4. Execute este instalador novamente
    echo.
    pause
    exit /b 1
) else (
    echo ✅ Python encontrado!
)

REM Navegar para o diretorio do sistema
cd /d "%~dp0"

REM Instalar dependencias
echo.
echo 📦 Instalando dependencias do sistema...
pip install -r requirements.txt
if errorlevel 1 (
    echo ❌ Erro ao instalar dependencias!
    echo Verifique sua conexao com a internet e tente novamente.
    pause
    exit /b 1
) else (
    echo ✅ Dependencias instaladas com sucesso!
)

REM Configurar banco de dados
echo.
echo 🗃️ Configurando banco de dados...
python setup_database.py
if errorlevel 1 (
    echo ❌ Erro ao configurar banco de dados!
    pause
    exit /b 1
) else (
    echo ✅ Banco de dados configurado!
)

REM Configurar usuario
echo.
echo 👤 Configurando usuario administrador...
python atualizar_usuario_direto.py
if errorlevel 1 (
    echo ⚠️  Aviso: Erro ao configurar usuario (pode ser normal se ja existe)
) else (
    echo ✅ Usuario configurado!
)

REM Criar atalho na area de trabalho
echo.
echo 🔗 Criando atalho na area de trabalho...

set "atalho=%USERPROFILE%\Desktop\LC Moda Feminina.lnk"
set "destino=%~dp0INICIAR_LC_MODA_FEMININA.bat"

powershell -Command "^
$WshShell = New-Object -comObject WScript.Shell; ^
$Shortcut = $WshShell.CreateShortcut('%atalho%'); ^
$Shortcut.TargetPath = '%destino%'; ^
$Shortcut.WorkingDirectory = '%~dp0'; ^
$Shortcut.Description = 'LC Moda Feminina - Sistema de Gestao'; ^
$Shortcut.Save()"

if exist "%atalho%" (
    echo ✅ Atalho criado na area de trabalho!
) else (
    echo ⚠️  Nao foi possivel criar o atalho automaticamente.
)

REM Teste final
echo.
echo 🧪 Testando o sistema...
timeout /t 2 /nobreak >nul

python -c "import flask; print('✅ Flask OK')" 2>nul
python -c "import sqlite3; print('✅ SQLite OK')" 2>nul

echo.
echo  ===============================================
echo  ^|            INSTALACAO CONCLUIDA!          ^|
echo  ===============================================
echo.
echo ✅ O sistema esta pronto para uso!
echo.
echo 🚀 COMO USAR:
echo    1. Clique duas vezes no atalho "LC Moda Feminina" na area de trabalho
echo    OU
echo    2. Execute o arquivo "INICIAR_LC_MODA_FEMININA.bat"
echo.
echo 👤 CREDENCIAIS:
echo    Usuario: layane
echo    Senha: 2024
echo.
echo 📱 O navegador abrira automaticamente quando iniciar o sistema.
echo.
echo 💡 DICA: Nao feche a janela preta enquanto estiver usando o sistema!
echo.
pause
