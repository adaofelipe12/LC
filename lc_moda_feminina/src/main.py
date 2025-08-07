import os
import sys
# DON'T CHANGE THIS !!!
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, send_from_directory
from flask_cors import CORS
from src.models.user import db
from src.routes.user import user_bp

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), 'static'))
app.config['SECRET_KEY'] = 'LC_MODA_FEMININA_2025_SECURE_KEY_#$%@!'

# Configurar CORS para permitir acesso de qualquer origem
CORS(app, resources={
    r"/api/*": {
        "origins": "*",
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Registrar blueprints
app.register_blueprint(user_bp, url_prefix='/api')

# Importar e registrar novos blueprints
from src.routes.auth import auth_bp
from src.routes.produtos import produtos_bp
from src.routes.vendas import vendas_bp
from src.routes.caixa import caixa_bp
# from src.routes.cupons import cupons_bp
from src.routes.relatorios import relatorios_bp

app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(produtos_bp, url_prefix='/api')
app.register_blueprint(vendas_bp, url_prefix='/api')
app.register_blueprint(caixa_bp, url_prefix='/api')
# app.register_blueprint(cupons_bp, url_prefix='/api')
app.register_blueprint(relatorios_bp, url_prefix='/api')

# Configuração do banco de dados
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'database', 'app.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# Importar todos os modelos para criar as tabelas
from src.models.produto import Produto, Categoria, Fornecedor, MovimentacaoEstoque
from src.models.venda import Venda, ItemVenda, PagamentoVenda, Cliente
from src.models.caixa import Caixa, MovimentacaoCaixa, RelatorioVendas
from src.models.user import User, LogAuditoria, Configuracao

with app.app_context():
    db.create_all()
    
    # Criar usuário administrador padrão se não existir
    admin = User.query.filter_by(username='layane').first()
    if not admin:
        # Verificar se existe usuário antigo para atualizar
        admin_antigo = User.query.filter_by(username='admin').first()
        if admin_antigo:
            admin_antigo.username = 'layane'
            admin_antigo.email = 'lcmodafeminina2024@gmail.com'
            admin_antigo.nome_completo = 'Layane'
            admin_antigo.set_password('2024')
            admin = admin_antigo
        else:
            admin = User(
                username='layane',
                email='lcmodafeminina2024@gmail.com',
                nome_completo='Layane',
                perfil='admin',
                primeiro_acesso=False
            )
            admin.set_password('2024')
        db.session.add(admin)
        
        # Criar configurações padrão
        configuracoes_padrao = [
            ('nome_loja', 'LC Moda Feminina', 'Nome da loja', 'string', 'loja'),
            ('endereco_loja', 'Rua das Flores, 123 - Centro', 'Endereço da loja', 'string', 'loja'),
            ('telefone_loja', '(11) 99999-9999', 'Telefone da loja', 'string', 'loja'),
            ('cnpj_loja', '00.000.000/0001-00', 'CNPJ da loja', 'string', 'loja'),
            ('email_loja', 'contato@lcmodafeminina.com', 'Email da loja', 'string', 'loja'),
            ('moeda_padrao', 'BRL', 'Moeda padrão do sistema', 'string', 'sistema'),
            ('backup_automatico', 'true', 'Realizar backup automático', 'boolean', 'sistema'),
            ('notificar_estoque_baixo', 'true', 'Notificar quando estoque estiver baixo', 'boolean', 'estoque'),
            ('limite_desconto_vendedor', '10', 'Limite de desconto para vendedores (%)', 'integer', 'vendas'),
            ('impressora_cupom', 'default', 'Impressora padrão para cupons', 'string', 'impressao')
        ]
        
        for chave, valor, descricao, tipo, categoria in configuracoes_padrao:
            # Verificar se a configuração já existe
            config_existente = Configuracao.query.filter_by(chave=chave).first()
            if not config_existente:
                config = Configuracao(
                    chave=chave,
                    valor=valor,
                    descricao=descricao,
                    tipo=tipo,
                    categoria=categoria,
                    usuario_atualizacao_id=admin.id
                )
                db.session.add(config)
        
        # Criar categorias padrão
        from src.models.produto import Categoria
        categorias_padrao = [
            'Vestidos', 'Blusas', 'Calças', 'Saias', 'Shorts', 'Casacos', 
            'Lingerie', 'Acessórios', 'Bolsas', 'Sapatos', 'Bijuterias'
        ]
        
        for nome_categoria in categorias_padrao:
            # Verificar se a categoria já existe
            categoria_existente = Categoria.query.filter_by(nome=nome_categoria).first()
            if not categoria_existente:
                categoria = Categoria(nome=nome_categoria, descricao=f'Categoria {nome_categoria}')
                db.session.add(categoria)
        
        db.session.commit()

def create_default_data():
    """Cria dados padrão do sistema"""
    from werkzeug.security import generate_password_hash
    
    try:
        # Verificar se usuário admin já existe
        admin_user = User.query.filter_by(username='layane').first()
        if not admin_user:
            # Criar usuário Layane
            admin_user = User(
                username='layane',
                email='lcmodafeminina2024@gmail.com',
                password_hash=generate_password_hash('2024'),
                nome_completo='Layane - LC Moda Feminina',
                perfil='admin',
                ativo=True,
                primeiro_acesso=False
            )
            db.session.add(admin_user)
            db.session.commit()
            print("✅ Usuário Layane criado")
        
    except Exception as e:
        print(f"⚠️ Aviso na criação de dados padrão: {e}")
        db.session.rollback()

def create_app():
    """Função para criar e configurar a aplicação Flask"""
    with app.app_context():
        db.create_all()
        create_default_data()
    return app

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    static_folder_path = app.static_folder
    if static_folder_path is None:
            return "Static folder not configured", 404

    if path != "" and os.path.exists(os.path.join(static_folder_path, path)):
        return send_from_directory(static_folder_path, path)
    else:
        index_path = os.path.join(static_folder_path, 'index.html')
        if os.path.exists(index_path):
            return send_from_directory(static_folder_path, 'index.html')
        else:
            return "index.html not found", 404


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
