#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema LC Moda Feminina - Arquivo Principal
"""

import os
import sys

# Adicionar o diretório src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.main import create_app

def main():
    """Função principal"""
    app = create_app()
    
    print("🚀 Iniciando LC Moda Feminina...")
    print("📱 Acesse: http://localhost:5000")
    print("👤 Login: layane | Senha: 2024")
    print("⏹️ Para parar: Ctrl+C")
    
    try:
        app.run(host='0.0.0.0', port=5000, debug=False)
    except KeyboardInterrupt:
        print("\n✅ Sistema finalizado com sucesso!")
    except Exception as e:
        print(f"❌ Erro: {e}")
        input("Pressione ENTER para sair...")

if __name__ == "__main__":
    main()
