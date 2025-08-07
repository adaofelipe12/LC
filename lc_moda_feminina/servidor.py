#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LC Moda Feminina - Servidor Principal
Sistema de Gestão para Lojas de Moda
"""

import os
import sys

# Adicionar o diretório atual ao Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

def main():
    """Função principal do servidor"""
    try:
        print("🚀 Iniciando LC Moda Feminina...")
        print("📱 Sistema será acessível em: http://localhost:5000")
        print("👤 Usuário: layane | Senha: 2024")
        print("⏹️ Para parar o servidor: Ctrl+C")
        print("-" * 50)
        
        # Importar e executar diretamente
        from src.main import app
        
        # Executar servidor
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=False,
            use_reloader=False,
            threaded=True
        )
        
    except KeyboardInterrupt:
        print("\n✅ Servidor finalizado pelo usuário")
    except Exception as e:
        print(f"❌ Erro ao iniciar servidor: {e}")
        print("💡 Tente executar: python config_completo.py")
        input("Pressione ENTER para sair...")

if __name__ == "__main__":
    main()
