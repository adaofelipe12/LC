#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Servidor Permanente - Roda em segundo plano sempre
O cliente só acessa localhost:5000 no navegador
"""
import os
import sys
from threading import Thread
import time

def executar_servidor():
    """Executa o servidor Flask"""
    try:
        # Adicionar pasta src ao path
        sys.path.append(os.path.join(os.getcwd(), 'src'))
        
        from main import create_app
        app = create_app()
        
        print("🚀 Servidor iniciado em segundo plano...")
        print("🌐 Acesse: http://localhost:5000")
        print("👤 Login: layane / 2024")
        print("⚠️  Para parar: Ctrl+C")
        
        # Executar servidor sem debug para não mostrar logs
        app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
        
    except Exception as e:
        print(f"❌ Erro no servidor: {e}")

def configurar_primeira_vez():
    """Configura o sistema na primeira execução"""
    db_path = os.path.join("src", "database", "app.db")
    
    if not os.path.exists(db_path):
        print("🔧 Configurando sistema pela primeira vez...")
        
        # Instalar dependências
        os.system("pip install -r requirements.txt >nul 2>&1")
        
        # Configurar banco
        os.system("python config_completo.py >nul 2>&1")
        
        print("✅ Sistema configurado!")

if __name__ == "__main__":
    print("🛍️ LC MODA FEMININA - SERVIDOR PERMANENTE")
    print("=" * 45)
    
    # Configurar primeira vez se necessário
    configurar_primeira_vez()
    
    # Executar servidor
    executar_servidor()
