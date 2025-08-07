#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Limpador do Sistema - Zera todos os dados para entrega ao cliente
"""
import os
import sqlite3

def limpar_sistema():
    """Limpa todos os dados do sistema deixando zerado para o cliente"""
    print("🧹 LIMPANDO SISTEMA PARA O CLIENTE...")
    print("=" * 40)
    
    db_path = os.path.join("src", "database", "app.db")
    
    if os.path.exists(db_path):
        try:
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Limpar todas as vendas
            cursor.execute("DELETE FROM itens_venda")
            cursor.execute("DELETE FROM vendas")
            print("✅ Vendas removidas")
            
            # Limpar produtos (deixar sistema zerado)
            cursor.execute("DELETE FROM produtos")
            print("✅ Produtos removidos")
            
            # Limpar caixa
            cursor.execute("DELETE FROM caixa")
            print("✅ Histórico de caixa limpo")
            
            # Manter apenas o usuário Layane
            cursor.execute("DELETE FROM users WHERE username != 'layane'")
            print("✅ Usuários extras removidos")
            
            # Resetar IDs para começar do 1
            cursor.execute("DELETE FROM sqlite_sequence")
            
            conn.commit()
            conn.close()
            
            print("\n🎉 SISTEMA TOTALMENTE LIMPO!")
            print("✅ Pronto para entregar ao cliente")
            print("✅ Login: layane / 2024")
            
        except Exception as e:
            print(f"❌ Erro na limpeza: {e}")
    else:
        print("❌ Banco de dados não encontrado")

if __name__ == "__main__":
    limpar_sistema()
    input("\nPressione ENTER para continuar...")
