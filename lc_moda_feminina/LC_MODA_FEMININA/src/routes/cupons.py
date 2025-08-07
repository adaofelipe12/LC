from flask import Blueprint, request, jsonify, session, make_response
from src.models.user import db, User, LogAuditoria, Configuracao
from src.models.venda import Venda, ItemVenda
from src.routes.auth import login_required, permission_required
from datetime import datetime
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import io
import base64
import qrcode
from PIL import Image

cupons_bp = Blueprint('cupons', __name__)

@cupons_bp.route('/cupons/venda/<int:venda_id>', methods=['GET'])
@login_required
@permission_required('vendas')
def gerar_cupom_venda(venda_id):
    try:
        venda = Venda.query.get_or_404(venda_id)
        
        if venda.status != 'finalizada':
            return jsonify({'error': 'Apenas vendas finalizadas podem gerar cupom'}), 400
        
        # Gerar cupom em PDF
        buffer = io.BytesIO()
        cupom_pdf = gerar_cupom_pdf(venda, buffer)
        buffer.seek(0)
        
        # Converter para base64 para envio
        pdf_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        return jsonify({
            'cupom_pdf': f'data:application/pdf;base64,{pdf_base64}',
            'venda_id': venda.id,
            'numero_venda': venda.numero_venda
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao gerar cupom: {str(e)}'}), 500

def gerar_cupom_pdf(venda, buffer):
    """Gera cupom fiscal em PDF compatível com qualquer impressora"""
    
    # Configurações da loja
    nome_loja = get_config_value('nome_loja', 'LC Moda Feminina')
    endereco_loja = get_config_value('endereco_loja', 'Rua das Flores, 123 - Centro')
    telefone_loja = get_config_value('telefone_loja', '(11) 99999-9999')
    cnpj_loja = get_config_value('cnpj_loja', '00.000.000/0001-00')
    
    # Criar documento PDF (tamanho cupom fiscal - 80mm)
    doc = SimpleDocTemplate(
        buffer,
        pagesize=(80*mm, 200*mm),  # Largura fixa, altura variável
        rightMargin=2*mm,
        leftMargin=2*mm,
        topMargin=5*mm,
        bottomMargin=5*mm
    )
    
    # Estilos
    styles = getSampleStyleSheet()
    style_center = styles['Normal']
    style_center.alignment = TA_CENTER
    style_center.fontSize = 8
    
    style_left = styles['Normal']
    style_left.alignment = TA_LEFT
    style_left.fontSize = 7
    
    style_title = styles['Heading1']
    style_title.alignment = TA_CENTER
    style_title.fontSize = 10
    style_title.spaceAfter = 2*mm
    
    # Conteúdo do cupom
    story = []
    
    # Cabeçalho da loja
    story.append(Paragraph(nome_loja, style_title))
    story.append(Paragraph(endereco_loja, style_center))
    story.append(Paragraph(f"Tel: {telefone_loja}", style_center))
    story.append(Paragraph(f"CNPJ: {cnpj_loja}", style_center))
    story.append(Spacer(1, 3*mm))
    
    # Linha separadora
    story.append(Paragraph("=" * 40, style_center))
    story.append(Spacer(1, 2*mm))
    
    # Informações da venda
    story.append(Paragraph(f"CUPOM FISCAL", style_title))
    story.append(Paragraph(f"Venda: {venda.numero_venda}", style_center))
    story.append(Paragraph(f"Data: {venda.data_finalizacao.strftime('%d/%m/%Y %H:%M:%S')}", style_center))
    story.append(Paragraph(f"Vendedor: {venda.vendedor.nome_completo}", style_center))
    
    if venda.cliente:
        story.append(Paragraph(f"Cliente: {venda.cliente.nome}", style_center))
    
    story.append(Spacer(1, 3*mm))
    story.append(Paragraph("-" * 40, style_center))
    story.append(Spacer(1, 2*mm))
    
    # Itens da venda
    story.append(Paragraph("ITENS", style_title))
    
    for item in venda.itens:
        # Nome do produto
        story.append(Paragraph(item.produto.nome, style_left))
        
        # Quantidade x Preço = Total
        linha_item = f"{item.quantidade} x {format_currency(item.preco_unitario)} = {format_currency(item.total)}"
        story.append(Paragraph(linha_item, style_left))
        
        if item.desconto_item > 0:
            story.append(Paragraph(f"Desconto: -{format_currency(item.desconto_item)}", style_left))
        
        story.append(Spacer(1, 1*mm))
    
    story.append(Paragraph("-" * 40, style_center))
    story.append(Spacer(1, 2*mm))
    
    # Totais
    story.append(Paragraph(f"Subtotal: {format_currency(venda.subtotal)}", style_left))
    
    if venda.desconto_valor > 0:
        story.append(Paragraph(f"Desconto: -{format_currency(venda.desconto_valor)}", style_left))
    
    if venda.acrescimo_valor > 0:
        story.append(Paragraph(f"Acréscimo: +{format_currency(venda.acrescimo_valor)}", style_left))
    
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph(f"TOTAL: {format_currency(venda.total)}", style_title))
    
    # Forma de pagamento
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph("-" * 40, style_center))
    story.append(Paragraph(f"Pagamento: {get_forma_pagamento_label(venda.forma_pagamento)}", style_center))
    
    if venda.parcelas > 1:
        story.append(Paragraph(f"Parcelas: {venda.parcelas}x", style_center))
    
    if venda.troco > 0:
        story.append(Paragraph(f"Valor Pago: {format_currency(venda.valor_pago)}", style_center))
        story.append(Paragraph(f"Troco: {format_currency(venda.troco)}", style_center))
    
    story.append(Spacer(1, 3*mm))
    story.append(Paragraph("=" * 40, style_center))
    story.append(Spacer(1, 2*mm))
    
    # QR Code para verificação (opcional)
    qr_data = f"VENDA:{venda.numero_venda}|TOTAL:{venda.total}|DATA:{venda.data_finalizacao.isoformat()}"
    qr_img = gerar_qr_code(qr_data)
    
    # Rodapé
    story.append(Paragraph("Obrigado pela preferência!", style_center))
    story.append(Paragraph("Volte sempre!", style_center))
    story.append(Spacer(1, 2*mm))
    story.append(Paragraph(f"Sistema LC Moda Feminina", style_center))
    story.append(Paragraph(f"www.lcmodafeminina.com", style_center))
    
    # Gerar PDF
    doc.build(story)
    return buffer

def gerar_qr_code(data):
    """Gera QR Code para o cupom"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=2,
        border=1,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    return img

@cupons_bp.route('/cupons/venda/<int:venda_id>/imprimir', methods=['POST'])
@login_required
@permission_required('vendas')
def imprimir_cupom(venda_id):
    try:
        venda = Venda.query.get_or_404(venda_id)
        
        # Gerar cupom em formato de impressão térmica (ESC/POS)
        cupom_escpos = gerar_cupom_escpos(venda)
        
        return jsonify({
            'cupom_escpos': cupom_escpos,
            'success': True,
            'message': 'Cupom enviado para impressão'
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao imprimir cupom: {str(e)}'}), 500

def gerar_cupom_escpos(venda):
    """Gera cupom em formato ESC/POS para impressoras térmicas"""
    
    # Comandos ESC/POS básicos
    ESC = '\x1b'
    INIT = ESC + '@'  # Inicializar impressora
    CENTER = ESC + 'a1'  # Centralizar texto
    LEFT = ESC + 'a0'  # Alinhar à esquerda
    RIGHT = ESC + 'a2'  # Alinhar à direita
    BOLD_ON = ESC + 'E1'  # Negrito ligado
    BOLD_OFF = ESC + 'E0'  # Negrito desligado
    DOUBLE_HEIGHT = ESC + '!1'  # Altura dupla
    NORMAL_SIZE = ESC + '!0'  # Tamanho normal
    CUT = ESC + 'm'  # Cortar papel
    
    # Configurações da loja
    nome_loja = get_config_value('nome_loja', 'LC Moda Feminina')
    endereco_loja = get_config_value('endereco_loja', 'Rua das Flores, 123 - Centro')
    telefone_loja = get_config_value('telefone_loja', '(11) 99999-9999')
    cnpj_loja = get_config_value('cnpj_loja', '00.000.000/0001-00')
    
    cupom = INIT
    
    # Cabeçalho
    cupom += CENTER + BOLD_ON + DOUBLE_HEIGHT
    cupom += nome_loja + '\n'
    cupom += NORMAL_SIZE + BOLD_OFF
    cupom += endereco_loja + '\n'
    cupom += f"Tel: {telefone_loja}\n"
    cupom += f"CNPJ: {cnpj_loja}\n"
    cupom += "=" * 48 + '\n'
    
    # Informações da venda
    cupom += BOLD_ON + "CUPOM FISCAL\n" + BOLD_OFF
    cupom += f"Venda: {venda.numero_venda}\n"
    cupom += f"Data: {venda.data_finalizacao.strftime('%d/%m/%Y %H:%M:%S')}\n"
    cupom += f"Vendedor: {venda.vendedor.nome_completo}\n"
    
    if venda.cliente:
        cupom += f"Cliente: {venda.cliente.nome}\n"
    
    cupom += "-" * 48 + '\n'
    
    # Itens
    cupom += LEFT + BOLD_ON + "ITENS\n" + BOLD_OFF
    
    for item in venda.itens:
        # Nome do produto (quebrar linha se muito longo)
        nome = item.produto.nome
        if len(nome) > 32:
            nome = nome[:29] + "..."
        cupom += nome + '\n'
        
        # Quantidade x Preço = Total
        linha_item = f"{item.quantidade} x {format_currency(item.preco_unitario)}"
        total_item = format_currency(item.total)
        
        # Alinhar total à direita
        espacos = 48 - len(linha_item) - len(total_item)
        cupom += linha_item + " " * espacos + total_item + '\n'
        
        if item.desconto_item > 0:
            cupom += f"Desconto: -{format_currency(item.desconto_item)}\n"
    
    cupom += "-" * 48 + '\n'
    
    # Totais
    cupom += f"Subtotal: {format_currency(venda.subtotal)}\n"
    
    if venda.desconto_valor > 0:
        cupom += f"Desconto: -{format_currency(venda.desconto_valor)}\n"
    
    if venda.acrescimo_valor > 0:
        cupom += f"Acrescimo: +{format_currency(venda.acrescimo_valor)}\n"
    
    cupom += BOLD_ON + DOUBLE_HEIGHT
    cupom += f"TOTAL: {format_currency(venda.total)}\n"
    cupom += NORMAL_SIZE + BOLD_OFF
    
    # Pagamento
    cupom += "-" * 48 + '\n'
    cupom += CENTER
    cupom += f"Pagamento: {get_forma_pagamento_label(venda.forma_pagamento)}\n"
    
    if venda.parcelas > 1:
        cupom += f"Parcelas: {venda.parcelas}x\n"
    
    if venda.troco > 0:
        cupom += f"Valor Pago: {format_currency(venda.valor_pago)}\n"
        cupom += f"Troco: {format_currency(venda.troco)}\n"
    
    cupom += "=" * 48 + '\n'
    
    # Rodapé
    cupom += "Obrigado pela preferencia!\n"
    cupom += "Volte sempre!\n\n"
    cupom += "Sistema LC Moda Feminina\n"
    cupom += "www.lcmodafeminina.com\n\n"
    
    # Cortar papel
    cupom += CUT
    
    return cupom

@cupons_bp.route('/cupons/relatorio-caixa/<int:caixa_id>', methods=['GET'])
@login_required
@permission_required('relatorios')
def gerar_relatorio_caixa(caixa_id):
    try:
        from src.models.caixa import Caixa
        caixa = Caixa.query.get_or_404(caixa_id)
        
        # Gerar relatório em PDF
        buffer = io.BytesIO()
        relatorio_pdf = gerar_relatorio_caixa_pdf(caixa, buffer)
        buffer.seek(0)
        
        # Converter para base64
        pdf_base64 = base64.b64encode(buffer.getvalue()).decode()
        
        return jsonify({
            'relatorio_pdf': f'data:application/pdf;base64,{pdf_base64}',
            'caixa_id': caixa.id,
            'numero_caixa': caixa.numero_caixa
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao gerar relatório: {str(e)}'}), 500

def gerar_relatorio_caixa_pdf(caixa, buffer):
    """Gera relatório de fechamento de caixa em PDF"""
    
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []
    
    # Título
    title_style = styles['Title']
    story.append(Paragraph("RELATÓRIO DE FECHAMENTO DE CAIXA", title_style))
    story.append(Spacer(1, 12))
    
    # Informações do caixa
    data = [
        ['Número do Caixa:', caixa.numero_caixa],
        ['Data de Abertura:', caixa.data_abertura.strftime('%d/%m/%Y %H:%M:%S')],
        ['Usuário Abertura:', caixa.usuario_abertura.nome_completo],
        ['Data de Fechamento:', caixa.data_fechamento.strftime('%d/%m/%Y %H:%M:%S') if caixa.data_fechamento else 'N/A'],
        ['Usuário Fechamento:', caixa.usuario_fechamento.nome_completo if caixa.usuario_fechamento else 'N/A'],
    ]
    
    table = Table(data, colWidths=[4*72, 4*72])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.lightgrey),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('BACKGROUND', (0, 0), (0, -1), colors.grey),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
    ]))
    
    story.append(table)
    story.append(Spacer(1, 20))
    
    # Resumo financeiro
    story.append(Paragraph("RESUMO FINANCEIRO", styles['Heading2']))
    
    resumo_data = [
        ['Valor Inicial:', format_currency(caixa.valor_inicial)],
        ['Vendas em Dinheiro:', format_currency(caixa.valor_dinheiro or 0)],
        ['Vendas Cartão Crédito:', format_currency(caixa.valor_cartao_credito or 0)],
        ['Vendas Cartão Débito:', format_currency(caixa.valor_cartao_debito or 0)],
        ['Vendas PIX:', format_currency(caixa.valor_pix or 0)],
        ['Vendas Outros:', format_currency(caixa.valor_outros or 0)],
        ['Total Vendas:', format_currency(caixa.valor_vendas or 0)],
        ['Total Suprimentos:', format_currency(caixa.total_suprimentos)],
        ['Total Sangrias:', format_currency(caixa.total_sangrias)],
        ['Valor Final Contado:', format_currency(caixa.valor_final or 0)],
        ['Diferença:', format_currency(caixa.diferenca_caixa or 0)],
    ]
    
    resumo_table = Table(resumo_data, colWidths=[4*72, 2*72])
    resumo_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.beige),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    
    story.append(resumo_table)
    
    # Gerar PDF
    doc.build(story)
    return buffer

def get_config_value(chave, default=''):
    """Busca valor de configuração no banco"""
    config = Configuracao.query.filter_by(chave=chave).first()
    return config.valor if config else default

def format_currency(value):
    """Formata valor como moeda brasileira"""
    return f"R$ {float(value or 0):,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')

def get_forma_pagamento_label(forma):
    """Retorna label da forma de pagamento"""
    labels = {
        'dinheiro': 'Dinheiro',
        'cartao_credito': 'Cartão de Crédito',
        'cartao_debito': 'Cartão de Débito',
        'pix': 'PIX',
        'outros': 'Outros'
    }
    return labels.get(forma, forma)

