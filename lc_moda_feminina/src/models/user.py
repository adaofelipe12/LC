from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import secrets

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    
    # Dados pessoais
    nome_completo = db.Column(db.String(200), nullable=False)
    cpf = db.Column(db.String(14), nullable=True, unique=True)
    telefone = db.Column(db.String(20), nullable=True)
    data_nascimento = db.Column(db.Date, nullable=True)
    
    # Permissões e controle
    perfil = db.Column(db.String(20), nullable=False, default='vendedor')  # admin, gerente, vendedor, caixa
    ativo = db.Column(db.Boolean, default=True)
    primeiro_acesso = db.Column(db.Boolean, default=True)
    
    # Configurações de segurança
    tentativas_login = db.Column(db.Integer, default=0)
    bloqueado_ate = db.Column(db.DateTime, nullable=True)
    token_reset_senha = db.Column(db.String(100), nullable=True)
    token_reset_expira = db.Column(db.DateTime, nullable=True)
    
    # Auditoria
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    data_ultimo_acesso = db.Column(db.DateTime, nullable=True)
    ip_ultimo_acesso = db.Column(db.String(45), nullable=True)
    data_ultima_alteracao_senha = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Configurações pessoais
    tema_interface = db.Column(db.String(20), default='claro')  # claro, escuro
    idioma = db.Column(db.String(5), default='pt-BR')
    notificacoes_email = db.Column(db.Boolean, default=True)
    notificacoes_sistema = db.Column(db.Boolean, default=True)

    def __repr__(self):
        return f'<User {self.username}>'

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'nome_completo': self.nome_completo,
            'cpf': self.cpf,
            'telefone': self.telefone,
            'perfil': self.perfil,
            'ativo': self.ativo,
            'primeiro_acesso': self.primeiro_acesso,
            'data_cadastro': self.data_cadastro.isoformat() if self.data_cadastro else None,
            'data_ultimo_acesso': self.data_ultimo_acesso.isoformat() if self.data_ultimo_acesso else None,
            'tema_interface': self.tema_interface,
            'idioma': self.idioma,
            'notificacoes_email': self.notificacoes_email,
            'notificacoes_sistema': self.notificacoes_sistema
        }
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        self.data_ultima_alteracao_senha = datetime.utcnow()
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_blocked(self):
        if self.bloqueado_ate:
            return datetime.utcnow() < self.bloqueado_ate
        return False
    
    def block_user(self, minutes=30):
        self.bloqueado_ate = datetime.utcnow() + timedelta(minutes=minutes)
        self.tentativas_login = 0
    
    def increment_login_attempts(self):
        self.tentativas_login += 1
        if self.tentativas_login >= 5:
            self.block_user()
    
    def reset_login_attempts(self):
        self.tentativas_login = 0
        self.bloqueado_ate = None
    
    def generate_reset_token(self):
        self.token_reset_senha = secrets.token_urlsafe(32)
        self.token_reset_expira = datetime.utcnow() + timedelta(hours=1)
        return self.token_reset_senha
    
    def verify_reset_token(self, token):
        if self.token_reset_senha == token and self.token_reset_expira:
            return datetime.utcnow() < self.token_reset_expira
        return False
    
    def clear_reset_token(self):
        self.token_reset_senha = None
        self.token_reset_expira = None
    
    def update_last_access(self, ip_address=None):
        self.data_ultimo_acesso = datetime.utcnow()
        if ip_address:
            self.ip_ultimo_acesso = ip_address
    
    def has_permission(self, permission):
        permissions = {
            'admin': ['all'],
            'gerente': ['vendas', 'produtos', 'clientes', 'relatorios', 'caixa', 'estoque'],
            'vendedor': ['vendas', 'clientes', 'produtos_consulta'],
            'caixa': ['vendas', 'caixa', 'clientes']
        }
        
        user_permissions = permissions.get(self.perfil, [])
        return 'all' in user_permissions or permission in user_permissions


class LogAuditoria(db.Model):
    __tablename__ = 'log_auditoria'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    acao = db.Column(db.String(100), nullable=False)
    tabela = db.Column(db.String(50), nullable=True)
    registro_id = db.Column(db.Integer, nullable=True)
    dados_anteriores = db.Column(db.Text, nullable=True)
    dados_novos = db.Column(db.Text, nullable=True)
    ip_address = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.String(500), nullable=True)
    data_acao = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    usuario = db.relationship('User', backref='logs_auditoria')
    
    def __repr__(self):
        return f'<LogAuditoria {self.acao} - {self.usuario.username if self.usuario else "Sistema"}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'usuario': self.usuario.username if self.usuario else 'Sistema',
            'acao': self.acao,
            'tabela': self.tabela,
            'registro_id': self.registro_id,
            'ip_address': self.ip_address,
            'data_acao': self.data_acao.isoformat() if self.data_acao else None
        }


class Configuracao(db.Model):
    __tablename__ = 'configuracoes'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    chave = db.Column(db.String(100), unique=True, nullable=False)
    valor = db.Column(db.Text, nullable=False)
    descricao = db.Column(db.String(200), nullable=True)
    tipo = db.Column(db.String(20), nullable=False, default='string')  # string, integer, boolean, json
    categoria = db.Column(db.String(50), nullable=False, default='geral')
    editavel = db.Column(db.Boolean, default=True)
    data_criacao = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    usuario_atualizacao_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Relacionamentos
    usuario_atualizacao = db.relationship('User', backref='configuracoes_alteradas')
    
    def __repr__(self):
        return f'<Configuracao {self.chave}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'chave': self.chave,
            'valor': self.valor,
            'descricao': self.descricao,
            'tipo': self.tipo,
            'categoria': self.categoria,
            'editavel': self.editavel,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }
    
    def get_valor_typed(self):
        if self.tipo == 'integer':
            return int(self.valor)
        elif self.tipo == 'boolean':
            return self.valor.lower() in ['true', '1', 'sim', 'yes']
        elif self.tipo == 'json':
            import json
            return json.loads(self.valor)
        return self.valor
