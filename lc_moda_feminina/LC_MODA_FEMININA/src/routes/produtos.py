from flask import Blueprint, request, jsonify, session
from src.models.user import db, User, LogAuditoria
from src.models.produto import Produto, Categoria, Fornecedor, MovimentacaoEstoque
from src.routes.auth import login_required, permission_required
from datetime import datetime
from sqlalchemy import text
import barcode
from barcode.writer import ImageWriter
import io
import base64
import json

produtos_bp = Blueprint('produtos', __name__)

@produtos_bp.route('/produtos', methods=['GET'])
@login_required
@permission_required('produtos')
def listar_produtos():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        search = request.args.get('search', '')
        categoria_id = request.args.get('categoria_id', type=int)
        ativo = request.args.get('ativo', type=bool)
        estoque_baixo = request.args.get('estoque_baixo', type=bool)
        
        query = Produto.query
        
        if search:
            query = query.filter(
                db.or_(
                    Produto.nome.contains(search),
                    Produto.codigo_interno.contains(search),
                    Produto.codigo_barras.contains(search),
                    Produto.marca.contains(search)
                )
            )
        
        if categoria_id:
            query = query.filter(Produto.categoria_id == categoria_id)
        
        if ativo is not None:
            query = query.filter(Produto.ativo == ativo)
        
        if estoque_baixo:
            query = query.filter(Produto.estoque_atual <= Produto.estoque_minimo)
        
        produtos = query.order_by(Produto.nome).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'produtos': [produto.to_dict() for produto in produtos.items],
            'total': produtos.total,
            'pages': produtos.pages,
            'current_page': page,
            'per_page': per_page
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/produtos/<int:produto_id>', methods=['GET'])
@login_required
@permission_required('produtos')
def obter_produto(produto_id):
    try:
        produto = Produto.query.get_or_404(produto_id)
        return jsonify({'produto': produto.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/produtos/codigo-barras/<codigo>', methods=['GET'])
@login_required
def buscar_por_codigo_barras(codigo):
    try:
        produto = Produto.query.filter_by(codigo_barras=codigo).first()
        if not produto:
            produto = Produto.query.filter_by(codigo_interno=codigo).first()
        
        if not produto:
            return jsonify({'error': 'Produto não encontrado'}), 404
        
        if not produto.ativo:
            return jsonify({'error': 'Produto inativo'}), 400
        
        return jsonify({'produto': produto.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/produtos', methods=['POST'])
@login_required
@permission_required('produtos')
def criar_produto():
    try:
        data = request.get_json()
        
        # Validações obrigatórias
        campos_obrigatorios = ['nome', 'preco_venda']
        for campo in campos_obrigatorios:
            if not data.get(campo):
                return jsonify({'error': f'Campo {campo} é obrigatório'}), 400
        
        # Conversão e validação de tipos numéricos
        try:
            preco_custo = float(data.get('preco_custo', 0))
            preco_venda = float(data['preco_venda'])
            estoque_inicial = int(data.get('estoque_inicial', 0))
            estoque_minimo = int(data.get('estoque_minimo', 1))
        except (ValueError, TypeError):
            return jsonify({'error': 'Valores numéricos inválidos'}), 400
        
        # Verificar se categoria existe (se fornecida)
        categoria_id = data.get('categoria_id')
        if categoria_id:
            try:
                categoria_id = int(categoria_id)
                categoria = Categoria.query.get(categoria_id)
                if not categoria:
                    return jsonify({'error': 'Categoria não encontrada'}), 404
            except (ValueError, TypeError):
                return jsonify({'error': 'ID da categoria inválido'}), 400
        
        # Gerar código interno se não fornecido
        if not data.get('codigo_interno'):
            ultimo_codigo = db.session.query(db.func.max(Produto.id)).scalar() or 0
            data['codigo_interno'] = f"LC{ultimo_codigo + 1:06d}"
        
        # Verificar se código interno já existe
        if Produto.query.filter_by(codigo_interno=data['codigo_interno']).first():
            return jsonify({'error': 'Código interno já existe'}), 400
        
        # Verificar se código de barras já existe (se fornecido)
        if data.get('codigo_barras'):
            if Produto.query.filter_by(codigo_barras=data['codigo_barras']).first():
                return jsonify({'error': 'Código de barras já existe'}), 400
        
        produto = Produto(
            codigo_barras=data.get('codigo_barras'),
            codigo_interno=data['codigo_interno'],
            nome=data['nome'],
            descricao=data.get('descricao'),
            categoria_id=categoria_id,
            marca=data.get('marca'),
            cor=data.get('cor'),
            tamanho=data.get('tamanho'),
            preco_custo=preco_custo,
            preco_venda=preco_venda,
            estoque_atual=estoque_inicial,
            estoque_minimo=estoque_minimo,
            estoque_maximo=data.get('estoque_maximo', 100),
            localizacao=data.get('localizacao'),
            fornecedor_id=data.get('fornecedor_id'),
            peso=data.get('peso'),
            dimensoes=data.get('dimensoes'),
            ncm=data.get('ncm'),
            cest=data.get('cest'),
            origem=data.get('origem'),
            ativo=data.get('ativo', True),
            usuario_cadastro_id=session['user_id']
        )
        
        produto.calcular_margem_lucro()
        
        db.session.add(produto)
        db.session.flush()  # Para obter o ID
        
        # Registrar movimentação inicial de estoque se houver
        if produto.estoque_atual > 0:
            movimentacao = MovimentacaoEstoque(
                produto_id=produto.id,
                tipo='entrada',
                quantidade=produto.estoque_atual,
                quantidade_anterior=0,
                quantidade_atual=produto.estoque_atual,
                motivo='Estoque inicial',
                usuario_id=session['user_id']
            )
            db.session.add(movimentacao)
        
        db.session.commit()
        
        # Log da criação
        log = LogAuditoria(
            usuario_id=session['user_id'],
            acao='criar_produto',
            tabela='produtos',
            registro_id=produto.id,
            dados_novos=json.dumps(produto.to_dict()),
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Produto criado com sucesso',
            'produto': produto.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/produtos/<int:produto_id>', methods=['PUT'])
@login_required
@permission_required('produtos')
def atualizar_produto(produto_id):
    try:
        produto = Produto.query.get_or_404(produto_id)
        data = request.get_json()
        
        # Salvar dados anteriores para auditoria
        dados_anteriores = produto.to_dict()
        
        # Verificar se categoria existe (se fornecida)
        if data.get('categoria_id'):
            categoria = Categoria.query.get(data['categoria_id'])
            if not categoria:
                return jsonify({'error': 'Categoria não encontrada'}), 404
        
        # Verificar códigos únicos
        if data.get('codigo_interno') and data['codigo_interno'] != produto.codigo_interno:
            if Produto.query.filter_by(codigo_interno=data['codigo_interno']).first():
                return jsonify({'error': 'Código interno já existe'}), 400
        
        if data.get('codigo_barras') and data['codigo_barras'] != produto.codigo_barras:
            if Produto.query.filter_by(codigo_barras=data['codigo_barras']).first():
                return jsonify({'error': 'Código de barras já existe'}), 400
        
        # Atualizar campos
        campos_atualizaveis = [
            'codigo_barras', 'codigo_interno', 'nome', 'descricao', 'categoria_id',
            'marca', 'cor', 'tamanho', 'preco_custo', 'preco_venda', 'estoque_minimo',
            'estoque_maximo', 'localizacao', 'fornecedor_id', 'ativo', 'promocao',
            'preco_promocional', 'data_inicio_promocao', 'data_fim_promocao',
            'peso', 'dimensoes', 'ncm', 'cest', 'origem'
        ]
        
        for campo in campos_atualizaveis:
            if campo in data:
                setattr(produto, campo, data[campo])
        
        produto.calcular_margem_lucro()
        produto.data_atualizacao = datetime.utcnow()
        
        db.session.commit()
        
        # Log da atualização
        log = LogAuditoria(
            usuario_id=session['user_id'],
            acao='atualizar_produto',
            tabela='produtos',
            registro_id=produto.id,
            dados_anteriores=json.dumps(dados_anteriores),
            dados_novos=json.dumps(produto.to_dict()),
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Produto atualizado com sucesso',
            'produto': produto.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/produtos/<int:produto_id>', methods=['DELETE'])
@login_required
@permission_required('produtos')
def deletar_produto(produto_id):
    try:
        print(f"[DEBUG] Iniciando exclusão RADICAL do produto ID: {produto_id}")
        
        produto = Produto.query.get_or_404(produto_id)
        print(f"[DEBUG] Produto encontrado: {produto.nome}")
        
        # Salvar dados para log
        dados_anteriores = produto.to_dict()
        print(f"[DEBUG] Dados anteriores salvos")
        
        # ABORDAGEM RADICAL: Desabilitar constraints e usar SQL raw
        print(f"[DEBUG] Desabilitando constraints de chave estrangeira...")
        
        try:
            # Desabilitar foreign key constraints temporariamente
            db.session.execute(text("PRAGMA foreign_keys = OFF"))
            print(f"[DEBUG] Foreign keys desabilitadas")
            
            # 1. Deletar tudo que referencia o produto com SQL raw
            print(f"[DEBUG] Removendo TODAS as referências com SQL raw...")
            
            # Deletar itens de venda
            db.session.execute(text(f"DELETE FROM itens_venda WHERE produto_id = {produto_id}"))
            print(f"[DEBUG] Itens de venda removidos")
            
            # Deletar movimentações de estoque
            db.session.execute(text(f"DELETE FROM movimentacao_estoque WHERE produto_id = {produto_id}"))
            print(f"[DEBUG] Movimentações de estoque removidas")
            
            # Tentar deletar de outras tabelas possíveis
            try:
                db.session.execute(text(f"DELETE FROM cupons_produtos WHERE produto_id = {produto_id}"))
                print(f"[DEBUG] Cupons removidos (se existirem)")
            except:
                pass
            
            try:
                db.session.execute(text(f"DELETE FROM produto_fornecedores WHERE produto_id = {produto_id}"))
                print(f"[DEBUG] Fornecedores removidos (se existirem)")
            except:
                pass
            
            # 2. Deletar o produto diretamente com SQL
            print(f"[DEBUG] Removendo produto com SQL raw...")
            db.session.execute(text(f"DELETE FROM produtos WHERE id = {produto_id}"))
            print(f"[DEBUG] Produto removido")
            
            # 3. Commit tudo
            db.session.commit()
            print(f"[DEBUG] Commit realizado")
            
            # 4. Reabilitar foreign keys
            db.session.execute(text("PRAGMA foreign_keys = ON"))
            print(f"[DEBUG] Foreign keys reabilitadas")
            
        except Exception as sql_error:
            print(f"[ERROR] Erro na exclusão SQL: {sql_error}")
            # Tentar rollback e reabilitar foreign keys
            try:
                db.session.rollback()
                db.session.execute(text("PRAGMA foreign_keys = ON"))
            except:
                pass
            raise sql_error
        
        # Log da exclusão (opcional)
        try:
            if 'user_id' in session:
                print(f"[DEBUG] Criando log de auditoria...")
                log = LogAuditoria(
                    usuario_id=session['user_id'],
                    acao='deletar_produto_forcado_radical',
                    tabela='produtos',
                    registro_id=produto_id,
                    dados_anteriores=json.dumps(dados_anteriores),
                    ip_address=request.remote_addr or 'unknown'
                )
                db.session.add(log)
                db.session.commit()
                print(f"[DEBUG] Log de auditoria criado")
        except Exception as log_error:
            print(f"[WARNING] Erro ao criar log de auditoria: {log_error}")
        
        print(f"[SUCCESS] ✅ PRODUTO EXCLUÍDO COM SUCESSO!")
        return jsonify({'message': 'Produto deletado com sucesso'}), 200
        
    except Exception as e:
        print(f"[ERROR] ❌ ERRO CRÍTICO na exclusão do produto:")
        print(f"[ERROR] Erro: {str(e)}")
        print(f"[ERROR] Tipo: {type(e)}")
        
        import traceback
        print(f"[ERROR] Traceback completo:")
        traceback.print_exc()
        
        # Garantir rollback e reabilitar foreign keys
        try:
            db.session.rollback()
            db.session.execute(text("PRAGMA foreign_keys = ON"))
            db.session.commit()
        except:
            pass
        
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/produtos/<int:produto_id>/inativar', methods=['POST'])
@login_required
@permission_required('produtos')
def inativar_produto(produto_id):
    try:
        produto = Produto.query.get_or_404(produto_id)
        
        dados_anteriores = produto.to_dict()
        
        # Inativar o produto
        produto.ativo = False
        db.session.commit()
        
        # Log da inativação
        log = LogAuditoria(
            usuario_id=session['user_id'],
            acao='inativar_produto',
            tabela='produtos',
            registro_id=produto_id,
            dados_anteriores=json.dumps(dados_anteriores),
            dados_novos=json.dumps(produto.to_dict()),
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Produto inativado com sucesso',
            'produto': produto.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/produtos/<int:produto_id>/ativar', methods=['POST'])
@login_required
@permission_required('produtos')
def ativar_produto(produto_id):
    try:
        produto = Produto.query.get_or_404(produto_id)
        
        dados_anteriores = produto.to_dict()
        
        # Ativar o produto
        produto.ativo = True
        db.session.commit()
        
        # Log da ativação
        log = LogAuditoria(
            usuario_id=session['user_id'],
            acao='ativar_produto',
            tabela='produtos',
            registro_id=produto_id,
            dados_anteriores=json.dumps(dados_anteriores),
            dados_novos=json.dumps(produto.to_dict()),
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Produto ativado com sucesso',
            'produto': produto.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/produtos/<int:produto_id>/estoque', methods=['POST'])
@login_required
@permission_required('estoque')
def ajustar_estoque(produto_id):
    try:
        produto = Produto.query.get_or_404(produto_id)
        data = request.get_json()
        
        tipo = data.get('tipo')  # entrada, saida, ajuste
        quantidade = data.get('quantidade')
        motivo = data.get('motivo', '')
        documento = data.get('documento', '')
        
        if not tipo or quantidade is None:
            return jsonify({'error': 'Tipo e quantidade são obrigatórios'}), 400
        
        if tipo not in ['entrada', 'saida', 'ajuste']:
            return jsonify({'error': 'Tipo deve ser: entrada, saida ou ajuste'}), 400
        
        quantidade_anterior = produto.estoque_atual
        
        if tipo == 'entrada':
            produto.estoque_atual += quantidade
        elif tipo == 'saida':
            if produto.estoque_atual < quantidade:
                return jsonify({'error': 'Estoque insuficiente'}), 400
            produto.estoque_atual -= quantidade
        elif tipo == 'ajuste':
            produto.estoque_atual = quantidade
            quantidade = quantidade - quantidade_anterior
        
        # Registrar movimentação
        movimentacao = MovimentacaoEstoque(
            produto_id=produto.id,
            tipo=tipo,
            quantidade=quantidade,
            quantidade_anterior=quantidade_anterior,
            quantidade_atual=produto.estoque_atual,
            motivo=motivo,
            documento=documento,
            usuario_id=session['user_id']
        )
        
        db.session.add(movimentacao)
        db.session.commit()
        
        return jsonify({
            'message': 'Estoque ajustado com sucesso',
            'produto': produto.to_dict(),
            'movimentacao': movimentacao.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/produtos/<int:produto_id>/codigo-barras', methods=['POST'])
@login_required
@permission_required('produtos')
def gerar_codigo_barras(produto_id):
    try:
        produto = Produto.query.get_or_404(produto_id)
        
        if not produto.codigo_barras:
            return jsonify({'error': 'Produto não possui código de barras'}), 400
        
        # Gerar código de barras EAN13
        code = barcode.get('ean13', produto.codigo_barras, writer=ImageWriter())
        buffer = io.BytesIO()
        code.write(buffer)
        buffer.seek(0)
        
        # Converter para base64
        barcode_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        return jsonify({
            'codigo_barras': produto.codigo_barras,
            'imagem_base64': f'data:image/png;base64,{barcode_base64}'
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/produtos/estoque-baixo', methods=['GET'])
@login_required
@permission_required('estoque')
def produtos_estoque_baixo():
    try:
        produtos = Produto.query.filter(
            Produto.estoque_atual <= Produto.estoque_minimo,
            Produto.ativo == True
        ).order_by(Produto.estoque_atual).all()
        
        return jsonify({
            'produtos': [produto.to_dict() for produto in produtos],
            'total': len(produtos)
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

# Rotas para Categorias
@produtos_bp.route('/categorias', methods=['GET'])
@login_required
def listar_categorias():
    try:
        categorias = Categoria.query.filter_by(ativa=True).order_by(Categoria.nome).all()
        return jsonify({
            'categorias': [categoria.to_dict() for categoria in categorias]
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/categorias', methods=['POST'])
@login_required
@permission_required('produtos')
def criar_categoria():
    try:
        data = request.get_json()
        
        if not data.get('nome'):
            return jsonify({'error': 'Nome é obrigatório'}), 400
        
        if Categoria.query.filter_by(nome=data['nome']).first():
            return jsonify({'error': 'Categoria já existe'}), 400
        
        categoria = Categoria(
            nome=data['nome'],
            descricao=data.get('descricao')
        )
        
        db.session.add(categoria)
        db.session.commit()
        
        return jsonify({
            'message': 'Categoria criada com sucesso',
            'categoria': categoria.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

# Rotas para Fornecedores
@produtos_bp.route('/fornecedores', methods=['GET'])
@login_required
@permission_required('produtos')
def listar_fornecedores():
    try:
        fornecedores = Fornecedor.query.filter_by(ativo=True).order_by(Fornecedor.nome).all()
        return jsonify({
            'fornecedores': [fornecedor.to_dict() for fornecedor in fornecedores]
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/fornecedores', methods=['POST'])
@login_required
@permission_required('produtos')
def criar_fornecedor():
    try:
        data = request.get_json()
        
        if not data.get('nome'):
            return jsonify({'error': 'Nome é obrigatório'}), 400
        
        fornecedor = Fornecedor(
            nome=data['nome'],
            razao_social=data.get('razao_social'),
            cnpj=data.get('cnpj'),
            cpf=data.get('cpf'),
            inscricao_estadual=data.get('inscricao_estadual'),
            telefone=data.get('telefone'),
            email=data.get('email'),
            endereco=data.get('endereco'),
            cidade=data.get('cidade'),
            estado=data.get('estado'),
            cep=data.get('cep'),
            contato_responsavel=data.get('contato_responsavel'),
            observacoes=data.get('observacoes')
        )
        
        db.session.add(fornecedor)
        db.session.commit()
        
        return jsonify({
            'message': 'Fornecedor criado com sucesso',
            'fornecedor': fornecedor.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/categorias/<int:categoria_id>', methods=['GET'])
@login_required
@permission_required('produtos')
def obter_categoria(categoria_id):
    try:
        categoria = Categoria.query.get_or_404(categoria_id)
        return jsonify({'categoria': categoria.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/categorias/<int:categoria_id>', methods=['PUT'])
@login_required
@permission_required('produtos')
def atualizar_categoria(categoria_id):
    try:
        categoria = Categoria.query.get_or_404(categoria_id)
        data = request.get_json()
        
        if not data.get('nome'):
            return jsonify({'error': 'Nome é obrigatório'}), 400
        
        # Verificar se o nome já existe em outra categoria
        if data['nome'] != categoria.nome:
            if Categoria.query.filter_by(nome=data['nome']).first():
                return jsonify({'error': 'Já existe uma categoria com este nome'}), 400
        
        categoria.nome = data['nome']
        categoria.descricao = data.get('descricao')
        if 'ativa' in data:
            categoria.ativa = data['ativa']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Categoria atualizada com sucesso',
            'categoria': categoria.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@produtos_bp.route('/categorias/<int:categoria_id>', methods=['DELETE'])
@login_required
@permission_required('produtos')
def deletar_categoria(categoria_id):
    try:
        categoria = Categoria.query.get_or_404(categoria_id)
        
        # Verificar se existem produtos usando esta categoria
        produtos_count = Produto.query.filter_by(categoria_id=categoria_id).count()
        if produtos_count > 0:
            return jsonify({
                'error': f'Não é possível excluir esta categoria pois existem {produtos_count} produtos associados'
            }), 400
        
        db.session.delete(categoria)
        db.session.commit()
        
        return jsonify({'message': 'Categoria excluída com sucesso'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

