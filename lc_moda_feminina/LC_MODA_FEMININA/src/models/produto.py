from datetime import datetime
from src.models.user import db

class Produto(db.Model):
    __tablename__ = 'produtos'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    codigo_barras = db.Column(db.String(50), unique=True, nullable=True)
    codigo_interno = db.Column(db.String(20), unique=True, nullable=False)
    nome = db.Column(db.String(200), nullable=False)
    descricao = db.Column(db.Text, nullable=True)
    categoria_id = db.Column(db.Integer, db.ForeignKey('categorias.id'), nullable=False)
    marca = db.Column(db.String(100), nullable=True)
    cor = db.Column(db.String(50), nullable=True)
    tamanho = db.Column(db.String(20), nullable=True)
    preco_custo = db.Column(db.Numeric(10, 2), nullable=False)
    preco_venda = db.Column(db.Numeric(10, 2), nullable=False)
    margem_lucro = db.Column(db.Numeric(5, 2), nullable=True)
    estoque_atual = db.Column(db.Integer, default=0)
    estoque_minimo = db.Column(db.Integer, default=5)
    estoque_maximo = db.Column(db.Integer, default=100)
    localizacao = db.Column(db.String(50), nullable=True)
    fornecedor_id = db.Column(db.Integer, db.ForeignKey('fornecedores.id'), nullable=True)
    ativo = db.Column(db.Boolean, default=True)
    promocao = db.Column(db.Boolean, default=False)
    preco_promocional = db.Column(db.Numeric(10, 2), nullable=True)
    data_inicio_promocao = db.Column(db.DateTime, nullable=True)
    data_fim_promocao = db.Column(db.DateTime, nullable=True)
    peso = db.Column(db.Numeric(8, 3), nullable=True)
    dimensoes = db.Column(db.String(50), nullable=True)
    ncm = db.Column(db.String(20), nullable=True)
    cest = db.Column(db.String(20), nullable=True)
    origem = db.Column(db.String(10), nullable=True)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    usuario_cadastro_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relacionamentos
    categoria = db.relationship('Categoria', backref='produtos')
    fornecedor = db.relationship('Fornecedor', backref='produtos')
    usuario_cadastro = db.relationship('User', backref='produtos_cadastrados')
    movimentacoes = db.relationship('MovimentacaoEstoque', backref='produto', lazy='dynamic')
    itens_venda = db.relationship('ItemVenda', backref='produto', lazy='dynamic')
    
    def __repr__(self):
        return f'<Produto {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'codigo_barras': self.codigo_barras,
            'codigo_interno': self.codigo_interno,
            'nome': self.nome,
            'descricao': self.descricao,
            'categoria': self.categoria.nome if self.categoria else None,
            'marca': self.marca,
            'cor': self.cor,
            'tamanho': self.tamanho,
            'preco_custo': float(self.preco_custo),
            'preco_venda': float(self.preco_venda),
            'margem_lucro': float(self.margem_lucro) if self.margem_lucro else None,
            'estoque_atual': self.estoque_atual,
            'estoque_minimo': self.estoque_minimo,
            'estoque_maximo': self.estoque_maximo,
            'localizacao': self.localizacao,
            'ativo': self.ativo,
            'promocao': self.promocao,
            'preco_promocional': float(self.preco_promocional) if self.preco_promocional else None,
            'data_cadastro': self.data_cadastro.isoformat() if self.data_cadastro else None,
            'data_atualizacao': self.data_atualizacao.isoformat() if self.data_atualizacao else None
        }
    
    def calcular_margem_lucro(self):
        if self.preco_custo and self.preco_venda:
            # Garantir que os valores são numéricos
            try:
                preco_custo = float(self.preco_custo)
                preco_venda = float(self.preco_venda)
                if preco_custo > 0:
                    self.margem_lucro = ((preco_venda - preco_custo) / preco_custo) * 100
                else:
                    self.margem_lucro = 0
            except (ValueError, TypeError):
                self.margem_lucro = 0
    
    def verificar_estoque_baixo(self):
        return self.estoque_atual <= self.estoque_minimo
    
    def preco_final(self):
        if self.promocao and self.preco_promocional:
            now = datetime.utcnow()
            if (not self.data_inicio_promocao or now >= self.data_inicio_promocao) and \
               (not self.data_fim_promocao or now <= self.data_fim_promocao):
                return self.preco_promocional
        return self.preco_venda


class Categoria(db.Model):
    __tablename__ = 'categorias'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False, unique=True)
    descricao = db.Column(db.Text, nullable=True)
    ativa = db.Column(db.Boolean, default=True)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Categoria {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'descricao': self.descricao,
            'ativa': self.ativa,
            'data_cadastro': self.data_cadastro.isoformat() if self.data_cadastro else None
        }


class Fornecedor(db.Model):
    __tablename__ = 'fornecedores'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    razao_social = db.Column(db.String(200), nullable=True)
    cnpj = db.Column(db.String(18), nullable=True, unique=True)
    cpf = db.Column(db.String(14), nullable=True, unique=True)
    inscricao_estadual = db.Column(db.String(20), nullable=True)
    telefone = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    endereco = db.Column(db.String(200), nullable=True)
    cidade = db.Column(db.String(100), nullable=True)
    estado = db.Column(db.String(2), nullable=True)
    cep = db.Column(db.String(10), nullable=True)
    contato_responsavel = db.Column(db.String(100), nullable=True)
    observacoes = db.Column(db.Text, nullable=True)
    ativo = db.Column(db.Boolean, default=True)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Fornecedor {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'razao_social': self.razao_social,
            'cnpj': self.cnpj,
            'cpf': self.cpf,
            'telefone': self.telefone,
            'email': self.email,
            'endereco': self.endereco,
            'cidade': self.cidade,
            'estado': self.estado,
            'cep': self.cep,
            'ativo': self.ativo,
            'data_cadastro': self.data_cadastro.isoformat() if self.data_cadastro else None
        }


class MovimentacaoEstoque(db.Model):
    __tablename__ = 'movimentacao_estoque'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    produto_id = db.Column(db.Integer, db.ForeignKey('produtos.id'), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # 'entrada', 'saida', 'ajuste', 'venda', 'devolucao'
    quantidade = db.Column(db.Integer, nullable=False)
    quantidade_anterior = db.Column(db.Integer, nullable=False)
    quantidade_atual = db.Column(db.Integer, nullable=False)
    motivo = db.Column(db.String(200), nullable=True)
    documento = db.Column(db.String(50), nullable=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    data_movimentacao = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relacionamentos
    usuario = db.relationship('User', backref='movimentacoes_estoque')
    
    def __repr__(self):
        return f'<MovimentacaoEstoque {self.tipo} - {self.quantidade}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'produto_id': self.produto_id,
            'produto_nome': self.produto.nome if self.produto else None,
            'tipo': self.tipo,
            'quantidade': self.quantidade,
            'quantidade_anterior': self.quantidade_anterior,
            'quantidade_atual': self.quantidade_atual,
            'motivo': self.motivo,
            'documento': self.documento,
            'usuario': self.usuario.username if self.usuario else None,
            'data_movimentacao': self.data_movimentacao.isoformat() if self.data_movimentacao else None
        }

