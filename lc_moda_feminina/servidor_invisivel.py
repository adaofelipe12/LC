#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Servidor Silencioso - Roda completamente invisível
"""
import os
import sys
import webbrowser
import time

def configurar_sistema():
    """Configura o sistema silenciosamente"""
    db_path = os.path.join("src", "database", "app.db")
    
    if not os.path.exists(db_path):
        # Instalar dependências silenciosamente
        os.system("pip install -r requirements.txt >nul 2>&1")
        
        # Configurar banco silenciosamente
        os.system("python config_completo.py >nul 2>&1")

def executar_servidor():
    """Executa o servidor Flask silenciosamente"""
    try:
        # Configurar sistema se necessário
        configurar_sistema()
        
        # Adicionar pasta src ao path
        sys.path.append(os.path.join(os.getcwd(), 'src'))
        
        from main import create_app
        app = create_app()
        
        # Aguardar 3 segundos e abrir navegador
        time.sleep(3)
        webbrowser.open('http://localhost:5000')
        
        # Executar servidor silenciosamente
        app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
        
    except Exception as e:
        # Salvar erro em arquivo para debug
        with open("erro_sistema.txt", "w") as f:
            f.write(f"Erro: {e}")

if __name__ == "__main__":
    executar_servidor()
