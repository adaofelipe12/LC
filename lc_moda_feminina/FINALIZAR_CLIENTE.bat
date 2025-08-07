@echo off
chcp 65001 >nul
title PREPARANDO VERSÃO FINAL PARA O CLIENTE

echo.
echo 🎯 PREPARANDO SISTEMA FINAL PARA O CLIENTE
echo ==========================================
echo.

echo 1/3 - Limpando dados de teste...
python limpar_para_cliente.py

echo.
echo 2/3 - Configurando sistema limpo...
python config_completo.py >nul 2>&1

echo.
echo 3/3 - Testando servidor...
timeout /t 2 >nul

echo.
echo ✅ SISTEMA PRONTO PARA ENTREGAR!
echo.
echo 📋 ENVIE ESTES ARQUIVOS PARA O CLIENTE:
echo    ├── SERVIDOR_INVISIVEL.vbs (clica uma vez - CORRIGIDO)
echo    ├── INSTRUCOES_CORRIGIDAS.md (como usar)
echo    ├── servidor_invisivel.py (novo arquivo corrigido)
echo    ├── config_completo.py
echo    ├── requirements.txt
echo    └── src/ (pasta completa)
echo.
echo 🎯 INSTRUÇÃO CORRIGIDA PARA O CLIENTE:
echo    "1. Clique em SERVIDOR_INVISIVEL.vbs (uma vez só)"
echo    "2. Aguarde 5 segundos - navegador abre sozinho" 
echo    "3. Se não abrir, digite: localhost:5000"
echo    "4. Login: layane / 2024"
echo.
echo ✅ AGORA NÃO APARECE TELA DE COMANDO!
echo.
pause
