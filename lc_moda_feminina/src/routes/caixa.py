from flask import Blueprint, request, jsonify, session
from src.models.user import db, User, LogAuditoria
from src.models.caixa import Caixa, MovimentacaoCaixa, RelatorioVendas
from src.models.venda import Venda
from src.routes.auth import login_required, permission_required
from datetime import datetime, date, timedelta
from sqlalchemy import func, and_
from collections import defaultdict
import json

caixa_bp = Blueprint('caixa', __name__)

@caixa_bp.route('/caixa/status', methods=['GET'])
@login_required
@permission_required('caixa')
def status_caixa():
    try:
        caixa_aberto = Caixa.query.filter_by(status='aberto').first()
        
        if caixa_aberto:
            # Calcular vendas do caixa atual
            caixa_aberto.calcular_vendas()
            
            return jsonify({
                'caixa_aberto': True,
                'caixa': caixa_aberto.to_dict()
            }), 200
        else:
            return jsonify({
                'caixa_aberto': False,
                'caixa': None
            }), 200
            
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@caixa_bp.route('/caixa/abrir', methods=['POST'])
@login_required
@permission_required('caixa')
def abrir_caixa():
    try:
        # Verificar se já há caixa aberto
        caixa_aberto = Caixa.query.filter_by(status='aberto').first()
        if caixa_aberto:
            return jsonify({'error': 'Já existe um caixa aberto'}), 400
        
        data = request.get_json()
        if not data:
            data = {}
        valor_inicial = float(data.get('valor_inicial', 0))
        observacoes = data.get('observacoes', '')
        
        if valor_inicial < 0:
            return jsonify({'error': 'Valor inicial não pode ser negativo'}), 400
        
        # Gerar número do caixa
        hoje = date.today()
        ultimo_numero = db.session.query(func.max(Caixa.id)).scalar() or 0
        numero_caixa = f"CX{hoje.strftime('%Y%m%d')}{ultimo_numero + 1:03d}"
        
        caixa = Caixa(
            numero_caixa=numero_caixa,
            usuario_abertura_id=session['user_id'],
            valor_inicial=valor_inicial,
            observacoes_abertura=observacoes
        )
        
        db.session.add(caixa)
        db.session.flush()
        
        # Registrar movimentação de abertura
        if valor_inicial > 0:
            movimentacao = MovimentacaoCaixa(
                caixa_id=caixa.id,
                tipo='suprimento',
                valor=valor_inicial,
                descricao='Abertura de caixa',
                usuario_id=session['user_id']
            )
            db.session.add(movimentacao)
        
        db.session.commit()
        
        # Log da abertura
        log = LogAuditoria(
            usuario_id=session['user_id'],
            acao='abrir_caixa',
            tabela='caixas',
            registro_id=caixa.id,
            dados_novos=json.dumps(caixa.to_dict()),
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Caixa aberto com sucesso',
            'caixa': caixa.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@caixa_bp.route('/caixa/fechar', methods=['POST'])
@login_required
@permission_required('caixa')
def fechar_caixa():
    try:
        caixa_aberto = Caixa.query.filter_by(status='aberto').first()
        if not caixa_aberto:
            return jsonify({'error': 'Não há caixa aberto'}), 400
        
        data = request.get_json()
        if not data:
            data = {}
        valor_contado = data.get('valor_contado')
        observacoes = data.get('observacoes', '')
        
        if valor_contado is None:
            return jsonify({'error': 'Valor contado é obrigatório'}), 400
        
        if valor_contado < 0:
            return jsonify({'error': 'Valor contado não pode ser negativo'}), 400
        
        # Verificar permissão para fechar caixa
        user = User.query.get(session['user_id'])
        if user.perfil == 'vendedor':
            return jsonify({'error': 'Vendedores não podem fechar caixa'}), 403
        
        caixa_aberto.usuario_fechamento_id = session['user_id']
        caixa_aberto.fechar_caixa(valor_contado, observacoes)
        
        db.session.commit()
        
        # Log do fechamento
        log = LogAuditoria(
            usuario_id=session['user_id'],
            acao='fechar_caixa',
            tabela='caixas',
            registro_id=caixa_aberto.id,
            dados_novos=json.dumps(caixa_aberto.to_dict()),
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Caixa fechado com sucesso',
            'caixa': caixa_aberto.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@caixa_bp.route('/caixa/sangria', methods=['POST'])
@login_required
@permission_required('caixa')
def realizar_sangria():
    try:
        caixa_aberto = Caixa.query.filter_by(status='aberto').first()
        if not caixa_aberto:
            return jsonify({'error': 'Não há caixa aberto'}), 400
        
        data = request.get_json()
        if not data:
            data = {}
        valor = data.get('valor')
        descricao = data.get('descricao', 'Sangria')
        
        if not valor or valor <= 0:
            return jsonify({'error': 'Valor deve ser maior que zero'}), 400
        
        # Verificar se há dinheiro suficiente
        from decimal import Decimal
        valor_inicial = Decimal(str(caixa_aberto.valor_inicial or 0))
        valor_dinheiro = Decimal(str(caixa_aberto.valor_dinheiro or 0))
        total_suprimentos = Decimal(str(caixa_aberto.total_suprimentos or 0))
        total_sangrias = Decimal(str(caixa_aberto.total_sangrias or 0))
        
        valor_disponivel = valor_inicial + valor_dinheiro + total_suprimentos - total_sangrias
        if Decimal(str(valor)) > valor_disponivel:
            return jsonify({'error': 'Valor insuficiente em caixa'}), 400
        
        # Registrar sangria
        movimentacao = MovimentacaoCaixa(
            caixa_id=caixa_aberto.id,
            tipo='sangria',
            valor=valor,
            descricao=descricao,
            usuario_id=session['user_id']
        )
        
        from decimal import Decimal
        caixa_aberto.total_sangrias = (caixa_aberto.total_sangrias or Decimal('0')) + Decimal(str(valor))
        
        db.session.add(movimentacao)
        db.session.commit()
        
        return jsonify({
            'message': 'Sangria realizada com sucesso',
            'movimentacao': movimentacao.to_dict(),
            'caixa': caixa_aberto.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@caixa_bp.route('/caixa/suprimento', methods=['POST'])
@login_required
@permission_required('caixa')
def realizar_suprimento():
    try:
        caixa_aberto = Caixa.query.filter_by(status='aberto').first()
        if not caixa_aberto:
            return jsonify({'error': 'Não há caixa aberto'}), 400
        
        data = request.get_json()
        if not data:
            data = {}
        valor = data.get('valor')
        descricao = data.get('descricao', 'Suprimento')
        
        if not valor or valor <= 0:
            return jsonify({'error': 'Valor deve ser maior que zero'}), 400
        
        # Registrar suprimento
        movimentacao = MovimentacaoCaixa(
            caixa_id=caixa_aberto.id,
            tipo='suprimento',
            valor=valor,
            descricao=descricao,
            usuario_id=session['user_id']
        )
        
        from decimal import Decimal
        caixa_aberto.total_suprimentos = (caixa_aberto.total_suprimentos or Decimal('0')) + Decimal(str(valor))
        
        db.session.add(movimentacao)
        db.session.commit()
        
        return jsonify({
            'message': 'Suprimento realizado com sucesso',
            'movimentacao': movimentacao.to_dict(),
            'caixa': caixa_aberto.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@caixa_bp.route('/caixa/movimentacoes', methods=['GET'])
@login_required
@permission_required('caixa')
def listar_movimentacoes():
    try:
        caixa_id = request.args.get('caixa_id', type=int)
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        tipo = request.args.get('tipo')
        
        query = MovimentacaoCaixa.query
        
        if caixa_id:
            query = query.filter(MovimentacaoCaixa.caixa_id == caixa_id)
        
        if data_inicio:
            query = query.filter(MovimentacaoCaixa.data_movimentacao >= datetime.fromisoformat(data_inicio))
        
        if data_fim:
            query = query.filter(MovimentacaoCaixa.data_movimentacao <= datetime.fromisoformat(data_fim))
        
        if tipo:
            query = query.filter(MovimentacaoCaixa.tipo == tipo)
        
        movimentacoes = query.order_by(MovimentacaoCaixa.data_movimentacao.desc()).all()
        
        return jsonify({
            'movimentacoes': [mov.to_dict() for mov in movimentacoes]
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@caixa_bp.route('/caixa/historico', methods=['GET'])
@login_required
@permission_required('caixa')
def historico_caixas():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        
        query = Caixa.query.filter(Caixa.status == 'fechado')
        
        if data_inicio:
            query = query.filter(Caixa.data_abertura >= datetime.fromisoformat(data_inicio))
        
        if data_fim:
            query = query.filter(Caixa.data_abertura <= datetime.fromisoformat(data_fim))
        
        caixas = query.order_by(Caixa.data_abertura.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'caixas': [caixa.to_dict() for caixa in caixas.items],
            'total': caixas.total,
            'pages': caixas.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@caixa_bp.route('/relatorios/vendas-diario', methods=['GET'])
@login_required
@permission_required('relatorios')
def relatorio_vendas_diario():
    try:
        data_relatorio = request.args.get('data', date.today().isoformat())
        data_obj = datetime.strptime(data_relatorio, '%Y-%m-%d').date()
        
        # Buscar vendas do dia
        vendas = Venda.query.filter(
            and_(
                func.date(Venda.data_venda) == data_obj,
                Venda.status == 'finalizada'
            )
        ).all()
        
        # Calcular estatísticas
        quantidade_vendas = len(vendas)
        valor_total = sum(venda.total for venda in vendas)
        valor_medio = valor_total / quantidade_vendas if quantidade_vendas > 0 else 0
        
        # Por forma de pagamento
        vendas_dinheiro = sum(venda.total for venda in vendas if venda.forma_pagamento == 'dinheiro')
        vendas_cartao_credito = sum(venda.total for venda in vendas if venda.forma_pagamento == 'cartao_credito')
        vendas_cartao_debito = sum(venda.total for venda in vendas if venda.forma_pagamento == 'cartao_debito')
        vendas_pix = sum(venda.total for venda in vendas if venda.forma_pagamento == 'pix')
        vendas_outros = sum(venda.total for venda in vendas if venda.forma_pagamento == 'outros')
        
        # Produtos mais vendidos
        from collections import defaultdict
        produtos_vendidos = defaultdict(int)
        for venda in vendas:
            for item in venda.itens:
                produtos_vendidos[item.produto.nome] += item.quantidade
        
        produto_mais_vendido = max(produtos_vendidos.items(), key=lambda x: x[1]) if produtos_vendidos else ('Nenhum', 0)
        
        # Vendedores
        vendedores_vendas = defaultdict(int)
        for venda in vendas:
            vendedores_vendas[venda.vendedor.username] += 1
        
        vendedor_destaque = max(vendedores_vendas.items(), key=lambda x: x[1]) if vendedores_vendas else ('Nenhum', 0)
        
        relatorio = {
            'data_relatorio': data_relatorio,
            'tipo_relatorio': 'diario',
            'quantidade_vendas': quantidade_vendas,
            'valor_total_vendas': float(valor_total),
            'valor_medio_venda': float(valor_medio),
            'vendas_dinheiro': float(vendas_dinheiro),
            'vendas_cartao_credito': float(vendas_cartao_credito),
            'vendas_cartao_debito': float(vendas_cartao_debito),
            'vendas_pix': float(vendas_pix),
            'vendas_outros': float(vendas_outros),
            'produto_mais_vendido': produto_mais_vendido[0],
            'quantidade_produto_mais_vendido': produto_mais_vendido[1],
            'vendedor_destaque': vendedor_destaque[0],
            'vendas_vendedor_destaque': vendedor_destaque[1],
            'vendas_detalhadas': [venda.to_dict() for venda in vendas]
        }
        
        return jsonify({'relatorio': relatorio}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@caixa_bp.route('/relatorios/vendas-periodo', methods=['GET'])
@login_required
@permission_required('relatorios')
def relatorio_vendas_periodo():
    try:
        data_inicio = request.args.get('data_inicio', (date.today() - timedelta(days=30)).isoformat())
        data_fim = request.args.get('data_fim', date.today().isoformat())
        
        data_inicio_obj = datetime.strptime(data_inicio, '%Y-%m-%d').date()
        data_fim_obj = datetime.strptime(data_fim, '%Y-%m-%d').date()
        
        # Buscar vendas do período
        vendas = Venda.query.filter(
            and_(
                func.date(Venda.data_venda) >= data_inicio_obj,
                func.date(Venda.data_venda) <= data_fim_obj,
                Venda.status == 'finalizada'
            )
        ).all()
        
        # Agrupar vendas por dia
        vendas_por_dia = defaultdict(list)
        for venda in vendas:
            dia = venda.data_venda.date().isoformat()
            vendas_por_dia[dia].append(venda)
        
        # Calcular estatísticas por dia
        estatisticas_diarias = []
        for dia, vendas_dia in vendas_por_dia.items():
            quantidade = len(vendas_dia)
            valor_total = sum(venda.total for venda in vendas_dia)
            
            estatisticas_diarias.append({
                'data': dia,
                'quantidade_vendas': quantidade,
                'valor_total': float(valor_total),
                'valor_medio': float(valor_total / quantidade) if quantidade > 0 else 0
            })
        
        # Estatísticas gerais do período
        quantidade_total = len(vendas)
        valor_total_periodo = sum(venda.total for venda in vendas)
        valor_medio_periodo = valor_total_periodo / quantidade_total if quantidade_total > 0 else 0
        
        relatorio = {
            'data_inicio': data_inicio,
            'data_fim': data_fim,
            'tipo_relatorio': 'periodo',
            'quantidade_vendas_total': quantidade_total,
            'valor_total_periodo': float(valor_total_periodo),
            'valor_medio_periodo': float(valor_medio_periodo),
            'estatisticas_diarias': sorted(estatisticas_diarias, key=lambda x: x['data']),
            'dias_com_vendas': len(estatisticas_diarias)
        }
        
        return jsonify({'relatorio': relatorio}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@caixa_bp.route('/dashboard/resumo', methods=['GET'])
@login_required
def dashboard_resumo():
    try:
        hoje = date.today()
        
        # Vendas de hoje
        vendas_hoje = Venda.query.filter(
            and_(
                func.date(Venda.data_venda) == hoje,
                Venda.status == 'finalizada'
            )
        ).all()
        
        valor_vendas_hoje = sum(venda.total for venda in vendas_hoje)
        quantidade_vendas_hoje = len(vendas_hoje)
        
        # Vendas do mês
        inicio_mes = hoje.replace(day=1)
        vendas_mes = Venda.query.filter(
            and_(
                func.date(Venda.data_venda) >= inicio_mes,
                Venda.status == 'finalizada'
            )
        ).all()
        
        valor_vendas_mes = sum(venda.total for venda in vendas_mes)
        quantidade_vendas_mes = len(vendas_mes)
        
        # Status do caixa
        caixa_aberto = Caixa.query.filter_by(status='aberto').first()
        
        # Produtos com estoque baixo
        from src.models.produto import Produto
        produtos_estoque_baixo = Produto.query.filter(
            Produto.estoque_atual <= Produto.estoque_minimo,
            Produto.ativo == True
        ).count()
        
        resumo = {
            'vendas_hoje': {
                'quantidade': quantidade_vendas_hoje,
                'valor': float(valor_vendas_hoje)
            },
            'vendas_mes': {
                'quantidade': quantidade_vendas_mes,
                'valor': float(valor_vendas_mes)
            },
            'caixa': {
                'aberto': caixa_aberto is not None,
                'numero': caixa_aberto.numero_caixa if caixa_aberto else None,
                'valor_inicial': float(caixa_aberto.valor_inicial) if caixa_aberto else 0
            },
            'alertas': {
                'produtos_estoque_baixo': produtos_estoque_baixo
            }
        }
        
        return jsonify({'resumo': resumo}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

