from flask import Blueprint, request, jsonify, session
from src.models.user import db, User, LogAuditoria
from datetime import datetime
import functools

auth_bp = Blueprint('auth', __name__)

def login_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'error': 'Login necessário'}), 401
        return f(*args, **kwargs)
    return decorated_function

def permission_required(permission):
    def decorator(f):
        @functools.wraps(f)
        def decorated_function(*args, **kwargs):
            if 'user_id' not in session:
                return jsonify({'error': 'Login necessário'}), 401
            
            user = User.query.get(session['user_id'])
            if not user or not user.has_permission(permission):
                return jsonify({'error': 'Permissão insuficiente'}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@auth_bp.route('/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Username e senha são obrigatórios'}), 400
        
        user = User.query.filter_by(username=username).first()
        
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 401
        
        if not user.ativo:
            return jsonify({'error': 'Usuário inativo'}), 401
        
        if user.is_blocked():
            return jsonify({'error': 'Usuário bloqueado temporariamente'}), 401
        
        if not user.check_password(password):
            user.increment_login_attempts()
            db.session.commit()
            
            # Log da tentativa de login inválida
            log = LogAuditoria(
                usuario_id=user.id,
                acao='login_falhou',
                ip_address=request.remote_addr,
                user_agent=request.headers.get('User-Agent')
            )
            db.session.add(log)
            db.session.commit()
            
            return jsonify({'error': 'Senha incorreta'}), 401
        
        # Login bem-sucedido
        user.reset_login_attempts()
        user.update_last_access(request.remote_addr)
        db.session.commit()
        
        # Criar sessão
        session['user_id'] = user.id
        session['username'] = user.username
        session['perfil'] = user.perfil
        
        # Log do login bem-sucedido
        log = LogAuditoria(
            usuario_id=user.id,
            acao='login_sucesso',
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent')
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({
            'message': 'Login realizado com sucesso',
            'user': user.to_dict(),
            'primeiro_acesso': user.primeiro_acesso
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    try:
        user_id = session.get('user_id')
        
        # Log do logout
        if user_id:
            log = LogAuditoria(
                usuario_id=user_id,
                acao='logout',
                ip_address=request.remote_addr,
                user_agent=request.headers.get('User-Agent')
            )
            db.session.add(log)
            db.session.commit()
        
        session.clear()
        return jsonify({'message': 'Logout realizado com sucesso'}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@auth_bp.route('/me', methods=['GET'])
@login_required
def get_current_user():
    try:
        user = User.query.get(session['user_id'])
        if not user:
            return jsonify({'error': 'Usuário não encontrado'}), 404
        
        return jsonify({'user': user.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@auth_bp.route('/change-password', methods=['POST'])
@login_required
def change_password():
    try:
        data = request.get_json()
        current_password = data.get('current_password')
        new_password = data.get('new_password')
        
        if not current_password or not new_password:
            return jsonify({'error': 'Senha atual e nova senha são obrigatórias'}), 400
        
        if len(new_password) < 6:
            return jsonify({'error': 'Nova senha deve ter pelo menos 6 caracteres'}), 400
        
        user = User.query.get(session['user_id'])
        if not user.check_password(current_password):
            return jsonify({'error': 'Senha atual incorreta'}), 401
        
        user.set_password(new_password)
        user.primeiro_acesso = False
        db.session.commit()
        
        # Log da alteração de senha
        log = LogAuditoria(
            usuario_id=user.id,
            acao='alteracao_senha',
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent')
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({'message': 'Senha alterada com sucesso'}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@auth_bp.route('/reset-password-request', methods=['POST'])
def reset_password_request():
    try:
        data = request.get_json()
        email = data.get('email')
        
        if not email:
            return jsonify({'error': 'Email é obrigatório'}), 400
        
        user = User.query.filter_by(email=email).first()
        if not user:
            # Por segurança, não revelamos se o email existe
            return jsonify({'message': 'Se o email existir, um token de reset foi enviado'}), 200
        
        token = user.generate_reset_token()
        db.session.commit()
        
        # Aqui você implementaria o envio do email com o token
        # Por enquanto, retornamos o token (apenas para desenvolvimento)
        
        return jsonify({
            'message': 'Token de reset gerado',
            'token': token  # Remover em produção
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@auth_bp.route('/reset-password', methods=['POST'])
def reset_password():
    try:
        data = request.get_json()
        token = data.get('token')
        new_password = data.get('new_password')
        
        if not token or not new_password:
            return jsonify({'error': 'Token e nova senha são obrigatórios'}), 400
        
        if len(new_password) < 6:
            return jsonify({'error': 'Nova senha deve ter pelo menos 6 caracteres'}), 400
        
        user = User.query.filter_by(token_reset_senha=token).first()
        if not user or not user.verify_reset_token(token):
            return jsonify({'error': 'Token inválido ou expirado'}), 400
        
        user.set_password(new_password)
        user.clear_reset_token()
        user.reset_login_attempts()
        db.session.commit()
        
        # Log do reset de senha
        log = LogAuditoria(
            usuario_id=user.id,
            acao='reset_senha',
            ip_address=request.remote_addr,
            user_agent=request.headers.get('User-Agent')
        )
        db.session.add(log)
        db.session.commit()
        
        return jsonify({'message': 'Senha redefinida com sucesso'}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

@auth_bp.route('/check-session', methods=['GET'])
def check_session():
    try:
        if 'user_id' in session:
            user = User.query.get(session['user_id'])
            if user and user.ativo:
                return jsonify({
                    'authenticated': True,
                    'user': user.to_dict()
                }), 200
        
        return jsonify({'authenticated': False}), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro interno: {str(e)}'}), 500

