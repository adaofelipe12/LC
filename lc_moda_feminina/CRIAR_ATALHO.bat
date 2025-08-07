@echo off
chcp 65001 >nul

echo.
echo 🛍️ CRIANDO ATALHO NA ÁREA DE TRABALHO
echo =====================================
echo.

REM Obter caminho atual
set "CURRENT_PATH=%~dp0"
set "DESKTOP=%USERPROFILE%\Desktop"

REM Criar arquivo .bat na área de trabalho
echo @echo off > "%DESKTOP%\LC Moda Feminina.bat"
echo cd /d "%CURRENT_PATH%" >> "%DESKTOP%\LC Moda Feminina.bat"
echo LC_MODA_FEMININA.bat >> "%DESKTOP%\LC Moda Feminina.bat"

echo ✅ Atalho criado na área de trabalho!
echo.
echo 🎯 SEU CLIENTE AGORA SÓ PRECISA:
echo   1. Clicar duas vezes em "LC Moda Feminina" na área de trabalho
echo   2. Aguardar o navegador abrir automaticamente
echo   3. Fazer login: layane / 2024
echo.
echo 🚀 SISTEMA 100%% AUTOMÁTICO!
echo.
pause
