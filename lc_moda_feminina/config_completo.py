#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema LC Moda Feminina - Configuração Completa
Este script configura todo o sistema de forma automática
"""

import os
import sys
import sqlite3
from werkzeug.security import generate_password_hash

def configurar_sistema():
    """Configura o sistema completo"""
    print("🔧 Configurando Sistema LC Moda Feminina...")
    
    # 1. Criar diretório de banco de dados
    db_dir = os.path.join("src", "database")
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)
        print("✅ Diretório de banco criado")
    
    # 2. Criar banco de dados
    db_path = os.path.join(db_dir, "app.db")
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Criar tabela de usuários
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username VARCHAR(80) UNIQUE NOT NULL,
                email VARCHAR(120) UNIQUE NOT NULL,
                password_hash VARCHAR(255) NOT NULL,
                is_admin BOOLEAN DEFAULT 0
            )
        ''')
        
        # Criar tabela de produtos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS produtos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome VARCHAR(100) NOT NULL,
                preco DECIMAL(10,2) NOT NULL,
                categoria VARCHAR(50),
                tamanho VARCHAR(10),
                cor VARCHAR(30),
                estoque INTEGER DEFAULT 0,
                codigo_barras VARCHAR(50),
                descricao TEXT,
                data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Criar tabela de vendas
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS vendas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_venda DATETIME DEFAULT CURRENT_TIMESTAMP,
                total DECIMAL(10,2) NOT NULL,
                desconto DECIMAL(10,2) DEFAULT 0,
                forma_pagamento VARCHAR(50),
                observacoes TEXT
            )
        ''')
        
        # Criar tabela de itens de venda
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS itens_venda (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                venda_id INTEGER,
                produto_id INTEGER,
                quantidade INTEGER NOT NULL,
                preco_unitario DECIMAL(10,2) NOT NULL,
                subtotal DECIMAL(10,2) NOT NULL,
                FOREIGN KEY (venda_id) REFERENCES vendas (id),
                FOREIGN KEY (produto_id) REFERENCES produtos (id)
            )
        ''')
        
        # Criar tabela de caixa
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS caixa (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_abertura DATETIME DEFAULT CURRENT_TIMESTAMP,
                data_fechamento DATETIME,
                valor_inicial DECIMAL(10,2) DEFAULT 0,
                valor_final DECIMAL(10,2),
                total_vendas DECIMAL(10,2) DEFAULT 0,
                status VARCHAR(20) DEFAULT 'aberto'
            )
        ''')
        
        # Verificar se usuário layane já existe
        cursor.execute("SELECT id FROM users WHERE username = ?", ("layane",))
        user_exists = cursor.fetchone()
        
        if not user_exists:
            # Criar usuário Layane
            password_hash = generate_password_hash("2024")
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, is_admin)
                VALUES (?, ?, ?, ?)
            ''', ("layane", "lcmodafeminina2024@gmail.com", password_hash, True))
            print("✅ Usuário Layane criado")
        else:
            print("✅ Usuário Layane já existe")
        
        conn.commit()
        conn.close()
        
        print("✅ Banco de dados configurado com sucesso!")
        print("\n📋 INFORMAÇÕES DE LOGIN:")
        print("👤 Usuário: layane")
        print("🔐 Senha: 2024")
        print("📧 Email: lcmodafeminina2024@gmail.com")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro ao configurar banco: {e}")
        return False

def verificar_instalacao():
    """Verifica se tudo está instalado corretamente"""
    print("\n🔍 Verificando instalação...")
    
    try:
        import flask
        import flask_sqlalchemy
        import werkzeug
        print("✅ Dependências Python OK")
        
        # Verificar banco
        db_path = os.path.join("src", "database", "app.db")
        if os.path.exists(db_path):
            print("✅ Banco de dados existe")
            
            # Verificar usuário
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT username FROM users WHERE username = 'layane'")
            if cursor.fetchone():
                print("✅ Usuário Layane configurado")
            conn.close()
        
        return True
        
    except ImportError as e:
        print(f"❌ Dependência faltando: {e}")
        return False
    except Exception as e:
        print(f"❌ Erro na verificação: {e}")
        return False

if __name__ == "__main__":
    print("🚀 CONFIGURAÇÃO DO SISTEMA LC MODA FEMININA")
    print("=" * 45)
    
    # Configurar sistema
    if configurar_sistema():
        # Verificar instalação
        if verificar_instalacao():
            print("\n🎉 SISTEMA CONFIGURADO COM SUCESSO!")
            print("\n📋 PRÓXIMOS PASSOS:")
            print("1. Execute: LC_MODA_FEMININA.bat")
            print("2. Acesse: http://localhost:5000")
            print("3. Faça login com: layane / 2024")
        else:
            print("\n⚠️ Configuração concluída com avisos")
    else:
        print("\n❌ Falha na configuração")
    
    print("\nPressione ENTER para continuar...")
    input()
