@echo off
chcp 65001 >nul
title LC Moda Feminina - Configuração Rápida

echo.
echo 🔧 LC MODA FEMININA - CONFIGURAÇÃO RÁPIDA
echo ==========================================
echo.

echo 📦 Instalando dependências...
pip install -r requirements.txt

echo.
echo 🗄️ Configurando banco de dados...
python configurar_sistema.py

echo.
echo ✅ Configuração concluída!
echo 🚀 Agora execute: LC_MODA_FEMININA.bat
echo.
pause
