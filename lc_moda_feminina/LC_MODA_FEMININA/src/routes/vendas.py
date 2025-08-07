from flask import Blueprint, request, jsonify, session
from src.models.user import db, User, LogAuditoria
from src.models.venda import Venda, ItemVenda, PagamentoVenda, Cliente
from src.models.produto import Produto
from src.models.caixa import Caixa
from src.routes.auth import login_required, permission_required
from datetime import datetime, date
import json
import qrcode
import io
import base64

vendas_bp = Blueprint('vendas', __name__)

@vendas_bp.route('/vendas', methods=['GET'])
@login_required
@permission_required('vendas')
def listar_vendas():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        data_inicio = request.args.get('data_inicio')
        data_fim = request.args.get('data_fim')
        status = request.args.get('status')
        vendedor_id = request.args.get('vendedor_id', type=int)
        cliente_id = request.args.get('cliente_id', type=int)
        
        query = Venda.query
        
        if data_inicio:
            query = query.filter(Venda.data_venda >= datetime.fromisoformat(data_inicio))
        
        if data_fim:
            query = query.filter(Venda.data_venda <= datetime.fromisoformat(data_fim))
        
        if status:
            query = query.filter(Venda.status == status)
        
        if vendedor_id:
            query = query.filter(Venda.vendedor_id == vendedor_id)
        
        if cliente_id:
            query = query.filter(Venda.cliente_id == cliente_id)
        
        vendas = query.order_by(Venda.data_venda.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'vendas': [venda.to_dict() for venda in vendas.items],
            'total': vendas.total,
            'pages': vendas.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@vendas_bp.route('/vendas/<int:venda_id>', methods=['GET'])
@login_required
@permission_required('vendas')
def obter_venda(venda_id):
    try:
        venda = Venda.query.get_or_404(venda_id)
        return jsonify({'venda': venda.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@vendas_bp.route('/vendas/nova', methods=['POST'])
@login_required
@permission_required('vendas')
def criar_venda():
    try:
        # Verificar se há caixa aberto
        caixa_aberto = Caixa.query.filter_by(status='aberto').first()
        if not caixa_aberto:
            return jsonify({'error': 'Não há caixa aberto para realizar vendas'}), 400
        
        data = request.get_json()
        cliente_id = data.get('cliente_id')
        
        # Gerar número da venda de forma mais segura
        # Buscar o maior número de venda existente
        max_numero = db.session.query(
            db.func.max(
                db.func.cast(
                    db.func.substr(Venda.numero_venda, 2), 
                    db.Integer
                )
            )
        ).filter(Venda.numero_venda.like('V%')).scalar() or 0
        
        # Gerar novo número, verificando se já existe
        tentativas = 0
        numero_venda = None
        while tentativas < 10:  # Máximo 10 tentativas para evitar loop infinito
            novo_numero = max_numero + tentativas + 1
            numero_venda_candidato = f"V{novo_numero:06d}"
            
            # Verificar se já existe
            existe = Venda.query.filter_by(numero_venda=numero_venda_candidato).first()
            if not existe:
                numero_venda = numero_venda_candidato
                break
            
            tentativas += 1
        
        if not numero_venda:
            # Se não conseguiu gerar após 10 tentativas, usar timestamp
            import time
            numero_venda = f"V{int(time.time())}"
        
        venda = Venda(
            numero_venda=numero_venda,
            cliente_id=cliente_id,
            vendedor_id=session['user_id'],
            caixa_id=caixa_aberto.id,
            total=0
        )
        
        db.session.add(venda)
        db.session.flush()  # Para obter o ID
        
        db.session.commit()
        
        return jsonify({
            'message': 'Venda criada com sucesso',
            'venda': venda.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@vendas_bp.route('/vendas/<int:venda_id>/itens', methods=['POST'])
@login_required
@permission_required('vendas')
def adicionar_item_venda(venda_id):
    try:
        venda = Venda.query.get_or_404(venda_id)
        
        if venda.status != 'pendente':
            return jsonify({'error': 'Não é possível adicionar itens a uma venda finalizada'}), 400
        
        data = request.get_json()
        produto_id = data.get('produto_id')
        quantidade = data.get('quantidade', 1)
        desconto_item = data.get('desconto_item', 0)
        
        if not produto_id:
            return jsonify({'error': 'Produto é obrigatório'}), 400
        
        produto = Produto.query.get(produto_id)
        if not produto:
            return jsonify({'error': 'Produto não encontrado'}), 404
        
        if not produto.ativo:
            return jsonify({'error': 'Produto inativo'}), 400
        
        if produto.estoque_atual < quantidade:
            return jsonify({'error': 'Estoque insuficiente'}), 400
        
        # Verificar se item já existe na venda
        item_existente = ItemVenda.query.filter_by(
            venda_id=venda_id, 
            produto_id=produto_id
        ).first()
        
        if item_existente:
            item_existente.quantidade += quantidade
            item_existente.calcular_total()
        else:
            item = ItemVenda(
                venda_id=venda_id,
                produto_id=produto_id,
                quantidade=quantidade,
                preco_unitario=produto.preco_final(),
                desconto_item=desconto_item
            )
            item.calcular_total()
            db.session.add(item)
        
        # Recalcular totais da venda
        venda.calcular_totais()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Item adicionado com sucesso',
            'venda': venda.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@vendas_bp.route('/vendas/<int:venda_id>/itens/<int:item_id>', methods=['PUT'])
@login_required
@permission_required('vendas')
def atualizar_item_venda(venda_id, item_id):
    try:
        venda = Venda.query.get_or_404(venda_id)
        item = ItemVenda.query.get_or_404(item_id)
        
        if venda.status != 'pendente':
            return jsonify({'error': 'Não é possível alterar itens de uma venda finalizada'}), 400
        
        if item.venda_id != venda_id:
            return jsonify({'error': 'Item não pertence a esta venda'}), 400
        
        data = request.get_json()
        nova_quantidade = data.get('quantidade')
        novo_desconto = data.get('desconto_item')
        
        if nova_quantidade is not None:
            if item.produto.estoque_atual < nova_quantidade:
                return jsonify({'error': 'Estoque insuficiente'}), 400
            item.quantidade = nova_quantidade
        
        if novo_desconto is not None:
            item.desconto_item = novo_desconto
        
        item.calcular_total()
        venda.calcular_totais()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Item atualizado com sucesso',
            'venda': venda.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@vendas_bp.route('/vendas/<int:venda_id>/itens/<int:item_id>', methods=['DELETE'])
@login_required
@permission_required('vendas')
def remover_item_venda(venda_id, item_id):
    try:
        venda = Venda.query.get_or_404(venda_id)
        item = ItemVenda.query.get_or_404(item_id)
        
        if venda.status != 'pendente':
            return jsonify({'error': 'Não é possível remover itens de uma venda finalizada'}), 400
        
        if item.venda_id != venda_id:
            return jsonify({'error': 'Item não pertence a esta venda'}), 400
        
        db.session.delete(item)
        venda.calcular_totais()
        
        db.session.commit()
        
        return jsonify({
            'message': 'Item removido com sucesso',
            'venda': venda.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@vendas_bp.route('/vendas/<int:venda_id>/desconto', methods=['POST'])
@login_required
@permission_required('vendas')
def aplicar_desconto(venda_id):
    try:
        venda = Venda.query.get_or_404(venda_id)
        
        if venda.status != 'pendente':
            return jsonify({'error': 'Não é possível aplicar desconto a uma venda finalizada'}), 400
        
        data = request.get_json()
        tipo_desconto = data.get('tipo')  # 'valor' ou 'percentual'
        valor_desconto = data.get('valor', 0)
        
        user = User.query.get(session['user_id'])
        limite_desconto = 10  # Pode vir de configuração
        
        if tipo_desconto == 'percentual':
            if user.perfil == 'vendedor' and valor_desconto > limite_desconto:
                return jsonify({'error': f'Desconto máximo permitido: {limite_desconto}%'}), 400
            venda.desconto_percentual = valor_desconto
            venda.desconto_valor = 0
        elif tipo_desconto == 'valor':
            if valor_desconto > venda.subtotal:
                return jsonify({'error': 'Desconto não pode ser maior que o subtotal'}), 400
            venda.desconto_valor = valor_desconto
            venda.desconto_percentual = 0
        
        venda.calcular_totais()
        db.session.commit()
        
        return jsonify({
            'message': 'Desconto aplicado com sucesso',
            'venda': venda.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@vendas_bp.route('/vendas/<int:venda_id>/finalizar', methods=['POST'])
@login_required
@permission_required('vendas')
def finalizar_venda(venda_id):
    try:
        venda = Venda.query.get_or_404(venda_id)
        
        if venda.status != 'pendente':
            return jsonify({'error': 'Venda já foi finalizada'}), 400
        
        if not len(venda.itens):
            return jsonify({'error': 'Não é possível finalizar venda sem itens'}), 400
        
        data = request.get_json()
        forma_pagamento = data.get('forma_pagamento')
        valor_pago = data.get('valor_pago')
        parcelas = data.get('parcelas', 1)
        observacoes = data.get('observacoes')
        
        if not forma_pagamento:
            return jsonify({'error': 'Forma de pagamento é obrigatória'}), 400
        
        venda.forma_pagamento = forma_pagamento
        venda.parcelas = parcelas
        venda.observacoes = observacoes
        
        # Calcular troco para pagamento em dinheiro
        from decimal import Decimal
        if forma_pagamento == 'dinheiro':
            if not valor_pago or Decimal(str(valor_pago)) < Decimal(str(venda.total)):
                return jsonify({'error': 'Valor pago insuficiente'}), 400
            venda.valor_pago = Decimal(str(valor_pago))
            venda.troco = Decimal(str(valor_pago)) - Decimal(str(venda.total))
        else:
            venda.valor_pago = Decimal(str(venda.total))
            venda.troco = Decimal('0')
        
        # Registrar pagamento
        pagamento = PagamentoVenda(
            venda_id=venda.id,
            forma_pagamento=forma_pagamento,
            valor=venda.total,
            parcelas=parcelas,
            status_pagamento='aprovado'
        )
        db.session.add(pagamento)
        
        # Finalizar venda (atualiza estoque)
        venda.finalizar_venda()
        
        # Atualizar estatísticas do cliente
        if venda.cliente:
            venda.cliente.atualizar_estatisticas()
        
        db.session.commit()
        
        # Log da finalização
        log = LogAuditoria(
            usuario_id=session['user_id'],
            acao='finalizar_venda',
            tabela='vendas',
            registro_id=venda.id,
            dados_novos=json.dumps(venda.to_dict()),
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Venda finalizada com sucesso',
            'venda': venda.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@vendas_bp.route('/vendas/<int:venda_id>/cancelar', methods=['POST'])
@login_required
@permission_required('vendas')
def cancelar_venda(venda_id):
    try:
        venda = Venda.query.get_or_404(venda_id)
        
        if venda.status != 'finalizada':
            return jsonify({'error': 'Apenas vendas finalizadas podem ser canceladas'}), 400
        
        data = request.get_json()
        motivo = data.get('motivo', 'Cancelamento solicitado')
        
        user = User.query.get(session['user_id'])
        if user.perfil == 'vendedor':
            return jsonify({'error': 'Vendedores não podem cancelar vendas'}), 403
        
        venda.cancelar_venda(motivo)
        db.session.commit()
        
        # Log do cancelamento
        log = LogAuditoria(
            usuario_id=session['user_id'],
            acao='cancelar_venda',
            tabela='vendas',
            registro_id=venda.id,
            dados_novos=json.dumps({'motivo': motivo}),
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Venda cancelada com sucesso',
            'venda': venda.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@vendas_bp.route('/vendas/<int:venda_id>/pix', methods=['POST'])
@login_required
@permission_required('vendas')
def gerar_pix(venda_id):
    try:
        venda = Venda.query.get_or_404(venda_id)
        
        if venda.status != 'pendente':
            return jsonify({'error': 'PIX só pode ser gerado para vendas pendentes'}), 400
        
        # Gerar código PIX (simulado)
        codigo_pix = f"00020126580014BR.GOV.BCB.PIX0136{venda.uuid}5204000053039865802BR5925LC MODA FEMININA6009SAO PAULO62070503***6304"
        
        # Gerar QR Code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(codigo_pix)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        
        qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        # Salvar no pagamento
        pagamento = PagamentoVenda.query.filter_by(venda_id=venda_id).first()
        if not pagamento:
            pagamento = PagamentoVenda(
                venda_id=venda.id,
                forma_pagamento='pix',
                valor=venda.total,
                status_pagamento='pendente'
            )
            db.session.add(pagamento)
        
        pagamento.codigo_pix = codigo_pix
        pagamento.qr_code_pix = qr_code_base64
        
        db.session.commit()
        
        return jsonify({
            'codigo_pix': codigo_pix,
            'qr_code_base64': f'data:image/png;base64,{qr_code_base64}',
            'valor': float(venda.total)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

# Rotas para Clientes
@vendas_bp.route('/clientes', methods=['GET'])
@login_required
@permission_required('clientes')
def listar_clientes():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search = request.args.get('search', '')
        
        query = Cliente.query.filter_by(ativo=True)
        
        if search:
            query = query.filter(
                db.or_(
                    Cliente.nome.contains(search),
                    Cliente.cpf.contains(search),
                    Cliente.telefone.contains(search),
                    Cliente.email.contains(search)
                )
            )
        
        clientes = query.order_by(Cliente.nome).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'clientes': [cliente.to_dict() for cliente in clientes.items],
            'total': clientes.total,
            'pages': clientes.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@vendas_bp.route('/clientes', methods=['POST'])
@login_required
@permission_required('clientes')
def criar_cliente():
    try:
        data = request.get_json()
        
        if not data.get('nome'):
            return jsonify({'error': 'Nome é obrigatório'}), 400
        
        # Verificar se CPF já existe (se fornecido)
        if data.get('cpf'):
            if Cliente.query.filter_by(cpf=data['cpf']).first():
                return jsonify({'error': 'CPF já cadastrado'}), 400
        
        cliente = Cliente(
            nome=data['nome'],
            cpf=data.get('cpf'),
            rg=data.get('rg'),
            data_nascimento=datetime.strptime(data['data_nascimento'], '%Y-%m-%d').date() if data.get('data_nascimento') else None,
            sexo=data.get('sexo'),
            telefone=data.get('telefone'),
            celular=data.get('celular'),
            email=data.get('email'),
            endereco=data.get('endereco'),
            numero=data.get('numero'),
            complemento=data.get('complemento'),
            bairro=data.get('bairro'),
            cidade=data.get('cidade'),
            estado=data.get('estado'),
            cep=data.get('cep'),
            observacoes=data.get('observacoes')
        )
        
        db.session.add(cliente)
        db.session.commit()
        
        return jsonify({
            'message': 'Cliente criado com sucesso',
            'cliente': cliente.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@vendas_bp.route('/clientes/<int:cliente_id>', methods=['GET'])
@login_required
@permission_required('clientes')
def obter_cliente(cliente_id):
    try:
        cliente = Cliente.query.get_or_404(cliente_id)
        return jsonify({'cliente': cliente.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@vendas_bp.route('/clientes/cpf/<cpf>', methods=['GET'])
@login_required
@permission_required('clientes')
def buscar_cliente_por_cpf(cpf):
    try:
        cliente = Cliente.query.filter_by(cpf=cpf, ativo=True).first()
        if not cliente:
            return jsonify({'error': 'Cliente não encontrado'}), 404
        
        return jsonify({'cliente': cliente.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@vendas_bp.route('/clientes/<int:cliente_id>', methods=['DELETE'])
@login_required
@permission_required('clientes')
def deletar_cliente(cliente_id):
    try:
        print(f"[DEBUG] Iniciando exclusão do cliente ID: {cliente_id}")
        
        cliente = Cliente.query.get_or_404(cliente_id)
        print(f"[DEBUG] Cliente encontrado: {cliente.nome}")
        
        # Verificar se é exclusão forçada
        force = request.args.get('force', 'false').lower() == 'true'
        print(f"[DEBUG] Exclusão forçada: {force}")
        
        if not force:
            # Verificar se cliente tem vendas
            vendas_count = Venda.query.filter_by(cliente_id=cliente_id).count()
            if vendas_count > 0:
                return jsonify({
                    'error': f'Este cliente não pode ser excluído porque possui {vendas_count} venda(s) registrada(s).',
                    'details': 'Para manter a integridade dos dados de vendas, clientes com histórico não podem ser removidos.',
                    'vendas_count': vendas_count
                }), 400
        
        dados_anteriores = cliente.to_dict()
        print(f"[DEBUG] Dados anteriores salvos")
        
        # Se for exclusão forçada, atualizar vendas para cliente_id = NULL
        if force:
            print(f"[DEBUG] Atualizando vendas relacionadas...")
            vendas_relacionadas = Venda.query.filter_by(cliente_id=cliente_id).all()
            print(f"[DEBUG] Encontradas {len(vendas_relacionadas)} vendas relacionadas")
            
            for venda in vendas_relacionadas:
                venda.cliente_id = None
                venda.cliente_nome = cliente.nome  # Preservar nome para histórico
            print(f"[DEBUG] Vendas atualizadas")
        
        print(f"[DEBUG] Removendo cliente...")
        db.session.delete(cliente)
        db.session.commit()
        print(f"[DEBUG] Cliente removido com sucesso")
        
        # Log da exclusão (opcional - se der erro no log, não falhar a exclusão)
        try:
            if 'user_id' in session:
                from src.models.user import LogAuditoria
                log = LogAuditoria(
                    usuario_id=session['user_id'],
                    acao='deletar_cliente_forcado' if force else 'deletar_cliente',
                    tabela='clientes',
                    registro_id=cliente_id,
                    dados_anteriores=json.dumps(dados_anteriores),
                    ip_address=request.remote_addr or 'unknown'
                )
                db.session.add(log)
                db.session.commit()
                print(f"[DEBUG] Log de auditoria criado")
        except Exception as log_error:
            print(f"[WARNING] Erro ao criar log de auditoria: {log_error}")
            # Não falhar a exclusão por causa do log
        
        return jsonify({'message': 'Cliente deletado com sucesso'}), 200
        
    except Exception as e:
        print(f"[ERROR] Erro na exclusão do cliente: {str(e)}")
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

