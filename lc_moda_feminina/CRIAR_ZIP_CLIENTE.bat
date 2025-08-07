@echo off
chcp 65001 >nul
title CRIANDO ZIP PARA O CLIENTE

echo.
echo 📦 CRIANDO ZIP DO SISTEMA LC MODA FEMININA
echo ==========================================
echo.

echo 🧹 Preparando sistema para o cliente...
python limpar_para_cliente.py

echo.
echo ⚙️ Configurando sistema limpo...
python config_completo.py >nul 2>&1

echo.
echo 📁 Criando pasta para o cliente...
if exist "LC_MODA_FEMININA_CLIENTE" rmdir /s /q "LC_MODA_FEMININA_CLIENTE"
mkdir "LC_MODA_FEMININA_CLIENTE"

echo.
echo 📋 Copiando arquivos essenciais...

REM Copiar arquivos principais
copy "SERVIDOR_INVISIVEL.vbs" "LC_MODA_FEMININA_CLIENTE\"
copy "INSTRUCOES_CORRIGIDAS.md" "LC_MODA_FEMININA_CLIENTE\"
copy "servidor_invisivel.py" "LC_MODA_FEMININA_CLIENTE\"
copy "config_completo.py" "LC_MODA_FEMININA_CLIENTE\"
copy "requirements.txt" "LC_MODA_FEMININA_CLIENTE\"

REM Copiar pasta src completa
xcopy "src" "LC_MODA_FEMININA_CLIENTE\src" /E /I /Q

echo.
echo 📦 Criando arquivo ZIP...
powershell Compress-Archive -Path "LC_MODA_FEMININA_CLIENTE\*" -DestinationPath "LC_MODA_FEMININA_CLIENTE.zip" -Force

echo.
echo ✅ ZIP CRIADO COM SUCESSO!
echo.
echo 📁 Arquivo criado: LC_MODA_FEMININA_CLIENTE.zip
echo 📋 Envie este ZIP para o cliente
echo.
echo 🎯 INSTRUÇÕES PARA O CLIENTE:
echo    1. Descompacte o ZIP em qualquer pasta
echo    2. Clique em SERVIDOR_INVISIVEL.vbs
echo    3. Aguarde navegador abrir
echo    4. Login: layane / 2024
echo.
echo 🎉 PRONTO PARA ENTREGAR!
echo.
pause
