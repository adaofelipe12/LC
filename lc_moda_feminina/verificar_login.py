#!/usr/bin/env python3
import os
import sys
import sqlite3

# Caminho do banco
db_path = os.path.join(os.path.dirname(__file__), 'src', 'database', 'app.db')

print('🔍 VERIFICANDO USUÁRIOS NO SISTEMA...')
print(f'📂 Banco: {db_path}')

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Verificar se existem usuários
    cursor.execute("SELECT id, username, email, perfil FROM users")
    usuarios = cursor.fetchall()
    
    print(f'\n👤 USUÁRIOS ENCONTRADOS: {len(usuarios)}')
    
    if usuarios:
        for user in usuarios:
            print(f'   ID: {user[0]}')
            print(f'   Usuário: {user[1]}')
            print(f'   Email: {user[2]}')
            print(f'   Perfil: {user[3]}')
            print('   ---')
    else:
        print('❌ NENHUM USUÁRIO ENCONTRADO!')
        print('\n🔧 CRIANDO USUÁRIO PADRÃO...')
        
        # Criar usuário layane
        from werkzeug.security import generate_password_hash
        
        senha_hash = generate_password_hash('2024')
        
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, nome_completo, perfil, ativo) 
            VALUES (?, ?, ?, ?, ?, ?)
        """, ('layane', 'lcmodafeminina2024@gmail.com', senha_hash, 'Layane - LC Moda Feminina', 'admin', True))
        
        conn.commit()
        print('✅ Usuário criado com sucesso!')
        print('   Usuário: layane')
        print('   Senha: 2024')
        print('   Email: lcmodafeminina2024@gmail.com')
    
    conn.close()
    
except Exception as e:
    print(f'❌ ERRO: {e}')
    
    # Se der erro, o banco pode não existir
    print('\n🔧 CRIANDO BANCO DE DADOS...')
    
    try:
        # Criar diretório se não existir
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        
        # Criar banco básico
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Criar tabela de usuários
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
        
        # Inserir usuário padrão
        cursor.execute("""
            INSERT INTO users (username, email, password_hash, nome_completo, perfil, ativo) 
            VALUES (?, ?, ?, ?, ?, ?)
        """, ('layane', 'lcmodafeminina2024@gmail.com', 'pbkdf2:sha256:260000$salt$hash', 'Layane - LC Moda Feminina', 'admin', True))
        
        conn.commit()
        conn.close()
        
        print('✅ Banco criado com usuário padrão!')
        
    except Exception as e2:
        print(f'❌ Erro ao criar banco: {e2}')

print('\n✅ Verificação concluída!')
print('Agora tente iniciar o sistema novamente.')
