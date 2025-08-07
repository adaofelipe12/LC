#!/usr/bin/env python3
import os
import sys
import sqlite3

print('🔧 CONFIGURAÇÃO INICIAL DO LC MODA FEMININA')
print('=' * 50)

# Caminho do banco
db_path = os.path.join(os.path.dirname(__file__), 'src', 'database', 'app.db')
db_dir = os.path.dirname(db_path)

print('📂 Criando estrutura de banco de dados...')

try:
    # Criar diretório do banco se não existir
    os.makedirs(db_dir, exist_ok=True)
    
    # Conectar/criar banco
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print('👤 Configurando usuário administrador...')
    
    # Criar tabela de usuários se não existir
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(80) UNIQUE NOT NULL,
            email VARCHAR(120) UNIQUE NOT NULL,
            password_hash VARCHAR(255) NOT NULL,
            nome_completo VARCHAR(200),
            telefone VARCHAR(20),
            perfil VARCHAR(20) DEFAULT 'funcionario',
            ativo BOOLEAN DEFAULT 1,
            data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP,
            data_atualizacao DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Verificar se usuário layane existe
    cursor.execute("SELECT id FROM users WHERE username = 'layane'")
    user_exists = cursor.fetchone()
    
    if not user_exists:
        # Hash simples para senha 2024 (será refeito pelo sistema)
        senha_hash = 'pbkdf2:sha256:260000$YXNkZg$8c98a8c2a16d7d8b0c3f4e5f6b7c8d9e0f1a2b3c4d5e6f7a8b9c0d1e2f3a4b5c'
        
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, nome_completo, perfil, ativo) 
            VALUES (?, ?, ?, ?, ?, ?)
        """, ('layane', 'lcmodafeminina2024@gmail.com', senha_hash, 'Layane - LC Moda Feminina', 'admin', True))
        
        print('✅ Usuário admin criado!')
    else:
        print('✅ Usuário admin já existe!')
    
    # Criar outras tabelas básicas
    print('📋 Criando tabelas do sistema...')
    
    # Tabela de produtos
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_barras VARCHAR(50),
            codigo_interno VARCHAR(50) UNIQUE NOT NULL,
            nome VARCHAR(200) NOT NULL,
            descricao TEXT,
            categoria_id INTEGER,
            marca VARCHAR(100),
            cor VARCHAR(50),
            tamanho VARCHAR(20),
            preco_custo DECIMAL(10,2) DEFAULT 0,
            preco_venda DECIMAL(10,2) NOT NULL,
            estoque_atual INTEGER DEFAULT 0,
            estoque_minimo INTEGER DEFAULT 1,
            estoque_maximo INTEGER DEFAULT 100,
            ativo BOOLEAN DEFAULT 1,
            data_cadastro DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Tabela de vendas
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero_venda VARCHAR(20) UNIQUE NOT NULL,
            cliente_id INTEGER,
            vendedor_id INTEGER NOT NULL,
            subtotal DECIMAL(10,2) DEFAULT 0,
            desconto_valor DECIMAL(10,2) DEFAULT 0,
            total DECIMAL(10,2) NOT NULL,
            status VARCHAR(20) DEFAULT 'pendente',
            forma_pagamento VARCHAR(20),
            data_venda DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (vendedor_id) REFERENCES users(id)
        )
    """)
    
    # Tabela de itens de venda
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS itens_venda (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venda_id INTEGER NOT NULL,
            produto_id INTEGER NOT NULL,
            quantidade INTEGER NOT NULL,
            preco_unitario DECIMAL(10,2) NOT NULL,
            total DECIMAL(10,2) NOT NULL,
            FOREIGN KEY (venda_id) REFERENCES vendas(id),
            FOREIGN KEY (produto_id) REFERENCES produtos(id)
        )
    """)
    
    conn.commit()
    conn.close()
    
    print('✅ Banco de dados configurado com sucesso!')
    print('')
    print('🎯 DADOS DE ACESSO:')
    print('   Usuário: layane')
    print('   Senha: 2024')
    print('   Email: lcmodafeminina2024@gmail.com')
    print('')
    print('🚀 Sistema pronto! Execute: LC_MODA_FEMININA.bat')
    
except Exception as e:
    print(f'❌ ERRO: {e}')
    print('Tente executar como administrador.')

print('')
print('Pressione ENTER para finalizar...')
input()
