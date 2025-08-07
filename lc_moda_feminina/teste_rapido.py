#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste Rápido - Verifica se o erro foi corrigido
"""
import os
import sys

# Adicionar pasta src ao path
sys.path.append(os.path.join(os.getcwd(), 'src'))

print("🔍 TESTANDO CORREÇÃO DO SISTEMA...")
print("=" * 40)

try:
    from main import create_app
    print("✅ Importação do create_app: OK")
    
    app = create_app()
    print("✅ Criação do app: OK")
    print(f"✅ App criado com sucesso: {app}")
    
    print("\n🎉 SISTEMA CORRIGIDO COM SUCESSO!")
    print("Agora você pode executar: LC_MODA_FEMININA.bat")
    
except Exception as e:
    print(f"❌ Ainda há erro: {e}")
    print("Vou investigar mais...")

print("\n" + "="*40)
input("Pressione ENTER para continuar...")
