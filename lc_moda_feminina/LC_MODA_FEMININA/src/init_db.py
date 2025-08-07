#!/usr/bin/env python3
"""
Script de inicialização do banco de dados
LC Moda Feminina - Sistema de Gestão
"""

import os
import sys
from datetime import datetime
from werkzeug.security import generate_password_hash

# Adicionar o diretório src ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.main import app
from src.models.user import db, User, Configuracao, LogAuditoria
from src.models.produto import Produto, Categoria, MovimentacaoEstoque
from src.models.venda import Venda, ItemVenda, Cliente
from src.models.caixa import Caixa, MovimentacaoCaixa

def init_database():
    """Inicializa o banco de dados com tabelas e dados iniciais"""
    
    with app.app_context():
        print("Criando tabelas do banco de dados...")
        
        # Criar todas as tabelas
        db.create_all()
        
        print("Tabelas criadas com sucesso!")
        
        # Verificar se já existem dados
        if User.query.first():
            print("Banco de dados já possui dados. Pulando inicialização...")
            return
        
        print("Inserindo dados iniciais...")
        
        # Criar usuário administrador padrão
        admin_user = User(
            username='admin',
            email='admin@lcmodafeminina.com',
            nome_completo='Administrador do Sistema',
            senha_hash=generate_password_hash('admin123'),
            tipo_usuario='administrador',
            ativo=True,
            primeiro_acesso=True,
            data_criacao=datetime.now()
        )
        db.session.add(admin_user)
        
        # Criar usuário vendedor padrão
        vendedor_user = User(
            username='vendedor',
            email='vendedor@lcmodafeminina.com',
            nome_completo='Vendedor Padrão',
            senha_hash=generate_password_hash('vendedor123'),
            tipo_usuario='vendedor',
            ativo=True,
            primeiro_acesso=True,
            data_criacao=datetime.now()
        )
        db.session.add(vendedor_user)
        
        # Configurações iniciais da loja
        configuracoes = [
            Configuracao(chave='nome_loja', valor='LC Moda Feminina', descricao='Nome da loja'),
            Configuracao(chave='endereco_loja', valor='Rua das Flores, 123 - Centro', descricao='Endereço da loja'),
            Configuracao(chave='telefone_loja', valor='(11) 99999-9999', descricao='Telefone da loja'),
            Configuracao(chave='cnpj_loja', valor='00.000.000/0001-00', descricao='CNPJ da loja'),
            Configuracao(chave='email_loja', valor='contato@lcmodafeminina.com', descricao='Email da loja'),
            Configuracao(chave='site_loja', valor='www.lcmodafeminina.com', descricao='Site da loja'),
            Configuracao(chave='estoque_minimo_padrao', valor='5', descricao='Estoque mínimo padrão para produtos'),
            Configuracao(chave='margem_lucro_padrao', valor='50', descricao='Margem de lucro padrão (%)'),
            Configuracao(chave='backup_automatico', valor='true', descricao='Realizar backup automático'),
            Configuracao(chave='notificar_estoque_baixo', valor='true', descricao='Notificar quando estoque baixo'),
        ]
        
        for config in configuracoes:
            db.session.add(config)
        
        # Categorias de produtos
        categorias = [
            Categoria(nome='Vestidos', descricao='Vestidos femininos', ativo=True),
            Categoria(nome='Blusas', descricao='Blusas e camisetas', ativo=True),
            Categoria(nome='Calças', descricao='Calças e leggings', ativo=True),
            Categoria(nome='Saias', descricao='Saias e shorts', ativo=True),
            Categoria(nome='Acessórios', descricao='Bolsas, cintos e acessórios', ativo=True),
            Categoria(nome='Calçados', descricao='Sapatos e sandálias', ativo=True),
            Categoria(nome='Lingerie', descricao='Lingerie e moda íntima', ativo=True),
            Categoria(nome='Moda Praia', descricao='Biquínis e maiôs', ativo=True),
        ]
        
        for categoria in categorias:
            db.session.add(categoria)
        
        # Commit das categorias para obter IDs
        db.session.commit()
        
        # Produtos de exemplo
        produtos_exemplo = [
            {
                'nome': 'Vestido Floral Primavera',
                'descricao': 'Vestido longo com estampa floral, ideal para o verão',
                'codigo_barras': '7891234567890',
                'categoria_id': 1,  # Vestidos
                'preco_custo': 45.00,
                'preco_venda': 89.90,
                'estoque_atual': 15,
                'estoque_minimo': 3,
                'estoque_maximo': 50,
                'margem_lucro': 99.78
            },
            {
                'nome': 'Blusa Básica Branca',
                'descricao': 'Blusa básica de algodão, cor branca',
                'codigo_barras': '7891234567891',
                'categoria_id': 2,  # Blusas
                'preco_custo': 20.00,
                'preco_venda': 39.90,
                'estoque_atual': 25,
                'estoque_minimo': 5,
                'estoque_maximo': 100,
                'margem_lucro': 99.50
            },
            {
                'nome': 'Calça Jeans Skinny',
                'descricao': 'Calça jeans skinny, cor azul escuro',
                'codigo_barras': '7891234567892',
                'categoria_id': 3,  # Calças
                'preco_custo': 60.00,
                'preco_venda': 119.90,
                'estoque_atual': 12,
                'estoque_minimo': 3,
                'estoque_maximo': 30,
                'margem_lucro': 99.83
            },
            {
                'nome': 'Saia Midi Plissada',
                'descricao': 'Saia midi plissada, cor preta',
                'codigo_barras': '7891234567893',
                'categoria_id': 4,  # Saias
                'preco_custo': 35.00,
                'preco_venda': 69.90,
                'estoque_atual': 8,
                'estoque_minimo': 2,
                'estoque_maximo': 25,
                'margem_lucro': 99.71
            },
            {
                'nome': 'Bolsa Transversal Couro',
                'descricao': 'Bolsa transversal de couro sintético',
                'codigo_barras': '7891234567894',
                'categoria_id': 5,  # Acessórios
                'preco_custo': 40.00,
                'preco_venda': 79.90,
                'estoque_atual': 6,
                'estoque_minimo': 2,
                'estoque_maximo': 20,
                'margem_lucro': 99.75
            },
            {
                'nome': 'Sandália Salto Baixo',
                'descricao': 'Sandália feminina salto baixo, cor nude',
                'codigo_barras': '7891234567895',
                'categoria_id': 6,  # Calçados
                'preco_custo': 55.00,
                'preco_venda': 109.90,
                'estoque_atual': 4,  # Estoque baixo para teste
                'estoque_minimo': 5,
                'estoque_maximo': 30,
                'margem_lucro': 99.82
            }
        ]
        
        for produto_data in produtos_exemplo:
            produto = Produto(**produto_data)
            produto.ativo = True
            produto.data_criacao = datetime.now()
            produto.usuario_criacao_id = 1  # Admin
            db.session.add(produto)
        
        # Clientes de exemplo
        clientes_exemplo = [
            {
                'nome': 'Maria Silva',
                'email': 'maria.silva@email.com',
                'telefone': '(11) 98765-4321',
                'cpf': '123.456.789-00',
                'data_nascimento': datetime(1985, 5, 15).date(),
                'endereco': 'Rua das Rosas, 456',
                'cidade': 'São Paulo',
                'estado': 'SP',
                'cep': '01234-567'
            },
            {
                'nome': 'Ana Costa',
                'email': 'ana.costa@email.com',
                'telefone': '(11) 97654-3210',
                'cpf': '987.654.321-00',
                'data_nascimento': datetime(1990, 8, 22).date(),
                'endereco': 'Av. das Flores, 789',
                'cidade': 'São Paulo',
                'estado': 'SP',
                'cep': '01234-890'
            },
            {
                'nome': 'Carla Santos',
                'email': 'carla.santos@email.com',
                'telefone': '(11) 96543-2109',
                'cpf': '456.789.123-00',
                'data_nascimento': datetime(1988, 12, 3).date(),
                'endereco': 'Rua dos Lírios, 321',
                'cidade': 'São Paulo',
                'estado': 'SP',
                'cep': '01234-123'
            }
        ]
        
        for cliente_data in clientes_exemplo:
            cliente = Cliente(**cliente_data)
            cliente.ativo = True
            cliente.data_cadastro = datetime.now()
            db.session.add(cliente)
        
        # Commit final
        db.session.commit()
        
        print("Dados iniciais inseridos com sucesso!")
        print("\n" + "="*50)
        print("SISTEMA LC MODA FEMININA INICIALIZADO")
        print("="*50)
        print("Usuários criados:")
        print("- Administrador: admin / admin123")
        print("- Vendedor: vendedor / vendedor123")
        print("\nProdutos de exemplo: 6 produtos cadastrados")
        print("Clientes de exemplo: 3 clientes cadastrados")
        print("Categorias: 8 categorias criadas")
        print("\nO sistema está pronto para uso!")
        print("="*50)

def reset_database():
    """Remove todas as tabelas e recria o banco"""
    
    with app.app_context():
        print("ATENÇÃO: Esta operação irá apagar todos os dados!")
        confirm = input("Digite 'CONFIRMAR' para continuar: ")
        
        if confirm != 'CONFIRMAR':
            print("Operação cancelada.")
            return
        
        print("Removendo todas as tabelas...")
        db.drop_all()
        
        print("Recriando banco de dados...")
        init_database()

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--reset':
        reset_database()
    else:
        init_database()

