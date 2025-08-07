@echo off
chcp 65001 >nul
title RESTAURAR SISTEMA LC MODA FEMININA
color 0A

echo.
echo 🔧 RESTAURANDO SISTEMA LC MODA FEMININA
echo =====================================
echo.
echo ⚠️ Este script vai restaurar o sistema exatamente como estava funcionando
echo.
pause

echo.
echo 📦 1/4 - Instalando dependências Python...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ❌ Erro na instalação das dependências
    pause
    exit /b 1
)

echo.
echo 🗄️ 2/4 - Configurando banco de dados...
python config_completo.py
if %errorlevel% neq 0 (
    echo ❌ Erro na configuração do banco
    pause
    exit /b 1
)

echo.
echo 🧪 3/4 - Testando sistema...
python teste_sistema.py
if %errorlevel% neq 0 (
    echo ❌ Sistema com problemas
    pause
    exit /b 1
)

echo.
echo 🚀 4/4 - Iniciando sistema...
echo.
echo ✅ SISTEMA RESTAURADO COM SUCESSO!
echo.
echo 📋 DADOS DE ACESSO:
echo 👤 Usuário: layane
echo 🔐 Senha: 2024
echo 🌐 Acesso: http://localhost:5000
echo.
echo 🚀 Iniciando servidor...
python start.py
