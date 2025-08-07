# LC Moda Feminina - Sistema de Gestão Profissional

## 📋 Sobre o Sistema

Sistema web profissional completo de gerenciamento de vendas desenvolvido especificamente para a loja LC Moda Feminina. O sistema inclui todas as funcionalidades necessárias para gerenciar uma loja de roupas e acessórios femininos de forma eficiente e moderna.

## ✨ Funcionalidades Principais

### 🔐 Autenticação e Segurança
- Sistema de login seguro com diferentes níveis de acesso
- Controle de permissões por tipo de usuário
- Log de auditoria de todas as ações
- Sessões seguras e criptografia de senhas

### 👗 Gestão de Produtos
- Cadastro completo de produtos com código de barras
- Controle de estoque em tempo real
- Categorização de produtos
- Alertas de estoque baixo
- Histórico de movimentações

### 🛒 Sistema de Vendas
- Interface intuitiva para registro de vendas
- Suporte a múltiplas formas de pagamento (PIX, Cartão, Dinheiro)
- Cálculo automático de troco
- Aplicação de descontos
- Gestão de clientes

### 📱 Leitor de Código de Barras
- Scanner integrado usando câmera do dispositivo
- Busca rápida de produtos por código de barras
- Compatível com qualquer dispositivo com câmera

### 💰 Controle de Caixa
- Abertura e fechamento de caixa
- Controle de sangrias e suprimentos
- Relatórios detalhados de movimentação
- Conciliação automática

### 🧾 Sistema de Cupons
- Geração automática de cupons fiscais
- Formato compatível com qualquer impressora térmica
- Cupons em PDF para impressão
- QR Code para verificação

### 📊 Relatórios Avançados
- Dashboard com métricas em tempo real
- Relatórios de vendas por período
- Análise de produtos mais vendidos
- Relatórios financeiros detalhados
- Controle de estoque e giro

### 🎨 Design Profissional
- Interface moderna e responsiva
- Cores femininas (rosa e branco)
- Logotipo integrado em todas as telas
- Compatível com desktop e mobile

## 🚀 Instalação e Configuração

### Pré-requisitos
- Python 3.8 ou superior
- pip (gerenciador de pacotes Python)
- Navegador web moderno

### Instalação Local

1. **Extrair o projeto:**
```bash
tar -xzf lc_moda_feminina_sistema_completo.tar.gz
cd lc_moda_feminina
```

2. **Criar ambiente virtual:**
```bash
python -m venv venv
```

3. **Ativar ambiente virtual:**
- Windows: `venv\Scripts\activate`
- Linux/Mac: `source venv/bin/activate`

4. **Instalar dependências:**
```bash
pip install -r requirements.txt
```

5. **Inicializar banco de dados:**
```bash
python src/init_db.py
```

6. **Executar o sistema:**
```bash
python src/main.py
```

7. **Acessar o sistema:**
Abra o navegador e acesse: `http://localhost:5000`

## 👤 Usuários Padrão

O sistema vem com usuários pré-configurados para teste:

### Administrador
- **Usuário:** admin
- **Senha:** admin123
- **Permissões:** Acesso total ao sistema

### Vendedor
- **Usuário:** vendedor
- **Senha:** vendedor123
- **Permissões:** Vendas e consultas

## 🌐 Sistema Online

O sistema também está disponível online para testes:
**URL:** https://xlhyimcljnk0.manus.space

## 📱 Como Usar

### 1. Login
- Acesse o sistema com um dos usuários padrão
- Na primeira vez, será solicitada a troca de senha

### 2. Abrir Caixa
- Antes de realizar vendas, abra o caixa no menu "Controle de Caixa"
- Informe o valor inicial em dinheiro

### 3. Cadastrar Produtos
- Acesse "Produtos" no menu lateral
- Cadastre produtos com código de barras, preços e estoque

### 4. Realizar Vendas
- Acesse "Nova Venda"
- Use o scanner de código de barras ou busque produtos manualmente
- Selecione a forma de pagamento
- Finalize a venda

### 5. Relatórios
- Acesse "Relatórios" para visualizar métricas
- Gere relatórios de vendas, produtos e financeiro

## 🔧 Configurações Avançadas

### Personalização da Loja
- Acesse "Configurações" para alterar dados da loja
- Modifique nome, endereço, telefone e CNPJ
- Configure alertas de estoque

### Backup de Dados
- O sistema gera backups automáticos
- Dados ficam salvos em `src/database/app.db`

### Impressão de Cupons
- Configure sua impressora térmica
- Use comandos ESC/POS padrão
- Suporte a impressoras de 80mm

## 🛠️ Tecnologias Utilizadas

- **Backend:** Python Flask
- **Frontend:** HTML5, CSS3, JavaScript
- **Banco de Dados:** SQLite
- **Relatórios:** ReportLab
- **Scanner:** ZXing JavaScript
- **Design:** CSS Grid, Flexbox

## 📞 Suporte

Para suporte técnico ou dúvidas sobre o sistema:
- Email: suporte@lcmodafeminina.com
- Telefone: (11) 99999-9999

## 📄 Licença

Sistema desenvolvido exclusivamente para LC Moda Feminina.
Todos os direitos reservados.

---

**LC Moda Feminina - Sistema de Gestão Profissional**
*Desenvolvido com ❤️ para sua loja*

