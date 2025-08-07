from flask import Blueprint, request, jsonify, session
from src.models.user import db, User, LogAuditoria
from src.models.produto import Produto, Categoria, MovimentacaoEstoque
from src.models.venda import Venda, ItemVenda
from src.models.caixa import Caixa, MovimentacaoCaixa
from src.routes.auth import login_required, permission_required
from datetime import datetime, date, timedelta
from sqlalchemy import func, and_, or_, desc, asc
from collections import defaultdict
import json

relatorios_bp = Blueprint('relatorios', __name__)

@relatorios_bp.route('/relatorios/vendas', methods=['GET'])
@login_required
@permission_required('relatorios')
def relatorio_vendas():
    try:
        # Parâmetros de filtro
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        vendedor_id = request.args.get('vendedor_id')
        forma_pagamento = request.args.get('forma_pagamento')
        cliente_id = request.args.get('cliente_id')
        
        # Query base
        query = Venda.query.filter(Venda.status == 'finalizada')
        
        # Aplicar filtros
        if data_inicio:
            data_inicio = datetime.strptime(data_inicio, '%Y-%m-%d').date()
            query = query.filter(func.date(Venda.data_finalizacao) >= data_inicio)
        
        if data_fim:
            data_fim = datetime.strptime(data_fim, '%Y-%m-%d').date()
            query = query.filter(func.date(Venda.data_finalizacao) <= data_fim)
        
        if vendedor_id:
            query = query.filter(Venda.vendedor_id == vendedor_id)
        
        if forma_pagamento:
            query = query.filter(Venda.forma_pagamento == forma_pagamento)
        
        if cliente_id:
            query = query.filter(Venda.cliente_id == cliente_id)
        
        # Executar query
        vendas = query.order_by(desc(Venda.data_finalizacao)).all()
        
        # Calcular totais
        total_vendas = sum(v.total for v in vendas)
        total_desconto = sum(v.desconto_valor for v in vendas)
        quantidade_vendas = len(vendas)
        ticket_medio = total_vendas / quantidade_vendas if quantidade_vendas > 0 else 0
        
        # Agrupar por forma de pagamento
        vendas_por_pagamento = defaultdict(lambda: {'quantidade': 0, 'valor': 0})
        for venda in vendas:
            vendas_por_pagamento[venda.forma_pagamento]['quantidade'] += 1
            vendas_por_pagamento[venda.forma_pagamento]['valor'] += venda.total
        
        # Agrupar por vendedor
        vendas_por_vendedor = defaultdict(lambda: {'quantidade': 0, 'valor': 0, 'nome': ''})
        for venda in vendas:
            vendedor_id = venda.vendedor_id
            vendas_por_vendedor[vendedor_id]['quantidade'] += 1
            vendas_por_vendedor[vendedor_id]['valor'] += venda.total
            vendas_por_vendedor[vendedor_id]['nome'] = venda.vendedor.nome_completo
        
        # Agrupar por dia
        vendas_por_dia = defaultdict(lambda: {'quantidade': 0, 'valor': 0})
        for venda in vendas:
            dia = venda.data_finalizacao.date().isoformat()
            vendas_por_dia[dia]['quantidade'] += 1
            vendas_por_dia[dia]['valor'] += venda.total
        
        return jsonify({
            'vendas': [{
                'id': v.id,
                'numero_venda': v.numero_venda or f'V{v.id:06d}',
                'data_finalizacao': v.data_finalizacao.isoformat() if v.data_finalizacao else v.data_venda.isoformat(),
                'vendedor': v.vendedor.nome_completo if v.vendedor else 'Sistema',
                'cliente': v.cliente.nome if v.cliente else 'Cliente Avulso',
                'forma_pagamento': v.forma_pagamento or 'dinheiro',
                'subtotal': float(v.subtotal or 0),
                'desconto_valor': float(v.desconto_valor or 0),
                'total': float(v.total or 0),
                'quantidade_itens': len(v.itens) if v.itens else 0
            } for v in vendas],
            'total_vendido': float(total_vendas),
            'resumo': {
                'total_vendas': float(total_vendas),
                'total_desconto': float(total_desconto),
                'quantidade_vendas': quantidade_vendas,
                'ticket_medio': float(ticket_medio),
                'vendas_por_pagamento': dict(vendas_por_pagamento),
                'vendas_por_vendedor': dict(vendas_por_vendedor),
                'vendas_por_dia': dict(vendas_por_dia)
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao gerar relatório de vendas: {str(e)}'}), 500

@relatorios_bp.route('/relatorios/produtos', methods=['GET'])
@login_required
@permission_required('relatorios')
def relatorio_produtos():
    try:
        # Parâmetros de filtro
        categoria_id = request.args.get('categoria_id')
        estoque_baixo = request.args.get('estoque_baixo', 'false').lower() == 'true'
        mais_vendidos = request.args.get('mais_vendidos', 'false').lower() == 'true'
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        
        # Query base para produtos
        query = Produto.query.filter(Produto.ativo == True)
        
        if categoria_id:
            query = query.filter(Produto.categoria_id == categoria_id)
        
        if estoque_baixo:
            query = query.filter(Produto.estoque_atual <= Produto.estoque_minimo)
        
        produtos = query.all()
        
        # Calcular vendas por produto
        vendas_query = db.session.query(
            ItemVenda.produto_id,
            func.sum(ItemVenda.quantidade).label('quantidade_vendida'),
            func.sum(ItemVenda.total).label('valor_vendido'),
            func.count(ItemVenda.id).label('numero_vendas')
        ).join(Venda).filter(Venda.status == 'finalizada')
        
        if data_inicio:
            data_inicio = datetime.strptime(data_inicio, '%Y-%m-%d').date()
            vendas_query = vendas_query.filter(func.date(Venda.data_finalizacao) >= data_inicio)
        
        if data_fim:
            data_fim = datetime.strptime(data_fim, '%Y-%m-%d').date()
            vendas_query = vendas_query.filter(func.date(Venda.data_finalizacao) <= data_fim)
        
        vendas_por_produto = vendas_query.group_by(ItemVenda.produto_id).all()
        
        # Criar dicionário de vendas
        vendas_dict = {v.produto_id: v for v in vendas_por_produto}
        
        # Montar resultado
        resultado = []
        for produto in produtos:
            venda_info = vendas_dict.get(produto.id)
            
            produto_data = {
                'id': produto.id,
                'nome': produto.nome,
                'codigo_barras': produto.codigo_barras,
                'categoria': produto.categoria.nome if produto.categoria else 'Sem categoria',
                'preco_custo': float(produto.preco_custo),
                'preco_venda': float(produto.preco_venda),
                'estoque_atual': produto.estoque_atual,
                'estoque_minimo': produto.estoque_minimo,
                'estoque_maximo': produto.estoque_maximo,
                'margem_lucro': float(produto.margem_lucro) if produto.margem_lucro else 0,
                'quantidade_vendida': int(venda_info.quantidade_vendida) if venda_info else 0,
                'valor_vendido': float(venda_info.valor_vendido) if venda_info else 0,
                'numero_vendas': int(venda_info.numero_vendas) if venda_info else 0,
                'giro_estoque': (int(venda_info.quantidade_vendida) / produto.estoque_atual) if venda_info and produto.estoque_atual > 0 else 0
            }
            
            resultado.append(produto_data)
        
        # Ordenar se solicitado
        if mais_vendidos:
            resultado.sort(key=lambda x: x['quantidade_vendida'], reverse=True)
        
        # Calcular totais
        total_produtos = len(resultado)
        produtos_estoque_baixo = len([p for p in resultado if p['estoque_atual'] <= p['estoque_minimo']])
        valor_total_estoque = sum(p['preco_custo'] * p['estoque_atual'] for p in resultado)
        
        return jsonify({
            'produtos': resultado,
            'resumo': {
                'total_produtos': total_produtos,
                'produtos_estoque_baixo': produtos_estoque_baixo,
                'valor_total_estoque': float(valor_total_estoque),
                'produtos_sem_venda': len([p for p in resultado if p['quantidade_vendida'] == 0])
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao gerar relatório de produtos: {str(e)}'}), 500

@relatorios_bp.route('/relatorios/financeiro', methods=['GET'])
@login_required
@permission_required('relatorios')
def relatorio_financeiro():
    try:
        # Parâmetros de filtro
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        
        # Definir período padrão (último mês)
        if not data_inicio:
            data_inicio = (datetime.now() - timedelta(days=30)).date()
        else:
            data_inicio = datetime.strptime(data_inicio, '%Y-%m-%d').date()
        
        if not data_fim:
            data_fim = datetime.now().date()
        else:
            data_fim = datetime.strptime(data_fim, '%Y-%m-%d').date()
        
        # Vendas no período
        vendas = Venda.query.filter(
            Venda.status == 'finalizada',
            func.date(Venda.data_finalizacao) >= data_inicio,
            func.date(Venda.data_finalizacao) <= data_fim
        ).all()
        
        # Calcular receitas
        receita_bruta = sum(v.subtotal for v in vendas)
        descontos = sum(v.desconto_valor for v in vendas)
        receita_liquida = sum(v.total for v in vendas)
        
        # Calcular custos (baseado no preço de custo dos produtos vendidos)
        custo_produtos = 0
        for venda in vendas:
            for item in venda.itens:
                custo_produtos += item.produto.preco_custo * item.quantidade
        
        # Lucro bruto
        lucro_bruto = receita_liquida - custo_produtos
        margem_lucro = (lucro_bruto / receita_liquida * 100) if receita_liquida > 0 else 0
        
        # Vendas por forma de pagamento
        vendas_por_forma = defaultdict(lambda: {'quantidade': 0, 'valor': 0})
        for venda in vendas:
            vendas_por_forma[venda.forma_pagamento]['quantidade'] += 1
            vendas_por_forma[venda.forma_pagamento]['valor'] += venda.total
        
        # Vendas por dia
        vendas_por_dia = defaultdict(lambda: {'quantidade': 0, 'valor': 0, 'lucro': 0})
        for venda in vendas:
            dia = venda.data_finalizacao.date().isoformat()
            vendas_por_dia[dia]['quantidade'] += 1
            vendas_por_dia[dia]['valor'] += venda.total
            
            # Calcular lucro do dia
            custo_dia = sum(item.produto.preco_custo * item.quantidade for item in venda.itens)
            vendas_por_dia[dia]['lucro'] += venda.total - custo_dia
        
        # Produtos mais lucrativos
        produtos_lucro = defaultdict(lambda: {'nome': '', 'quantidade': 0, 'receita': 0, 'custo': 0, 'lucro': 0})
        for venda in vendas:
            for item in venda.itens:
                produto_id = item.produto_id
                produtos_lucro[produto_id]['nome'] = item.produto.nome
                produtos_lucro[produto_id]['quantidade'] += item.quantidade
                produtos_lucro[produto_id]['receita'] += item.total
                produtos_lucro[produto_id]['custo'] += item.produto.preco_custo * item.quantidade
                produtos_lucro[produto_id]['lucro'] = produtos_lucro[produto_id]['receita'] - produtos_lucro[produto_id]['custo']
        
        # Ordenar produtos por lucro
        produtos_lucro_list = sorted(
            [dict(id=k, **v) for k, v in produtos_lucro.items()],
            key=lambda x: x['lucro'],
            reverse=True
        )[:10]  # Top 10
        
        # Movimentações de caixa no período
        movimentacoes = MovimentacaoCaixa.query.filter(
            func.date(MovimentacaoCaixa.data_movimentacao) >= data_inicio,
            func.date(MovimentacaoCaixa.data_movimentacao) <= data_fim
        ).all()
        
        total_suprimentos = sum(m.valor for m in movimentacoes if m.tipo == 'suprimento')
        total_sangrias = sum(m.valor for m in movimentacoes if m.tipo == 'sangria')
        
        return jsonify({
            'periodo': {
                'data_inicio': data_inicio.isoformat(),
                'data_fim': data_fim.isoformat()
            },
            'receitas': {
                'receita_bruta': float(receita_bruta),
                'descontos': float(descontos),
                'receita_liquida': float(receita_liquida)
            },
            'custos': {
                'custo_produtos': float(custo_produtos),
                'total_sangrias': float(total_sangrias)
            },
            'lucro': {
                'lucro_bruto': float(lucro_bruto),
                'margem_lucro': float(margem_lucro)
            },
            'vendas_por_forma': dict(vendas_por_forma),
            'vendas_por_dia': dict(vendas_por_dia),
            'produtos_mais_lucrativos': produtos_lucro_list,
            'movimentacoes_caixa': {
                'total_suprimentos': float(total_suprimentos),
                'total_sangrias': float(total_sangrias)
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao gerar relatório financeiro: {str(e)}'}), 500

@relatorios_bp.route('/relatorios/estoque', methods=['GET'])
@login_required
@permission_required('relatorios')
def relatorio_estoque():
    try:
        # Produtos com estoque baixo
        produtos_estoque_baixo = Produto.query.filter(
            Produto.ativo == True,
            Produto.estoque_atual <= Produto.estoque_minimo
        ).all()
        
        # Produtos sem movimento (sem vendas nos últimos 30 dias)
        data_limite = datetime.now() - timedelta(days=30)
        produtos_com_movimento = db.session.query(ItemVenda.produto_id).join(Venda).filter(
            Venda.status == 'finalizada',
            Venda.data_finalizacao >= data_limite
        ).distinct().subquery()
        
        produtos_sem_movimento = Produto.query.filter(
            Produto.ativo == True,
            ~Produto.id.in_(produtos_com_movimento)
        ).all()
        
        # Movimentações de estoque recentes
        movimentacoes_recentes = MovimentacaoEstoque.query.order_by(
            desc(MovimentacaoEstoque.data_movimentacao)
        ).limit(50).all()
        
        # Valor total do estoque
        valor_total_estoque = db.session.query(
            func.sum(Produto.preco_custo * Produto.estoque_atual)
        ).filter(Produto.ativo == True).scalar() or 0
        
        # Produtos mais vendidos (últimos 30 dias)
        produtos_mais_vendidos = db.session.query(
            ItemVenda.produto_id,
            Produto.nome,
            func.sum(ItemVenda.quantidade).label('quantidade_vendida')
        ).join(Produto).join(Venda).filter(
            Venda.status == 'finalizada',
            Venda.data_finalizacao >= data_limite
        ).group_by(ItemVenda.produto_id, Produto.nome).order_by(
            desc('quantidade_vendida')
        ).limit(10).all()
        
        return jsonify({
            'produtos_estoque_baixo': [{
                'id': p.id,
                'nome': p.nome,
                'estoque_atual': p.estoque_atual,
                'estoque_minimo': p.estoque_minimo,
                'categoria': p.categoria.nome if p.categoria else 'Sem categoria'
            } for p in produtos_estoque_baixo],
            'produtos_sem_movimento': [{
                'id': p.id,
                'nome': p.nome,
                'estoque_atual': p.estoque_atual,
                'valor_estoque': float(p.preco_custo * p.estoque_atual),
                'categoria': p.categoria.nome if p.categoria else 'Sem categoria'
            } for p in produtos_sem_movimento],
            'movimentacoes_recentes': [{
                'id': m.id,
                'produto_nome': m.produto.nome,
                'tipo': m.tipo,
                'quantidade': m.quantidade,
                'data_movimentacao': m.data_movimentacao.isoformat(),
                'observacoes': m.observacoes,
                'usuario': m.usuario.nome_completo
            } for m in movimentacoes_recentes],
            'produtos_mais_vendidos': [{
                'produto_id': p.produto_id,
                'nome': p.nome,
                'quantidade_vendida': int(p.quantidade_vendida)
            } for p in produtos_mais_vendidos],
            'resumo': {
                'valor_total_estoque': float(valor_total_estoque),
                'produtos_estoque_baixo': len(produtos_estoque_baixo),
                'produtos_sem_movimento': len(produtos_sem_movimento),
                'total_produtos_ativos': Produto.query.filter(Produto.ativo == True).count()
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao gerar relatório de estoque: {str(e)}'}), 500

@relatorios_bp.route('/relatorios/dashboard', methods=['GET'])
@login_required
def dashboard_resumo():
    try:
        hoje = datetime.now().date()
        inicio_mes = hoje.replace(day=1)
        
        # Vendas de hoje
        vendas_hoje = Venda.query.filter(
            Venda.status == 'finalizada',
            func.date(Venda.data_finalizacao) == hoje
        ).all()
        
        # Vendas do mês
        vendas_mes = Venda.query.filter(
            Venda.status == 'finalizada',
            func.date(Venda.data_finalizacao) >= inicio_mes
        ).all()
        
        # Status do caixa
        caixa_aberto = Caixa.query.filter(
            Caixa.data_fechamento.is_(None)
        ).first()
        
        # Produtos com estoque baixo
        produtos_estoque_baixo = Produto.query.filter(
            Produto.ativo == True,
            Produto.estoque_atual <= Produto.estoque_minimo
        ).count()
        
        # Últimas vendas
        ultimas_vendas = Venda.query.filter(
            Venda.status == 'finalizada'
        ).order_by(desc(Venda.data_finalizacao)).limit(5).all()
        
        return jsonify({
            'resumo': {
                'vendas_hoje': {
                    'quantidade': len(vendas_hoje),
                    'valor': float(sum(v.total for v in vendas_hoje))
                },
                'vendas_mes': {
                    'quantidade': len(vendas_mes),
                    'valor': float(sum(v.total for v in vendas_mes))
                },
                'caixa': {
                    'aberto': caixa_aberto is not None,
                    'numero': caixa_aberto.numero_caixa if caixa_aberto else None,
                    'valor_inicial': float(caixa_aberto.valor_inicial) if caixa_aberto else 0
                },
                'alertas': {
                    'produtos_estoque_baixo': produtos_estoque_baixo
                }
            },
            'ultimas_vendas': [{
                'id': v.id,
                'numero_venda': v.numero_venda,
                'data_finalizacao': v.data_finalizacao.isoformat(),
                'vendedor': v.vendedor.nome_completo,
                'total': float(v.total),
                'forma_pagamento': v.forma_pagamento
            } for v in ultimas_vendas]
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao carregar dashboard: {str(e)}'}), 500

@relatorios_bp.route('/relatorios/vendas/exportar', methods=['GET'])
@login_required
@permission_required('relatorios')
def exportar_vendas():
    try:
        from flask import Response, make_response
        import csv
        from io import StringIO
        
        # Parâmetros de filtro
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        formato = request.args.get('formato', 'csv')  # csv ou excel
        
        # Query base
        query = Venda.query.filter(Venda.status == 'finalizada')
        
        # Aplicar filtros
        if data_inicio:
            data_inicio = datetime.strptime(data_inicio, '%Y-%m-%d').date()
            query = query.filter(func.date(Venda.data_finalizacao) >= data_inicio)
        
        if data_fim:
            data_fim = datetime.strptime(data_fim, '%Y-%m-%d').date()
            query = query.filter(func.date(Venda.data_finalizacao) <= data_fim)
        
        # Executar query
        vendas = query.order_by(desc(Venda.data_finalizacao)).all()
        
        # Preparar dados para exportação
        dados = []
        for v in vendas:
            dados.append({
                'Número da Venda': v.numero_venda or f'V{v.id:06d}',
                'Data': v.data_finalizacao.strftime('%d/%m/%Y %H:%M') if v.data_finalizacao else v.data_venda.strftime('%d/%m/%Y %H:%M'),
                'Vendedor': v.vendedor.nome_completo if v.vendedor else 'Sistema',
                'Cliente': v.cliente.nome if v.cliente else 'Cliente Avulso',
                'Forma Pagamento': v.forma_pagamento or 'dinheiro',
                'Subtotal': f'{float(v.subtotal or 0):.2f}',
                'Desconto': f'{float(v.desconto_valor or 0):.2f}',
                'Total': f'{float(v.total or 0):.2f}',
                'Qtd Itens': len(v.itens) if v.itens else 0
            })
        
        if formato == 'excel':
            # Para Excel, vamos criar um CSV com separador de ponto e vírgula
            # que pode ser aberto no Excel
            output = StringIO()
            fieldnames = dados[0].keys() if dados else []
            
            # Cabeçalho
            output.write(';'.join(fieldnames) + '\n')
            
            # Dados
            for linha in dados:
                valores = []
                for campo in fieldnames:
                    valor = str(linha[campo]).replace(';', ',')  # Escapar ponto e vírgula
                    valores.append(valor)
                output.write(';'.join(valores) + '\n')
            
            response = make_response(output.getvalue().encode('utf-8'))
            response.headers['Content-Type'] = 'text/csv; charset=utf-8'
            response.headers['Content-Disposition'] = f'attachment; filename=relatorio_vendas_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            
            return response
            
        else:
            # Exportar como CSV normal
            output = StringIO()
            if dados:
                writer = csv.DictWriter(output, fieldnames=dados[0].keys())
                writer.writeheader()
                writer.writerows(dados)
            
            response = make_response(output.getvalue())
            response.headers['Content-Type'] = 'text/csv; charset=utf-8'
            response.headers['Content-Disposition'] = f'attachment; filename=relatorio_vendas_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            
            return response
            
    except Exception as e:
        return jsonify({'error': f'Erro ao exportar relatório: {str(e)}'}), 500

