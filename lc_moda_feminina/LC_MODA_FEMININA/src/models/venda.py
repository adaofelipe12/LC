from datetime import datetime
from src.models.user import db
import uuid

class Venda(db.Model):
    __tablename__ = 'vendas'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    numero_venda = db.Column(db.String(20), unique=True, nullable=False)
    uuid = db.Column(db.String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))
    cliente_id = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=True)
    vendedor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    caixa_id = db.Column(db.Integer, db.ForeignKey('caixas.id'), nullable=False)
    
    # Valores
    subtotal = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    desconto_valor = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    desconto_percentual = db.Column(db.Numeric(5, 2), nullable=False, default=0)
    acrescimo_valor = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    acrescimo_percentual = db.Column(db.Numeric(5, 2), nullable=False, default=0)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    
    # Status e controle
    status = db.Column(db.String(20), nullable=False, default='pendente')  # pendente, finalizada, cancelada, devolvida
    forma_pagamento = db.Column(db.String(20), nullable=True)  # dinheiro, cartao_credito, cartao_debito, pix, outros
    parcelas = db.Column(db.Integer, default=1)
    valor_pago = db.Column(db.Numeric(10, 2), nullable=True)
    troco = db.Column(db.Numeric(10, 2), nullable=True)
    
    # Dados adicionais
    observacoes = db.Column(db.Text, nullable=True)
    cupom_fiscal = db.Column(db.String(50), nullable=True)
    nfce_numero = db.Column(db.String(20), nullable=True)
    nfce_chave = db.Column(db.String(44), nullable=True)
    
    # Timestamps
    data_venda = db.Column(db.DateTime, default=datetime.utcnow)
    data_finalizacao = db.Column(db.DateTime, nullable=True)
    data_cancelamento = db.Column(db.DateTime, nullable=True)
    motivo_cancelamento = db.Column(db.String(200), nullable=True)
    
    # Relacionamentos
    cliente = db.relationship('Cliente', backref='vendas')
    vendedor = db.relationship('User', backref='vendas_realizadas')
    caixa = db.relationship('Caixa', backref='vendas')
    itens = db.relationship('ItemVenda', backref='venda', cascade='all, delete-orphan')
    pagamentos = db.relationship('PagamentoVenda', backref='venda', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Venda {self.numero_venda}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'numero_venda': self.numero_venda,
            'uuid': self.uuid,
            'cliente': self.cliente.nome if self.cliente else 'Cliente Avulso',
            'vendedor': self.vendedor.username if self.vendedor else None,
            'subtotal': float(self.subtotal),
            'desconto_valor': float(self.desconto_valor),
            'desconto_percentual': float(self.desconto_percentual),
            'acrescimo_valor': float(self.acrescimo_valor),
            'acrescimo_percentual': float(self.acrescimo_percentual),
            'total': float(self.total),
            'status': self.status,
            'forma_pagamento': self.forma_pagamento,
            'parcelas': self.parcelas,
            'valor_pago': float(self.valor_pago) if self.valor_pago else None,
            'troco': float(self.troco) if self.troco else None,
            'data_venda': self.data_venda.isoformat() if self.data_venda else None,
            'data_finalizacao': self.data_finalizacao.isoformat() if self.data_finalizacao else None,
            'itens': [item.to_dict() for item in self.itens],
            'pagamentos': [pag.to_dict() for pag in self.pagamentos]
        }
    
    def calcular_totais(self):
        from decimal import Decimal
        # Garantir que todos os cálculos usem Decimal
        self.subtotal = sum(Decimal(str(item.total)) for item in self.itens) or Decimal('0')
        
        # Aplicar desconto
        if self.desconto_percentual > 0:
            self.desconto_valor = (self.subtotal * Decimal(str(self.desconto_percentual))) / Decimal('100')
        
        # Aplicar acréscimo
        if self.acrescimo_percentual > 0:
            self.acrescimo_valor = (self.subtotal * Decimal(str(self.acrescimo_percentual))) / Decimal('100')
        
        self.total = self.subtotal - Decimal(str(self.desconto_valor or 0)) + Decimal(str(self.acrescimo_valor or 0))
    
    def finalizar_venda(self):
        if self.status == 'pendente':
            self.status = 'finalizada'
            self.data_finalizacao = datetime.utcnow()
            
            # Atualizar estoque dos produtos
            for item in self.itens:
                produto = item.produto
                quantidade_anterior = int(produto.estoque_atual)
                produto.estoque_atual = quantidade_anterior - int(item.quantidade)
                
                # Registrar movimentação de estoque
                from src.models.produto import MovimentacaoEstoque
                movimentacao = MovimentacaoEstoque(
                    produto_id=produto.id,
                    tipo='venda',
                    quantidade=-int(item.quantidade),
                    quantidade_anterior=quantidade_anterior,
                    quantidade_atual=produto.estoque_atual,
                    motivo=f'Venda {self.numero_venda}',
                    documento=self.numero_venda,
                    usuario_id=self.vendedor_id
                )
                db.session.add(movimentacao)
    
    def cancelar_venda(self, motivo):
        if self.status == 'finalizada':
            self.status = 'cancelada'
            self.data_cancelamento = datetime.utcnow()
            self.motivo_cancelamento = motivo
            
            # Reverter estoque dos produtos
            for item in self.itens:
                produto = item.produto
                produto.estoque_atual += item.quantidade
                
                # Registrar movimentação de estoque
                from src.models.produto import MovimentacaoEstoque
                movimentacao = MovimentacaoEstoque(
                    produto_id=produto.id,
                    tipo='devolucao',
                    quantidade=item.quantidade,
                    quantidade_anterior=produto.estoque_atual - item.quantidade,
                    quantidade_atual=produto.estoque_atual,
                    motivo=f'Cancelamento venda {self.numero_venda}',
                    documento=self.numero_venda,
                    usuario_id=self.vendedor_id
                )
                db.session.add(movimentacao)


class ItemVenda(db.Model):
    __tablename__ = 'itens_venda'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    venda_id = db.Column(db.Integer, db.ForeignKey('vendas.id'), nullable=False)
    produto_id = db.Column(db.Integer, db.ForeignKey('produtos.id'), nullable=False)
    quantidade = db.Column(db.Integer, nullable=False)
    preco_unitario = db.Column(db.Numeric(10, 2), nullable=False)
    desconto_item = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    
    def __repr__(self):
        return f'<ItemVenda {self.produto.nome} - {self.quantidade}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'produto_id': self.produto_id,
            'produto_nome': self.produto.nome if self.produto else None,
            'produto_codigo': self.produto.codigo_interno if self.produto else None,
            'quantidade': self.quantidade,
            'preco_unitario': float(self.preco_unitario),
            'desconto_item': float(self.desconto_item),
            'total': float(self.total)
        }
    
    def calcular_total(self):
        self.total = (self.preco_unitario * self.quantidade) - self.desconto_item


class PagamentoVenda(db.Model):
    __tablename__ = 'pagamentos_venda'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    venda_id = db.Column(db.Integer, db.ForeignKey('vendas.id'), nullable=False)
    forma_pagamento = db.Column(db.String(20), nullable=False)
    valor = db.Column(db.Numeric(10, 2), nullable=False)
    parcelas = db.Column(db.Integer, default=1)
    bandeira_cartao = db.Column(db.String(20), nullable=True)
    numero_autorizacao = db.Column(db.String(50), nullable=True)
    nsu = db.Column(db.String(20), nullable=True)
    tid = db.Column(db.String(50), nullable=True)
    codigo_pix = db.Column(db.String(200), nullable=True)
    qr_code_pix = db.Column(db.Text, nullable=True)
    status_pagamento = db.Column(db.String(20), default='pendente')  # pendente, aprovado, negado
    data_pagamento = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<PagamentoVenda {self.forma_pagamento} - {self.valor}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'forma_pagamento': self.forma_pagamento,
            'valor': float(self.valor),
            'parcelas': self.parcelas,
            'bandeira_cartao': self.bandeira_cartao,
            'status_pagamento': self.status_pagamento,
            'data_pagamento': self.data_pagamento.isoformat() if self.data_pagamento else None
        }


class Cliente(db.Model):
    __tablename__ = 'clientes'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(200), nullable=False)
    cpf = db.Column(db.String(14), nullable=True, unique=True)
    rg = db.Column(db.String(20), nullable=True)
    data_nascimento = db.Column(db.Date, nullable=True)
    sexo = db.Column(db.String(1), nullable=True)  # M, F
    telefone = db.Column(db.String(20), nullable=True)
    celular = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    endereco = db.Column(db.String(200), nullable=True)
    numero = db.Column(db.String(10), nullable=True)
    complemento = db.Column(db.String(50), nullable=True)
    bairro = db.Column(db.String(100), nullable=True)
    cidade = db.Column(db.String(100), nullable=True)
    estado = db.Column(db.String(2), nullable=True)
    cep = db.Column(db.String(10), nullable=True)
    observacoes = db.Column(db.Text, nullable=True)
    ativo = db.Column(db.Boolean, default=True)
    data_cadastro = db.Column(db.DateTime, default=datetime.utcnow)
    data_ultima_compra = db.Column(db.DateTime, nullable=True)
    total_compras = db.Column(db.Numeric(10, 2), default=0)
    quantidade_compras = db.Column(db.Integer, default=0)
    
    def __repr__(self):
        return f'<Cliente {self.nome}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'nome': self.nome,
            'cpf': self.cpf,
            'telefone': self.telefone,
            'celular': self.celular,
            'email': self.email,
            'endereco': self.endereco,
            'cidade': self.cidade,
            'estado': self.estado,
            'cep': self.cep,
            'ativo': self.ativo,
            'data_cadastro': self.data_cadastro.isoformat() if self.data_cadastro else None,
            'data_ultima_compra': self.data_ultima_compra.isoformat() if self.data_ultima_compra else None,
            'total_compras': float(self.total_compras),
            'quantidade_compras': self.quantidade_compras
        }
    
    def atualizar_estatisticas(self):
        vendas = Venda.query.filter_by(cliente_id=self.id, status='finalizada').all()
        self.quantidade_compras = len(vendas)
        self.total_compras = sum(venda.total for venda in vendas)
        if vendas:
            self.data_ultima_compra = max(venda.data_finalizacao for venda in vendas)

