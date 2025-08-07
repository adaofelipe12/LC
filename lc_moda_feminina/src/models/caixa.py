from datetime import datetime, date
from src.models.user import db

class Caixa(db.Model):
    __tablename__ = 'caixas'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    numero_caixa = db.Column(db.String(20), unique=True, nullable=False)
    usuario_abertura_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    usuario_fechamento_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Valores de abertura
    valor_inicial = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    data_abertura = db.Column(db.DateTime, default=datetime.utcnow)
    observacoes_abertura = db.Column(db.Text, nullable=True)
    
    # Valores de fechamento
    valor_final = db.Column(db.Numeric(10, 2), nullable=True)
    valor_vendas = db.Column(db.Numeric(10, 2), nullable=True)
    valor_dinheiro = db.Column(db.Numeric(10, 2), nullable=True)
    valor_cartao_credito = db.Column(db.Numeric(10, 2), nullable=True)
    valor_cartao_debito = db.Column(db.Numeric(10, 2), nullable=True)
    valor_pix = db.Column(db.Numeric(10, 2), nullable=True)
    valor_outros = db.Column(db.Numeric(10, 2), nullable=True)
    
    # Controle de sangria e suprimento
    total_sangrias = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    total_suprimentos = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    
    # Status e fechamento
    status = db.Column(db.String(20), nullable=False, default='aberto')  # aberto, fechado
    data_fechamento = db.Column(db.DateTime, nullable=True)
    observacoes_fechamento = db.Column(db.Text, nullable=True)
    diferenca_caixa = db.Column(db.Numeric(10, 2), nullable=True)
    
    # Relacionamentos
    usuario_abertura = db.relationship('User', foreign_keys=[usuario_abertura_id], backref='caixas_abertos')
    usuario_fechamento = db.relationship('User', foreign_keys=[usuario_fechamento_id], backref='caixas_fechados')
    movimentacoes = db.relationship('MovimentacaoCaixa', backref='caixa', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Caixa {self.numero_caixa}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'numero_caixa': self.numero_caixa,
            'usuario_abertura': self.usuario_abertura.username if self.usuario_abertura else None,
            'usuario_fechamento': self.usuario_fechamento.username if self.usuario_fechamento else None,
            'valor_inicial': float(self.valor_inicial),
            'valor_final': float(self.valor_final) if self.valor_final else None,
            'valor_vendas': float(self.valor_vendas) if self.valor_vendas else None,
            'valor_dinheiro': float(self.valor_dinheiro) if self.valor_dinheiro else None,
            'valor_cartao_credito': float(self.valor_cartao_credito) if self.valor_cartao_credito else None,
            'valor_cartao_debito': float(self.valor_cartao_debito) if self.valor_cartao_debito else None,
            'valor_pix': float(self.valor_pix) if self.valor_pix else None,
            'valor_outros': float(self.valor_outros) if self.valor_outros else None,
            'total_sangrias': float(self.total_sangrias),
            'total_suprimentos': float(self.total_suprimentos),
            'status': self.status,
            'data_abertura': self.data_abertura.isoformat() if self.data_abertura else None,
            'data_fechamento': self.data_fechamento.isoformat() if self.data_fechamento else None,
            'diferenca_caixa': float(self.diferenca_caixa) if self.diferenca_caixa else None
        }
    
    def calcular_vendas(self):
        from src.models.venda import Venda
        from decimal import Decimal
        vendas = Venda.query.filter_by(caixa_id=self.id, status='finalizada').all()
        
        self.valor_vendas = sum(Decimal(str(venda.total)) for venda in vendas) or Decimal('0')
        self.valor_dinheiro = sum(Decimal(str(venda.total)) for venda in vendas if venda.forma_pagamento == 'dinheiro') or Decimal('0')
        self.valor_cartao_credito = sum(Decimal(str(venda.total)) for venda in vendas if venda.forma_pagamento == 'cartao_credito') or Decimal('0')
        self.valor_cartao_debito = sum(Decimal(str(venda.total)) for venda in vendas if venda.forma_pagamento == 'cartao_debito') or Decimal('0')
        self.valor_pix = sum(Decimal(str(venda.total)) for venda in vendas if venda.forma_pagamento == 'pix') or Decimal('0')
        self.valor_outros = sum(Decimal(str(venda.total)) for venda in vendas if venda.forma_pagamento == 'outros') or Decimal('0')
    
    def fechar_caixa(self, valor_contado, observacoes=None):
        from decimal import Decimal
        if self.status == 'aberto':
            self.calcular_vendas()
            self.valor_final = Decimal(str(valor_contado))
            self.observacoes_fechamento = observacoes
            self.data_fechamento = datetime.utcnow()
            self.status = 'fechado'
            
            # Calcular diferença - garantir que todos os valores sejam Decimal
            valor_inicial = Decimal(str(self.valor_inicial or 0))
            valor_dinheiro = Decimal(str(self.valor_dinheiro or 0))
            total_suprimentos = Decimal(str(self.total_suprimentos or 0))
            total_sangrias = Decimal(str(self.total_sangrias or 0))
            
            valor_esperado = valor_inicial + valor_dinheiro + total_suprimentos - total_sangrias
            self.diferenca_caixa = self.valor_final - valor_esperado
    
    def pode_vender(self):
        return self.status == 'aberto'


class MovimentacaoCaixa(db.Model):
    __tablename__ = 'movimentacao_caixa'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    caixa_id = db.Column(db.Integer, db.ForeignKey('caixas.id'), nullable=False)
    tipo = db.Column(db.String(20), nullable=False)  # sangria, suprimento, venda, cancelamento
    valor = db.Column(db.Numeric(10, 2), nullable=False)
    descricao = db.Column(db.String(200), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    data_movimentacao = db.Column(db.DateTime, default=datetime.utcnow)
    documento = db.Column(db.String(50), nullable=True)
    
    # Relacionamentos
    usuario = db.relationship('User', backref='movimentacoes_caixa')
    
    def __repr__(self):
        return f'<MovimentacaoCaixa {self.tipo} - {self.valor}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'tipo': self.tipo,
            'valor': float(self.valor),
            'descricao': self.descricao,
            'usuario': self.usuario.username if self.usuario else None,
            'data_movimentacao': self.data_movimentacao.isoformat() if self.data_movimentacao else None,
            'documento': self.documento
        }


class RelatorioVendas(db.Model):
    __tablename__ = 'relatorio_vendas'
    __table_args__ = {'extend_existing': True}
    
    id = db.Column(db.Integer, primary_key=True)
    data_relatorio = db.Column(db.Date, nullable=False)
    tipo_relatorio = db.Column(db.String(20), nullable=False)  # diario, semanal, mensal, anual
    
    # Totais de vendas
    quantidade_vendas = db.Column(db.Integer, default=0)
    valor_total_vendas = db.Column(db.Numeric(10, 2), default=0)
    valor_medio_venda = db.Column(db.Numeric(10, 2), default=0)
    
    # Por forma de pagamento
    vendas_dinheiro = db.Column(db.Numeric(10, 2), default=0)
    vendas_cartao_credito = db.Column(db.Numeric(10, 2), default=0)
    vendas_cartao_debito = db.Column(db.Numeric(10, 2), default=0)
    vendas_pix = db.Column(db.Numeric(10, 2), default=0)
    vendas_outros = db.Column(db.Numeric(10, 2), default=0)
    
    # Produtos
    produto_mais_vendido_id = db.Column(db.Integer, db.ForeignKey('produtos.id'), nullable=True)
    quantidade_produto_mais_vendido = db.Column(db.Integer, default=0)
    
    # Clientes
    total_clientes_atendidos = db.Column(db.Integer, default=0)
    cliente_maior_compra_id = db.Column(db.Integer, db.ForeignKey('clientes.id'), nullable=True)
    valor_maior_compra = db.Column(db.Numeric(10, 2), default=0)
    
    # Vendedores
    vendedor_mais_vendas_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    vendas_vendedor_destaque = db.Column(db.Integer, default=0)
    
    # Timestamps
    data_geracao = db.Column(db.DateTime, default=datetime.utcnow)
    usuario_geracao_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relacionamentos
    produto_mais_vendido = db.relationship('Produto', foreign_keys=[produto_mais_vendido_id])
    cliente_maior_compra = db.relationship('Cliente', foreign_keys=[cliente_maior_compra_id])
    vendedor_mais_vendas = db.relationship('User', foreign_keys=[vendedor_mais_vendas_id])
    usuario_geracao = db.relationship('User', foreign_keys=[usuario_geracao_id], backref='relatorios_gerados')
    
    def __repr__(self):
        return f'<RelatorioVendas {self.tipo_relatorio} - {self.data_relatorio}>'
    
    def to_dict(self):
        return {
            'id': self.id,
            'data_relatorio': self.data_relatorio.isoformat() if self.data_relatorio else None,
            'tipo_relatorio': self.tipo_relatorio,
            'quantidade_vendas': self.quantidade_vendas,
            'valor_total_vendas': float(self.valor_total_vendas),
            'valor_medio_venda': float(self.valor_medio_venda),
            'vendas_dinheiro': float(self.vendas_dinheiro),
            'vendas_cartao_credito': float(self.vendas_cartao_credito),
            'vendas_cartao_debito': float(self.vendas_cartao_debito),
            'vendas_pix': float(self.vendas_pix),
            'vendas_outros': float(self.vendas_outros),
            'produto_mais_vendido': self.produto_mais_vendido.nome if self.produto_mais_vendido else None,
            'quantidade_produto_mais_vendido': self.quantidade_produto_mais_vendido,
            'total_clientes_atendidos': self.total_clientes_atendidos,
            'cliente_maior_compra': self.cliente_maior_compra.nome if self.cliente_maior_compra else None,
            'valor_maior_compra': float(self.valor_maior_compra),
            'vendedor_mais_vendas': self.vendedor_mais_vendas.username if self.vendedor_mais_vendas else None,
            'vendas_vendedor_destaque': self.vendas_vendedor_destaque,
            'data_geracao': self.data_geracao.isoformat() if self.data_geracao else None
        }

