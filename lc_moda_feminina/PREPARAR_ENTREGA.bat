@echo off
chcp 65001 >nul
title PREPARANDO SISTEMA PARA O CLIENTE

echo.
echo 🧹 PREPARANDO SISTEMA PARA ENTREGA
echo ===================================
echo.

echo 1/3 - Limpando dados de teste...
python limpar_para_cliente.py

echo.
echo 2/3 - Configurando sistema limpo...
python config_completo.py >nul 2>&1

echo.
echo 3/3 - Sistema pronto!
echo.
echo ✅ SISTEMA PREPARADO PARA O CLIENTE!
echo.
echo 📋 ARQUIVOS PARA ENVIAR:
echo    - LC_MODA_INVISIVEL.vbs (arquivo principal)
echo    - COMO_USAR.md (instruções)  
echo    - Pasta src/ completa
echo    - requirements.txt
echo    - config_completo.py
echo.
echo 🎯 CLIENTE SÓ PRECISA CLICAR EM: LC_MODA_INVISIVEL.vbs
echo 👤 Login: layane / 2024
echo.
pause
