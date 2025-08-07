#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste Simples do Sistema LC Moda Feminina
"""
import os
import sys

def testar_sistema():
    """Testa se o sistema está funcionando"""
    print("🔍 TESTANDO SISTEMA LC MODA FEMININA...")
    print("=" * 40)
    
    # 1. Verificar Python
    print(f"✅ Python: {sys.version}")
    
    # 2. Verificar estrutura de arquivos
    arquivos_essenciais = [
        'start.py',
        'servidor.py', 
        'src/main.py',
        'src/models/user.py',
        'src/routes/auth.py',
        'requirements.txt'
    ]
    
    print("\n📁 Verificando arquivos:")
    for arquivo in arquivos_essenciais:
        if os.path.exists(arquivo):
            print(f"✅ {arquivo}")
        else:
            print(f"❌ {arquivo} - FALTANDO!")
    
    # 3. Verificar dependências
    print("\n📦 Verificando dependências:")
    try:
        import flask
        print(f"✅ Flask: {flask.__version__}")
    except ImportError:
        print("❌ Flask não instalado")
        
    try:
        import flask_sqlalchemy
        print(f"✅ Flask-SQLAlchemy: {flask_sqlalchemy.__version__}")
    except ImportError:
        print("❌ Flask-SQLAlchemy não instalado")
        
    try:
        from werkzeug.security import generate_password_hash
        print("✅ Werkzeug")
    except ImportError:
        print("❌ Werkzeug não instalado")
    
    # 4. Verificar banco de dados
    print("\n🗄️ Verificando banco:")
    db_path = os.path.join("src", "database", "app.db")
    if os.path.exists(db_path):
        print("✅ Banco de dados existe")
        
        try:
            import sqlite3
            conn = sqlite3.connect(db_path)
            cursor = conn.cursor()
            
            # Verificar tabelas
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
            tabelas = cursor.fetchall()
            print(f"✅ Tabelas encontradas: {len(tabelas)}")
            
            # Verificar usuário layane
            cursor.execute("SELECT username FROM users WHERE username = 'layane'")
            if cursor.fetchone():
                print("✅ Usuário Layane existe")
            else:
                print("❌ Usuário Layane NÃO existe")
            
            conn.close()
            
        except Exception as e:
            print(f"❌ Erro no banco: {e}")
    else:
        print("❌ Banco de dados não existe")
    
    # 5. Teste de importação do sistema
    print("\n🚀 Testando sistema:")
    try:
        sys.path.append(os.path.join(os.getcwd(), 'src'))
        from main import create_app
        app = create_app()
        print("✅ Sistema importado com sucesso")
        print(f"✅ App Flask criado: {app}")
        
    except ImportError as e:
        print(f"❌ Erro de importação: {e}")
    except Exception as e:
        print(f"❌ Erro geral: {e}")

if __name__ == "__main__":
    testar_sistema()
    print("\n" + "="*40)
    print("🎯 TESTE CONCLUÍDO")
    input("\nPressione ENTER para continuar...")
