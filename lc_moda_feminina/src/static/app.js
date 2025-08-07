// Sistema LC Moda Feminina - JavaScript Principal
class LCModaFeminina {
    constructor() {
        this.currentUser = null;
        this.currentVenda = null;
        this.caixaStatus = null;
        this.scanner = null;
        this.init();
    }

    async init() {
        this.setupEventListeners();
        this.startDateTime();
        await this.checkSession();
        this.hideLoading();
    }

    setupEventListeners() {
        // Login form
        const loginForm = document.getElementById('login-form');
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => this.handleLogin(e));
        }

        // Navigation
        document.addEventListener('click', (e) => {
            // Buscar o elemento .nav-item mais próximo (pode ser o próprio elemento ou um pai)
            const navItem = e.target.closest('.nav-item');
            if (navItem) {
                e.preventDefault();
                const page = navItem.dataset.page;
                if (page) {
                    console.log('Navegando para:', page);
                    this.showPage(page);
                }
            }
        });

        // Search products
        const produtoSearch = document.getElementById('produto-search');
        if (produtoSearch) {
            // Buscar ao pressionar Enter
            produtoSearch.addEventListener('keypress', (e) => {
                if (e.key === 'Enter') {
                    e.preventDefault();
                    this.buscarProduto();
                }
            });
            
            // Buscar automaticamente conforme digita (com delay)
            let searchTimeout;
            produtoSearch.addEventListener('input', (e) => {
                clearTimeout(searchTimeout);
                searchTimeout = setTimeout(() => {
                    const value = e.target.value.trim();
                    if (value.length >= 3 || value.length === 0) {
                        this.buscarProduto();
                    }
                }, 500); // 500ms de delay
            });
        }

        // Close modals on overlay click
        document.addEventListener('click', (e) => {
            if (e.target.matches('.modal-overlay')) {
                this.closeModal();
            }
        });

        // Keyboard shortcuts
        document.addEventListener('keydown', (e) => {
            if (e.ctrlKey || e.metaKey) {
                switch (e.key) {
                    case 'n':
                        e.preventDefault();
                        this.showPage('nova-venda');
                        break;
                    case 'p':
                        e.preventDefault();
                        this.showPage('produtos');
                        break;
                    case 'c':
                        e.preventDefault();
                        this.showPage('clientes');
                        break;
                }
            }
        });
    }

    // Authentication
    async handleLogin(e) {
        e.preventDefault();
        const formData = new FormData(e.target);
        const credentials = {
            username: formData.get('username'),
            password: formData.get('password')
        };

        try {
            const response = await this.apiCall('/api/auth/login', 'POST', credentials);
            
            if (response.user) {
                this.currentUser = response.user;
                this.showToast('Login realizado com sucesso!', 'success');
                this.showMainApp();
                await this.loadDashboard();
                
                if (response.primeiro_acesso) {
                    this.showChangePasswordModal();
                }
            }
        } catch (error) {
            this.showError('login-error', error.message);
        }
    }

    async logout() {
        try {
            await this.apiCall('/api/auth/logout', 'POST');
            this.currentUser = null;
            this.currentVenda = null;
            this.showLoginScreen();
            this.showToast('Logout realizado com sucesso!', 'success');
        } catch (error) {
            console.error('Erro no logout:', error);
        }
    }

    async checkSession() {
        try {
            console.log('Verificando sessão...');
            const response = await this.apiCall('/api/auth/check-session');
            console.log('Resposta da sessão:', response);
            if (response.authenticated) {
                this.currentUser = response.user;
                console.log('Usuário autenticado:', this.currentUser);
                this.showMainApp();
                await this.loadDashboard();
            } else {
                console.log('Usuário não autenticado');
                this.showLoginScreen();
            }
        } catch (error) {
            console.error('Erro ao verificar sessão:', error);
            this.showLoginScreen();
        }
    }

    // UI Management
    hideLoading() {
        const loadingScreen = document.getElementById('loading-screen');
        if (loadingScreen) {
            setTimeout(() => {
                loadingScreen.classList.add('hidden');
            }, 1500);
        }
    }

    showLoginScreen() {
        document.getElementById('login-screen').classList.remove('hidden');
        document.getElementById('main-app').classList.add('hidden');
    }

    showMainApp() {
        document.getElementById('login-screen').classList.add('hidden');
        document.getElementById('main-app').classList.remove('hidden');
        
        if (this.currentUser) {
            document.getElementById('user-name').textContent = this.currentUser.nome_completo || this.currentUser.username;
        }
    }

    showPage(pageId) {
        console.log('showPage chamado com:', pageId);
        
        // Hide all pages
        document.querySelectorAll('.page').forEach(page => {
            page.classList.remove('active');
        });

        // Show selected page
        const targetPage = document.getElementById(`page-${pageId}`);
        console.log('Página alvo:', targetPage);
        if (targetPage) {
            targetPage.classList.add('active');
            console.log('Página ativada:', pageId);
        } else {
            console.error('Página não encontrada:', `page-${pageId}`);
        }

        // Update navigation
        document.querySelectorAll('.nav-item').forEach(item => {
            item.classList.remove('active');
        });
        
        const navItem = document.querySelector(`[data-page="${pageId}"]`);
        if (navItem) {
            navItem.classList.add('active');
        }

        // Load page content
        this.loadPageContent(pageId);
    }

    async loadPageContent(pageId) {
        switch (pageId) {
            case 'dashboard':
                await this.loadDashboard();
                break;
            case 'nova-venda':
                await this.loadNovaVenda();
                break;
            case 'produtos':
                await this.loadProdutos();
                break;
            case 'vendas':
                await this.loadVendas();
                break;
            case 'clientes':
                await this.loadClientes();
                break;
            case 'caixa':
                await this.loadCaixa();
                break;
            case 'relatorios':
                await this.loadRelatorios();
                break;
            case 'categorias':
                await this.loadCategorias();
                break;
            case 'estoque':
                await this.loadEstoque();
                break;
            default:
                console.log('Página não implementada:', pageId);
        }
    }

    // Dashboard
    async loadDashboard() {
        try {
            const response = await this.apiCall('/api/dashboard/resumo');
            const resumo = response.resumo;

            // Update dashboard cards
            document.getElementById('vendas-hoje-valor').textContent = this.formatCurrency(resumo.vendas_hoje.valor);
            document.getElementById('vendas-hoje-qtd').textContent = `${resumo.vendas_hoje.quantidade} vendas`;
            
            document.getElementById('vendas-mes-valor').textContent = this.formatCurrency(resumo.vendas_mes.valor);
            document.getElementById('vendas-mes-qtd').textContent = `${resumo.vendas_mes.quantidade} vendas`;
            
            document.getElementById('caixa-status-valor').textContent = resumo.caixa.aberto ? 'Aberto' : 'Fechado';
            document.getElementById('caixa-numero').textContent = resumo.caixa.numero || '-';
            
            document.getElementById('estoque-baixo-qtd').textContent = resumo.alertas.produtos_estoque_baixo;

            // Update header caixa status
            this.updateCaixaStatus(resumo.caixa);
            
        } catch (error) {
            console.error('Erro ao carregar dashboard:', error);
        }
    }

    updateCaixaStatus(caixa) {
        const caixaStatus = document.getElementById('caixa-status');
        if (caixa.aberto) {
            caixaStatus.className = 'caixa-status aberto';
            caixaStatus.innerHTML = '<i class="fas fa-cash-register"></i><span>Caixa Aberto</span>';
        } else {
            caixaStatus.className = 'caixa-status fechado';
            caixaStatus.innerHTML = '<i class="fas fa-cash-register"></i><span>Caixa Fechado</span>';
        }
        this.caixaStatus = caixa;
    }

    // Nova Venda
    async loadNovaVenda() {
        // Sempre criar uma nova venda ao carregar a página
        this.currentVenda = null;
        
        try {
            // Create new sale (mesmo sem caixa aberto para testes)
            const response = await this.apiCall('/api/vendas/nova', 'POST', {});
            this.currentVenda = response.venda;
            document.getElementById('numero-venda').textContent = this.currentVenda.numero_venda;

            // Load products
            await this.loadProdutosGrid();
            
            // Load clients
            await this.loadClientesSelect();
            
            // Inicializar display da venda
            this.updateVendaDisplay();
            
            this.showToast('Nova venda iniciada!', 'success');
            
        } catch (error) {
            // Se falhar (provavelmente caixa fechado), criar uma venda temporária funcional
            console.warn('Não foi possível criar venda via API, criando venda temporária:', error.message);
            
            this.currentVenda = {
                id: 'temp_' + Date.now(),
                numero_venda: 'TEMP' + String(Date.now()).slice(-6),
                itens: [],
                subtotal: 0,
                desconto_valor: 0,
                desconto_percentual: 0,
                total: 0,
                status: 'pendente',
                cliente_id: null,
                cliente_nome: null
            };
            
            // Atualizar interface
            const numeroElement = document.getElementById('numero-venda');
            if (numeroElement) {
                numeroElement.textContent = this.currentVenda.numero_venda;
            }

            // Load products and clients
            await this.loadProdutosGrid();
            await this.loadClientesSelect();
            
            // Inicializar display da venda
            this.updateVendaDisplay();
            
            // Mostrar aviso discreto ao invés de erro grande
            this.showToast('Modo de teste ativo - Abra o caixa para vendas reais', 'warning');
        }
    }

    async loadProdutosGrid() {
        try {
            const response = await this.apiCall('/api/produtos?ativo=true&per_page=50');
            const produtosGrid = document.getElementById('produtos-grid');
            
            produtosGrid.innerHTML = response.produtos.map(produto => `
                <div class="produto-card" onclick="app.adicionarProdutoVenda(${produto.id})">
                    <h4>${produto.nome}</h4>
                    <div class="preco">${this.formatCurrency(produto.preco_venda)}</div>
                    <div class="estoque">Estoque: ${produto.estoque_atual}</div>
                </div>
            `).join('');
            
        } catch (error) {
            console.error('Erro ao carregar produtos:', error);
        }
    }

    async loadClientesSelect() {
        try {
            const response = await this.apiCall('/api/clientes?per_page=100');
            const clienteSelect = document.getElementById('cliente-select');
            
            clienteSelect.innerHTML = '<option value="">Cliente Avulso</option>' +
                response.clientes.map(cliente => 
                    `<option value="${cliente.id}">${cliente.nome}</option>`
                ).join('');
                
        } catch (error) {
            console.error('Erro ao carregar clientes:', error);
        }
    }

    async adicionarProdutoVenda(produtoId) {
        if (!this.currentVenda) {
            this.showToast('Nenhuma venda ativa', 'error');
            return;
        }

        try {
            // Se for uma venda temporária, simular adição local
            if (typeof this.currentVenda.id === 'string' && this.currentVenda.id.startsWith('temp_')) {
                // Buscar produto primeiro
                const produto = await this.apiCall(`/api/produtos/${produtoId}`);
                
                // Verificar se produto já existe na venda
                const itemExistente = this.currentVenda.itens.find(item => item.produto_id === produtoId);
                
                if (itemExistente) {
                    itemExistente.quantidade++;
                    itemExistente.total = itemExistente.quantidade * itemExistente.preco_unitario;
                } else {
                    const novoItem = {
                        id: Date.now(),
                        produto_id: produtoId,
                        produto_nome: produto.produto.nome,
                        quantidade: 1,
                        preco_unitario: produto.produto.preco_venda,
                        total: produto.produto.preco_venda
                    };
                    this.currentVenda.itens.push(novoItem);
                }
                
                // Recalcular totais
                this.currentVenda.subtotal = this.currentVenda.itens.reduce((sum, item) => sum + item.total, 0);
                this.currentVenda.total = this.currentVenda.subtotal - this.currentVenda.desconto_valor;
                
                this.updateVendaDisplay();
                this.showToast('Produto adicionado à venda', 'success');
                return;
            }
            
            // Venda normal via API
            const response = await this.apiCall(`/api/vendas/${this.currentVenda.id}/itens`, 'POST', {
                produto_id: produtoId,
                quantidade: 1
            });

            this.currentVenda = response.venda;
            this.updateVendaDisplay();
            this.showToast('Produto adicionado à venda', 'success');
            
        } catch (error) {
            this.showToast('Erro ao adicionar produto: ' + error.message, 'error');
            console.error('Erro detalhado:', error);
        }
    }

    updateVendaDisplay() {
        if (!this.currentVenda) return;

        const itensVenda = document.getElementById('itens-venda');
        
        if (this.currentVenda.itens && this.currentVenda.itens.length > 0) {
            itensVenda.innerHTML = this.currentVenda.itens.map(item => `
                <div class="item-venda">
                    <div class="item-info">
                        <h5>${item.produto_nome}</h5>
                        <div class="item-details">
                            ${this.formatCurrency(item.preco_unitario)} x ${item.quantidade}
                        </div>
                    </div>
                    <div class="item-actions">
                        <div class="qty-control">
                            <button class="qty-btn" onclick="app.alterarQuantidadeItem(${item.id}, ${item.quantidade - 1})">-</button>
                            <input type="number" class="qty-input" value="${item.quantidade}" 
                                   onchange="app.alterarQuantidadeItem(${item.id}, this.value)">
                            <button class="qty-btn" onclick="app.alterarQuantidadeItem(${item.id}, ${item.quantidade + 1})">+</button>
                        </div>
                        <button class="btn-icon" onclick="app.removerItemVenda(${item.id})">
                            <i class="fas fa-trash"></i>
                        </button>
                    </div>
                </div>
            `).join('');
        } else {
            itensVenda.innerHTML = `
                <div class="empty-cart">
                    <i class="fas fa-shopping-cart"></i>
                    <p>Nenhum item adicionado</p>
                </div>
            `;
        }

        // Update totals - usar valores padrão se não existirem
        const subtotal = this.currentVenda.subtotal || 0;
        const total = this.currentVenda.total || subtotal;
        
        document.getElementById('subtotal').textContent = this.formatCurrency(subtotal);
        document.getElementById('total').textContent = this.formatCurrency(total);
    }

    async alterarQuantidadeItem(itemId, novaQuantidade) {
        if (novaQuantidade <= 0) {
            await this.removerItemVenda(itemId);
            return;
        }

        try {
            // Para vendas temporárias
            if (typeof this.currentVenda.id === 'string' && this.currentVenda.id.startsWith('temp_')) {
                const item = this.currentVenda.itens.find(i => i.id == itemId);
                if (item) {
                    item.quantidade = parseInt(novaQuantidade);
                    item.total = item.quantidade * item.preco_unitario;
                    
                    // Recalcular totais
                    this.currentVenda.subtotal = this.currentVenda.itens.reduce((sum, item) => sum + item.total, 0);
                    this.currentVenda.total = this.currentVenda.subtotal - this.currentVenda.desconto_valor;
                    
                    this.updateVendaDisplay();
                }
                return;
            }
            
            // Venda normal via API
            const response = await this.apiCall(`/api/vendas/${this.currentVenda.id}/itens/${itemId}`, 'PUT', {
                quantidade: parseInt(novaQuantidade)
            });

            this.currentVenda = response.venda;
            this.updateVendaDisplay();
            
        } catch (error) {
            this.showToast('Erro ao alterar quantidade: ' + error.message, 'error');
        }
    }

    async removerItemVenda(itemId) {
        try {
            // Para vendas temporárias
            if (typeof this.currentVenda.id === 'string' && this.currentVenda.id.startsWith('temp_')) {
                this.currentVenda.itens = this.currentVenda.itens.filter(item => item.id != itemId);
                
                // Recalcular totais
                this.currentVenda.subtotal = this.currentVenda.itens.reduce((sum, item) => sum + item.total, 0);
                this.currentVenda.total = this.currentVenda.subtotal - this.currentVenda.desconto_valor;
                
                this.updateVendaDisplay();
                this.showToast('Item removido da venda', 'success');
                return;
            }
            
            // Venda normal via API
            const response = await this.apiCall(`/api/vendas/${this.currentVenda.id}/itens/${itemId}`, 'DELETE');
            this.currentVenda = response.venda;
            this.updateVendaDisplay();
            this.showToast('Item removido da venda', 'success');
            
        } catch (error) {
            this.showToast('Erro ao remover item: ' + error.message, 'error');
        }
    }

    async finalizarVenda() {
        if (!this.currentVenda || !this.currentVenda.itens || this.currentVenda.itens.length === 0) {
            this.showToast('Adicione pelo menos um item à venda', 'warning');
            return;
        }

        // Para vendas temporárias, apenas simular finalização
        if (typeof this.currentVenda.id === 'string' && this.currentVenda.id.startsWith('temp_')) {
            this.showToast('Venda simulada finalizada com sucesso!', 'success');
            this.currentVenda = null;
            this.showPage('dashboard');
            return;
        }

        this.showFinalizarVendaModal();
    }

    showFinalizarVendaModal() {
        const total = this.currentVenda.total || this.currentVenda.subtotal || 0;
        
        const modalContent = `
            <form id="finalizar-venda-form">
                <div class="form-group">
                    <label>Forma de Pagamento:</label>
                    <select name="forma_pagamento" required onchange="app.handleFormaPagamentoChange(this.value)">
                        <option value="">Selecione...</option>
                        <option value="dinheiro">Dinheiro</option>
                        <option value="cartao_credito">Cartão de Crédito</option>
                        <option value="cartao_debito">Cartão de Débito</option>
                        <option value="pix">PIX</option>
                        <option value="outros">Outros</option>
                    </select>
                </div>
                
                <div id="valor-pago-group" class="form-group hidden">
                    <label>Valor Pago:</label>
                    <input type="number" name="valor_pago" step="0.01" min="${total}">
                    <small>Total da venda: ${this.formatCurrency(total)}</small>
                </div>
                
                <div id="parcelas-group" class="form-group hidden">
                    <label>Parcelas:</label>
                    <select name="parcelas">
                        <option value="1">1x</option>
                        <option value="2">2x</option>
                        <option value="3">3x</option>
                        <option value="4">4x</option>
                        <option value="5">5x</option>
                        <option value="6">6x</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label>Observações:</label>
                    <textarea name="observacoes" rows="3"></textarea>
                </div>
                
                <div class="modal-actions">
                    <button type="button" class="btn secondary" onclick="app.closeModal()">Cancelar</button>
                    <button type="submit" class="btn primary">Finalizar Venda</button>
                </div>
            </form>
        `;

        this.showModal('Finalizar Venda', modalContent);

        document.getElementById('finalizar-venda-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.processarFinalizacaoVenda(e.target);
        });
    }

    handleFormaPagamentoChange(formaPagamento) {
        const valorPagoGroup = document.getElementById('valor-pago-group');
        const parcelasGroup = document.getElementById('parcelas-group');

        if (formaPagamento === 'dinheiro') {
            valorPagoGroup.classList.remove('hidden');
            parcelasGroup.classList.add('hidden');
        } else if (formaPagamento === 'cartao_credito') {
            valorPagoGroup.classList.add('hidden');
            parcelasGroup.classList.remove('hidden');
        } else {
            valorPagoGroup.classList.add('hidden');
            parcelasGroup.classList.add('hidden');
        }
    }

    async processarFinalizacaoVenda(form) {
        const formData = new FormData(form);
        const data = Object.fromEntries(formData);

        try {
            const response = await this.apiCall(`/api/vendas/${this.currentVenda.id}/finalizar`, 'POST', data);
            
            this.showToast('Venda finalizada com sucesso!', 'success');
            this.closeModal();
            
            // Show receipt
            this.showReceipt(response.venda);
            
            // Reset current sale
            this.currentVenda = null;
            this.showPage('dashboard');
            
        } catch (error) {
            this.showToast('Erro ao finalizar venda: ' + error.message, 'error');
        }
    }

    showReceipt(venda) {
        const receiptContent = `
            <div class="receipt">
                <div class="receipt-header">
                    <img src="/logo.jpg" alt="LC Moda Feminina" style="width: 60px; height: 60px; border-radius: 50%;">
                    <h3>LC Moda Feminina</h3>
                    <p>Venda #${venda.numero_venda}</p>
                    <p>${new Date(venda.data_finalizacao).toLocaleString('pt-BR')}</p>
                </div>
                
                <div class="receipt-items">
                    ${venda.itens.map(item => `
                        <div class="receipt-item">
                            <span>${item.produto_nome}</span>
                            <span>${item.quantidade}x ${this.formatCurrency(item.preco_unitario)}</span>
                            <span>${this.formatCurrency(item.total)}</span>
                        </div>
                    `).join('')}
                </div>
                
                <div class="receipt-totals">
                    <div class="receipt-line">
                        <span>Subtotal:</span>
                        <span>${this.formatCurrency(venda.subtotal)}</span>
                    </div>
                    ${venda.desconto_valor > 0 ? `
                        <div class="receipt-line">
                            <span>Desconto:</span>
                            <span>-${this.formatCurrency(venda.desconto_valor)}</span>
                        </div>
                    ` : ''}
                    <div class="receipt-line total">
                        <span>Total:</span>
                        <span>${this.formatCurrency(venda.total)}</span>
                    </div>
                </div>
                
                <div class="receipt-payment">
                    <p><strong>Forma de Pagamento:</strong> ${this.getFormaPagamentoLabel(venda.forma_pagamento)}</p>
                    ${venda.troco > 0 ? `<p><strong>Troco:</strong> ${this.formatCurrency(venda.troco)}</p>` : ''}
                </div>
                
                <div class="modal-actions">
                    <button class="btn secondary" onclick="app.printReceipt()">
                        <i class="fas fa-print"></i>
                        Imprimir
                    </button>
                    <button class="btn primary" onclick="app.closeModal()">Fechar</button>
                </div>
            </div>
        `;

        this.showModal('Comprovante de Venda', receiptContent);
    }

    // Barcode Scanner
    async abrirScanner() {
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ 
                video: { facingMode: 'environment' } 
            });
            
            document.getElementById('scanner-modal').classList.remove('hidden');
            const video = document.getElementById('scanner-video');
            video.srcObject = stream;
            
            this.initBarcodeScanner(video);
            
        } catch (error) {
            this.showToast('Erro ao acessar câmera: ' + error.message, 'error');
        }
    }

    initBarcodeScanner(video) {
        const codeReader = new ZXing.BrowserMultiFormatReader();
        
        codeReader.decodeFromVideoDevice(null, video, (result, err) => {
            if (result) {
                this.processarCodigoBarras(result.text);
                this.fecharScanner();
            }
        });
        
        this.scanner = codeReader;
    }

    async processarCodigoBarras(codigo) {
        try {
            const response = await this.apiCall(`/api/produtos/codigo-barras/${codigo}`);
            
            if (this.currentVenda) {
                await this.adicionarProdutoVenda(response.produto.id);
            } else {
                this.showToast(`Produto encontrado: ${response.produto.nome}`, 'success');
            }
            
        } catch (error) {
            this.showToast('Produto não encontrado', 'error');
        }
    }

    fecharScanner() {
        const modal = document.getElementById('scanner-modal');
        modal.classList.add('hidden');
        
        const video = document.getElementById('scanner-video');
        if (video.srcObject) {
            video.srcObject.getTracks().forEach(track => track.stop());
        }
        
        if (this.scanner) {
            this.scanner.reset();
        }
    }

    // Caixa Management
    async loadCaixa() {
        try {
            const response = await this.apiCall('/api/caixa/status');
            this.updateCaixaPage(response);
        } catch (error) {
            console.error('Erro ao carregar status do caixa:', error);
        }
    }

    updateCaixaPage(caixaData) {
        const caixaPage = document.getElementById('page-caixa');
        if (!caixaPage) return;

        if (caixaData.caixa_aberto) {
            // Show open cash register interface
            caixaPage.innerHTML = this.getCaixaAbertoHTML(caixaData.caixa);
        } else {
            // Show open cash register form
            caixaPage.innerHTML = this.getCaixaFechadoHTML();
        }
    }

    getCaixaFechadoHTML() {
        return `
            <div class="page-header">
                <h2>Controle de Caixa</h2>
                <p>Abra o caixa para começar as vendas</p>
            </div>
            
            <div class="caixa-container">
                <div class="caixa-card">
                    <h3>Abrir Caixa</h3>
                    <form id="abrir-caixa-form">
                        <div class="form-group">
                            <label>Valor Inicial:</label>
                            <input type="number" name="valor_inicial" step="0.01" min="0" value="0" required>
                        </div>
                        <div class="form-group">
                            <label>Observações:</label>
                            <textarea name="observacoes" rows="3"></textarea>
                        </div>
                        <button type="submit" class="btn primary large">
                            <i class="fas fa-cash-register"></i>
                            Abrir Caixa
                        </button>
                    </form>
                </div>
            </div>
        `;
    }

    getCaixaAbertoHTML(caixa) {
        return `
            <div class="page-header">
                <h2>Caixa ${caixa.numero_caixa}</h2>
                <p>Aberto em ${new Date(caixa.data_abertura).toLocaleString('pt-BR')}</p>
            </div>
            
            <div class="caixa-grid">
                <div class="caixa-card">
                    <h3>Resumo do Caixa</h3>
                    <div class="caixa-resumo">
                        <div class="resumo-item">
                            <span>Valor Inicial:</span>
                            <span>${this.formatCurrency(caixa.valor_inicial)}</span>
                        </div>
                        <div class="resumo-item">
                            <span>Vendas em Dinheiro:</span>
                            <span>${this.formatCurrency(caixa.valor_dinheiro || 0)}</span>
                        </div>
                        <div class="resumo-item">
                            <span>Cartão de Crédito:</span>
                            <span>${this.formatCurrency(caixa.valor_cartao_credito || 0)}</span>
                        </div>
                        <div class="resumo-item">
                            <span>Cartão de Débito:</span>
                            <span>${this.formatCurrency(caixa.valor_cartao_debito || 0)}</span>
                        </div>
                        <div class="resumo-item">
                            <span>PIX:</span>
                            <span>${this.formatCurrency(caixa.valor_pix || 0)}</span>
                        </div>
                        <div class="resumo-item total">
                            <span>Total de Vendas:</span>
                            <span>${this.formatCurrency(caixa.valor_vendas || 0)}</span>
                        </div>
                    </div>
                </div>
                
                <div class="caixa-actions">
                    <button class="btn primary large" onclick="app.fecharCaixa()">
                        <i class="fas fa-lock"></i>
                        Fechar Caixa
                    </button>
                </div>
            </div>
        `;
    }

    async abrirCaixa() {
        const modalContent = `
            <form id="abrir-caixa-form">
                <div class="form-group">
                    <label>Valor Inicial:</label>
                    <input type="number" name="valor_inicial" step="0.01" min="0" value="0" required>
                </div>
                <div class="form-group">
                    <label>Observações:</label>
                    <textarea name="observacoes" rows="3"></textarea>
                </div>
                <div class="modal-actions">
                    <button type="button" class="btn secondary" onclick="app.closeModal()">Cancelar</button>
                    <button type="submit" class="btn primary">Abrir Caixa</button>
                </div>
            </form>
        `;

        this.showModal('Abrir Caixa', modalContent);

        document.getElementById('abrir-caixa-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(e.target);
            const data = Object.fromEntries(formData);

            try {
                await this.apiCall('/api/caixa/abrir', 'POST', data);
                this.showToast('Caixa aberto com sucesso!', 'success');
                this.closeModal();
                await this.loadDashboard();
                this.showPage('dashboard');
            } catch (error) {
                this.showToast('Erro ao abrir caixa: ' + error.message, 'error');
            }
        });
    }

    // Funções de Caixa faltantes
    async realizarSangria() {
        const modalContent = `
            <form id="sangria-form">
                <div class="form-group">
                    <label>Valor da Sangria:</label>
                    <input type="number" name="valor" step="0.01" min="0.01" required>
                </div>
                <div class="form-group">
                    <label>Descrição:</label>
                    <input type="text" name="descricao" value="Sangria" required>
                </div>
                <div class="form-group">
                    <label>Observações:</label>
                    <textarea name="observacoes" rows="3"></textarea>
                </div>
                <div class="modal-actions">
                    <button type="button" class="btn secondary" onclick="app.closeModal()">Cancelar</button>
                    <button type="submit" class="btn primary">Realizar Sangria</button>
                </div>
            </form>
        `;

        this.showModal('Realizar Sangria', modalContent);

        document.getElementById('sangria-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(e.target);
            const data = Object.fromEntries(formData);

            try {
                await this.apiCall('/api/caixa/sangria', 'POST', data);
                this.showToast('Sangria realizada com sucesso!', 'success');
                this.closeModal();
                await this.loadCaixa(); // Recarregar a página do caixa
            } catch (error) {
                this.showToast('Erro ao realizar sangria: ' + error.message, 'error');
            }
        });
    }

    async realizarSuprimento() {
        const modalContent = `
            <form id="suprimento-form">
                <div class="form-group">
                    <label>Valor do Suprimento:</label>
                    <input type="number" name="valor" step="0.01" min="0.01" required>
                </div>
                <div class="form-group">
                    <label>Descrição:</label>
                    <input type="text" name="descricao" value="Suprimento" required>
                </div>
                <div class="form-group">
                    <label>Observações:</label>
                    <textarea name="observacoes" rows="3"></textarea>
                </div>
                <div class="modal-actions">
                    <button type="button" class="btn secondary" onclick="app.closeModal()">Cancelar</button>
                    <button type="submit" class="btn primary">Realizar Suprimento</button>
                </div>
            </form>
        `;

        this.showModal('Realizar Suprimento', modalContent);

        document.getElementById('suprimento-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            const formData = new FormData(e.target);
            const data = Object.fromEntries(formData);

            try {
                await this.apiCall('/api/caixa/suprimento', 'POST', data);
                this.showToast('Suprimento realizado com sucesso!', 'success');
                this.closeModal();
                await this.loadCaixa(); // Recarregar a página do caixa
            } catch (error) {
                this.showToast('Erro ao realizar suprimento: ' + error.message, 'error');
            }
        });
    }

    async fecharCaixa() {
        // Primeiro verificar o status atual do caixa para mostrar valores
        let caixaInfo = '';
        try {
            const statusResponse = await this.apiCall('/api/caixa/status');
            if (statusResponse.caixa_aberto && statusResponse.caixa) {
                const caixa = statusResponse.caixa;
                const valorTotal = (caixa.valor_inicial || 0) + (caixa.valor_vendas || 0) + (caixa.total_suprimentos || 0) - (caixa.total_sangrias || 0);
                caixaInfo = `
                    <div class="caixa-info">
                        <h4>Resumo do Caixa:</h4>
                        <p><strong>Valor Inicial:</strong> ${this.formatCurrency(caixa.valor_inicial || 0)}</p>
                        <p><strong>Vendas:</strong> ${this.formatCurrency(caixa.valor_vendas || 0)}</p>
                        <p><strong>Suprimentos:</strong> ${this.formatCurrency(caixa.total_suprimentos || 0)}</p>
                        <p><strong>Sangrias:</strong> ${this.formatCurrency(caixa.total_sangrias || 0)}</p>
                        <p><strong>Total Esperado:</strong> <span style="color: #007bff; font-weight: bold;">${this.formatCurrency(valorTotal)}</span></p>
                        <hr>
                    </div>
                `;
            }
        } catch (error) {
            console.log('Erro ao buscar status do caixa:', error);
        }

        const modalContent = `
            ${caixaInfo}
            <form id="fechar-caixa-form">
                <div class="form-group">
                    <label><strong>Valor Contado no Caixa *:</strong></label>
                    <input type="number" name="valor_contado" step="0.01" min="0" required 
                           placeholder="Digite o valor que foi contado fisicamente">
                    <small style="color: #666;">* Campo obrigatório - Digite exatamente o valor que está no caixa</small>
                </div>
                <div class="form-group">
                    <label>Observações:</label>
                    <textarea name="observacoes" rows="3" placeholder="Observações sobre o fechamento (opcional)"></textarea>
                </div>
                <div class="modal-actions">
                    <button type="button" class="btn secondary" onclick="app.closeModal()">Cancelar</button>
                    <button type="submit" class="btn primary">
                        <i class="fas fa-lock"></i>
                        Fechar Caixa
                    </button>
                </div>
            </form>
        `;

        this.showModal('Fechar Caixa', modalContent);

        document.getElementById('fechar-caixa-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            console.log('🔒 Iniciando fechamento de caixa...');
            
            const formData = new FormData(e.target);
            const data = Object.fromEntries(formData);
            
            console.log('📊 Dados coletados do formulário:', data);

            // Validação adicional
            if (!data.valor_contado || data.valor_contado.trim() === '') {
                console.log('❌ Validação falhou: valor_contado vazio');
                this.showToast('Por favor, digite o valor contado no caixa', 'error');
                return;
            }

            const valorContado = parseFloat(data.valor_contado);
            if (isNaN(valorContado) || valorContado < 0) {
                console.log('❌ Validação falhou: valor_contado inválido:', valorContado);
                this.showToast('Valor contado deve ser um número válido e não negativo', 'error');
                return;
            }

            // Converter para números corretos
            const dadosEnvio = {
                valor_contado: valorContado,
                observacoes: data.observacoes || ''
            };
            
            console.log('🚀 Enviando dados para API:', dadosEnvio);

            try {
                // Desabilitar botão durante o processamento
                const submitBtn = e.target.querySelector('button[type="submit"]');
                const originalText = submitBtn.innerHTML;
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Fechando...';

                const response = await this.apiCall('/api/caixa/fechar', 'POST', dadosEnvio);
                
                console.log('✅ Resposta da API recebida:', response);
                
                this.showToast('Caixa fechado com sucesso!', 'success');
                this.closeModal();
                
                // Mostrar resumo do fechamento se disponível
                if (response.caixa && response.caixa.diferenca_caixa !== undefined) {
                    const diferenca = response.caixa.diferenca_caixa;
                    if (diferenca !== 0) {
                        const tipo = diferenca > 0 ? 'sobra' : 'falta';
                        const cor = diferenca > 0 ? 'success' : 'warning';
                        this.showToast(`Fechamento concluído - ${tipo} de ${this.formatCurrency(Math.abs(diferenca))}`, cor);
                    }
                }
                
                await this.loadDashboard();
                this.showPage('dashboard');
                
            } catch (error) {
                console.error('❌ Erro durante fechamento:', error);
                
                // Reabilitar botão em caso de erro
                const submitBtn = e.target.querySelector('button[type="submit"]');
                if (submitBtn) {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = originalText;
                }
                
                // Mostrar erro detalhado
                let errorMessage = 'Erro interno do servidor';
                if (error.message) {
                    errorMessage = error.message;
                }
                
                this.showToast('Erro ao fechar caixa: ' + errorMessage, 'error');
                console.log('🔍 Detalhes do erro:', {
                    message: error.message,
                    stack: error.stack,
                    dadosEnviados: dadosEnvio
                });
            }
        });
    }

    // Utility Functions
    async apiCall(endpoint, method = 'GET', data = null) {
        console.log(`🌐 API Call iniciada: ${method} ${endpoint}`);
        console.log('📤 Dados sendo enviados:', data);
        
        const config = {
            method,
            headers: {
                'Content-Type': 'application/json',
            },
            credentials: 'include'
        };

        if (data) {
            config.body = JSON.stringify(data);
            console.log('📦 Body serializado:', config.body);
        }

        try {
            console.log('🚀 Fazendo requisição fetch...');
            const response = await fetch(endpoint, config);
            
            console.log(`📨 Response recebida - Status: ${response.status} ${response.statusText}`);
            console.log('📋 Response headers:', Object.fromEntries(response.headers.entries()));
            
            let result;
            const contentType = response.headers.get('content-type');
            
            if (contentType && contentType.includes('application/json')) {
                result = await response.json();
                console.log('📄 Response JSON:', result);
            } else {
                const text = await response.text();
                console.log('📄 Response Text:', text);
                result = { error: 'Resposta não é JSON válido: ' + text };
            }

            if (!response.ok) {
                console.error('❌ Response não OK:', response.status, result);
                throw new Error(result.error || `Erro HTTP ${response.status}: ${response.statusText}`);
            }

            console.log('✅ API Call concluída com sucesso');
            return result;
            
        } catch (fetchError) {
            console.error('🚨 Erro na requisição fetch:', fetchError);
            
            if (fetchError.name === 'TypeError' && fetchError.message.includes('fetch')) {
                throw new Error('Erro de conexão com o servidor. Verifique se o servidor está rodando.');
            }
            
            throw fetchError;
        }
    }

    formatCurrency(value) {
        return new Intl.NumberFormat('pt-BR', {
            style: 'currency',
            currency: 'BRL'
        }).format(value || 0);
    }

    getFormaPagamentoLabel(forma) {
        const labels = {
            'dinheiro': 'Dinheiro',
            'cartao_credito': 'Cartão de Crédito',
            'cartao_debito': 'Cartão de Débito',
            'pix': 'PIX',
            'outros': 'Outros'
        };
        return labels[forma] || forma;
    }

    showModal(title, content) {
        document.getElementById('modal-title').textContent = title;
        document.getElementById('modal-content').innerHTML = content;
        document.getElementById('modal-overlay').classList.remove('hidden');
    }

    closeModal() {
        document.getElementById('modal-overlay').classList.add('hidden');
        document.getElementById('scanner-modal').classList.add('hidden');
    }

    showToast(message, type = 'info') {
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.innerHTML = `
            <div>${message}</div>
            <button onclick="this.parentElement.remove()" style="background: none; border: none; float: right; cursor: pointer;">×</button>
        `;

        document.getElementById('toast-container').appendChild(toast);

        setTimeout(() => {
            toast.remove();
        }, 5000);
    }

    showError(elementId, message) {
        const errorElement = document.getElementById(elementId);
        if (errorElement) {
            errorElement.textContent = message;
            errorElement.classList.remove('hidden');
        }
    }

    startDateTime() {
        const updateDateTime = () => {
            const now = new Date();
            const dateElement = document.getElementById('current-date');
            const timeElement = document.getElementById('current-time');

            if (dateElement) {
                dateElement.textContent = now.toLocaleDateString('pt-BR', {
                    weekday: 'long',
                    year: 'numeric',
                    month: 'long',
                    day: 'numeric'
                });
            }

            if (timeElement) {
                timeElement.textContent = now.toLocaleTimeString('pt-BR');
            }
        };

        updateDateTime();
        setInterval(updateDateTime, 1000);
    }

    toggleSidebar() {
        const mainApp = document.getElementById('main-app');
        const sidebar = document.getElementById('sidebar');
        
        if (window.innerWidth <= 768) {
            sidebar.classList.toggle('open');
        } else {
            mainApp.classList.toggle('sidebar-collapsed');
        }
    }

    // Funções do menu do usuário
    toggleUserMenu() {
        const dropdown = document.getElementById('user-dropdown');
        if (dropdown) {
            dropdown.classList.toggle('hidden');
            
            // Fechar menu ao clicar fora
            if (!dropdown.classList.contains('hidden')) {
                document.addEventListener('click', function closeMenu(e) {
                    if (!e.target.closest('.user-menu')) {
                        dropdown.classList.add('hidden');
                        document.removeEventListener('click', closeMenu);
                    }
                });
            }
        }
    }

    togglePassword() {
        const passwordInput = document.getElementById('password');
        const toggleBtn = document.querySelector('.toggle-password i');
        
        if (passwordInput.type === 'password') {
            passwordInput.type = 'text';
            toggleBtn.className = 'fas fa-eye-slash';
        } else {
            passwordInput.type = 'password';
            toggleBtn.className = 'fas fa-eye';
        }
    }

    // Produtos page
    async loadProdutos() {
        try {
            console.log('Carregando produtos...');
            const response = await this.apiCall('/api/produtos?per_page=50');
            console.log('Resposta dos produtos:', response);
            const produtosContainer = document.getElementById('produtos-container');
            
            if (!produtosContainer) {
                console.error('Container produtos-container não encontrado');
                return;
            }

            produtosContainer.innerHTML = `
                <div class="page-header">
                    <h2>Produtos</h2>
                    <button class="btn btn-primary" onclick="app.showAddProdutoModal()">
                        <i class="fas fa-plus"></i> Novo Produto
                    </button>
                </div>
                
                <div class="filters-bar">
                    <input type="text" id="produto-filter" placeholder="Buscar produto..." 
                           onkeyup="app.filterProdutos()">
                    <select id="categoria-filter" onchange="app.filterProdutos()">
                        <option value="">Todas as categorias</option>
                    </select>
                </div>
                
                <div class="produtos-grid" id="produtos-list">
                    ${response.produtos.map(produto => `
                        <div class="produto-card ${!produto.ativo ? 'produto-inativo' : ''}">
                            <div class="produto-info">
                                <div class="produto-header">
                                    <h4>${produto.nome}</h4>
                                    <span class="status-badge ${produto.ativo ? 'ativo' : 'inativo'}">
                                        ${produto.ativo ? 'Ativo' : 'Inativo'}
                                    </span>
                                </div>
                                <p class="produto-codigo">${produto.codigo_barras || 'Sem código'}</p>
                                <div class="produto-preco">${this.formatCurrency(produto.preco_venda)}</div>
                                <div class="produto-estoque ${produto.estoque_atual <= produto.estoque_minimo ? 'baixo' : ''}">
                                    Estoque: ${produto.estoque_atual}
                                    ${produto.estoque_atual <= produto.estoque_minimo ? ' <i class="fas fa-exclamation-triangle"></i>' : ''}
                                </div>
                            </div>
                            <div class="produto-actions">
                                <button class="btn btn-sm btn-secondary" onclick="app.editProduto(${produto.id})" title="Editar">
                                    <i class="fas fa-edit"></i>
                                </button>
                                <button class="btn btn-sm btn-danger" onclick="app.deleteProduto(${produto.id})" title="Excluir">
                                    <i class="fas fa-trash"></i>
                                </button>
                            </div>
                        </div>
                    `).join('')}
                </div>
            `;

            // Load categories for filter
            await this.loadCategoriasFilter();
            
        } catch (error) {
            console.error('Erro ao carregar produtos:', error);
            this.showToast('Erro ao carregar produtos: ' + error.message, 'error');
        }
    }

    // Vendas page
    async loadVendas() {
        try {
            const response = await this.apiCall('/api/vendas?per_page=50');
            const vendasContainer = document.getElementById('vendas-container');
            
            if (!vendasContainer) {
                console.error('Container vendas-container não encontrado');
                return;
            }

            vendasContainer.innerHTML = `
                <div class="page-header">
                    <h2>Consultar Vendas</h2>
                    <div class="header-actions">
                        <input type="date" id="data-inicio" onchange="app.filterVendas()">
                        <input type="date" id="data-fim" onchange="app.filterVendas()">
                        <button class="btn btn-secondary" onclick="app.exportarVendas()">
                            <i class="fas fa-download"></i> Exportar
                        </button>
                    </div>
                </div>
                
                <div class="vendas-stats">
                    <div class="stat-card">
                        <h4>Total de Vendas</h4>
                        <div class="stat-value">${response.total || 0}</div>
                    </div>
                    <div class="stat-card">
                        <h4>Valor Total</h4>
                        <div class="stat-value">${this.formatCurrency(response.valor_total || 0)}</div>
                    </div>
                </div>
                
                <div class="vendas-table">
                    <table>
                        <thead>
                            <tr>
                                <th>Número</th>
                                <th>Data</th>
                                <th>Cliente</th>
                                <th>Vendedor</th>
                                <th>Total</th>
                                <th>Status</th>
                                <th>Ações</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${response.vendas.map(venda => `
                                <tr>
                                    <td>${venda.numero_venda}</td>
                                    <td>${new Date(venda.data_venda).toLocaleDateString('pt-BR')}</td>
                                    <td>${venda.cliente_nome || 'Cliente Avulso'}</td>
                                    <td>${venda.vendedor_nome}</td>
                                    <td>${this.formatCurrency(venda.total)}</td>
                                    <td><span class="status ${venda.status}">${venda.status}</span></td>
                                    <td>
                                        <button class="btn btn-sm btn-secondary" onclick="app.viewVenda(${venda.id})">
                                            <i class="fas fa-eye"></i>
                                        </button>
                                        <button class="btn btn-sm btn-primary" onclick="app.printVenda(${venda.id})">
                                            <i class="fas fa-print"></i>
                                        </button>
                                    </td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
            `;
            
        } catch (error) {
            console.error('Erro ao carregar vendas:', error);
            this.showToast('Erro ao carregar vendas: ' + error.message, 'error');
        }
    }

    // Clientes page
    async loadClientes() {
        try {
            const response = await this.apiCall('/api/clientes?per_page=50');
            const clientesContainer = document.getElementById('clientes-container');
            
            if (!clientesContainer) {
                console.error('Container clientes-container não encontrado');
                return;
            }

            clientesContainer.innerHTML = `
                <div class="page-header">
                    <h2>Clientes</h2>
                    <button class="btn btn-primary" onclick="app.showAddClienteModal()">
                        <i class="fas fa-plus"></i> Novo Cliente
                    </button>
                </div>
                
                <div class="filters-bar">
                    <input type="text" id="cliente-filter" placeholder="Buscar cliente..." 
                           onkeyup="app.filterClientes()">
                </div>
                
                <div class="clientes-grid" id="clientes-list">
                    ${response.clientes.map(cliente => `
                        <div class="cliente-card">
                            <div class="cliente-info">
                                <h4>${cliente.nome}</h4>
                                <p class="cliente-email">${cliente.email || 'Sem email'}</p>
                                <p class="cliente-telefone">${cliente.telefone || 'Sem telefone'}</p>
                                <div class="cliente-stats">
                                    <span>Total compras: ${this.formatCurrency(cliente.total_compras || 0)}</span>
                                </div>
                            </div>
                            <div class="cliente-actions">
                                <button class="btn btn-sm btn-secondary" onclick="app.editCliente(${cliente.id})">
                                    <i class="fas fa-edit"></i>
                                </button>
                                <button class="btn btn-sm btn-info" onclick="app.viewClienteVendas(${cliente.id})">
                                    <i class="fas fa-shopping-cart"></i>
                                </button>
                                <button class="btn btn-sm btn-danger" onclick="app.deleteCliente(${cliente.id})">
                                    <i class="fas fa-trash"></i>
                                </button>
                            </div>
                        </div>
                    `).join('')}
                </div>
            `;
            
        } catch (error) {
            console.error('Erro ao carregar clientes:', error);
            this.showToast('Erro ao carregar clientes: ' + error.message, 'error');
        }
    }

    // Relatórios page
    async loadRelatorios() {
        try {
            const relatoriosContainer = document.getElementById('relatorios-container');
            
            if (!relatoriosContainer) {
                console.error('Container relatorios-container não encontrado');
                return;
            }

            relatoriosContainer.innerHTML = `
                <div class="page-header">
                    <h2>Relatórios</h2>
                </div>
                
                <div class="relatorios-grid">
                    <div class="relatorio-card">
                        <h4>Vendas por Período</h4>
                        <p>Relatório detalhado de vendas por período</p>
                        <div class="relatorio-form">
                            <input type="date" id="vendas-inicio" placeholder="Data início">
                            <input type="date" id="vendas-fim" placeholder="Data fim">
                            <button class="btn btn-primary" onclick="app.gerarRelatorioVendas()">
                                <i class="fas fa-chart-bar"></i> Gerar
                            </button>
                        </div>
                    </div>
                    
                    <div class="relatorio-card">
                        <h4>Produtos Mais Vendidos</h4>
                        <p>Top produtos por quantidade vendida</p>
                        <div class="relatorio-form">
                            <select id="periodo-produtos">
                                <option value="7">Últimos 7 dias</option>
                                <option value="30">Últimos 30 dias</option>
                                <option value="90">Últimos 90 dias</option>
                            </select>
                            <button class="btn btn-primary" onclick="app.gerarRelatorioProdutos()">
                                <i class="fas fa-box"></i> Gerar
                            </button>
                        </div>
                    </div>
                    
                    <div class="relatorio-card">
                        <h4>Clientes Top</h4>
                        <p>Clientes com maior volume de compras</p>
                        <div class="relatorio-form">
                            <select id="periodo-clientes">
                                <option value="30">Últimos 30 dias</option>
                                <option value="90">Últimos 90 dias</option>
                                <option value="365">Último ano</option>
                            </select>
                            <button class="btn btn-primary" onclick="app.gerarRelatorioClientes()">
                                <i class="fas fa-users"></i> Gerar
                            </button>
                        </div>
                    </div>
                    
                    <div class="relatorio-card">
                        <h4>Estoque Baixo</h4>
                        <p>Produtos com estoque abaixo do mínimo</p>
                        <div class="relatorio-form">
                            <button class="btn btn-warning" onclick="app.gerarRelatorioEstoque()">
                                <i class="fas fa-exclamation-triangle"></i> Verificar
                            </button>
                        </div>
                    </div>
                </div>
                
                <div id="relatorio-resultado" class="relatorio-resultado hidden">
                    <!-- Resultado dos relatórios será exibido aqui -->
                </div>
            `;
            
        } catch (error) {
            console.error('Erro ao carregar relatórios:', error);
            this.showToast('Erro ao carregar relatórios: ' + error.message, 'error');
        }
    }

    async buscarProduto() {
        const searchTerm = document.getElementById('produto-search').value.trim();
        if (!searchTerm) {
            // Se não tem termo de busca, recarregar todos os produtos
            await this.loadProdutosGrid();
            return;
        }

        try {
            let response;
            
            // Se parece com código de barras (só números), tentar busca específica primeiro
            if (/^\d+$/.test(searchTerm)) {
                try {
                    const barcodeResponse = await this.apiCall(`/api/produtos/codigo-barras/${searchTerm}`);
                    if (barcodeResponse.produto) {
                        // Encontrou produto por código de barras exato
                        const produto = barcodeResponse.produto;
                        const produtosGrid = document.getElementById('produtos-grid');
                        produtosGrid.innerHTML = `
                            <div class="produto-card highlighted" onclick="app.adicionarProdutoVenda(${produto.id})">
                                <h4>${produto.nome}</h4>
                                <div class="codigo">${produto.codigo_barras || produto.codigo_interno}</div>
                                <div class="preco">${this.formatCurrency(produto.preco_venda)}</div>
                                <div class="estoque">Estoque: ${produto.estoque_atual}</div>
                                <div class="match-info">✓ Código de barras exato</div>
                            </div>
                        `;
                        return;
                    }
                } catch (error) {
                    // Se não encontrou por código exato, continuar com busca geral
                    console.log('Produto não encontrado por código exato, fazendo busca geral...');
                }
            }
            
            // Buscar produtos por nome ou código (busca geral)
            response = await this.apiCall(`/api/produtos?search=${encodeURIComponent(searchTerm)}&ativo=true&per_page=50`);
            const produtosGrid = document.getElementById('produtos-grid');
            
            if (response.produtos && response.produtos.length > 0) {
                produtosGrid.innerHTML = response.produtos.map(produto => `
                    <div class="produto-card" onclick="app.adicionarProdutoVenda(${produto.id})">
                        <h4>${produto.nome}</h4>
                        <div class="codigo">${produto.codigo_barras || produto.codigo_interno}</div>
                        <div class="preco">${this.formatCurrency(produto.preco_venda)}</div>
                        <div class="estoque">Estoque: ${produto.estoque_atual}</div>
                    </div>
                `).join('');
                
                this.showToast(`${response.produtos.length} produto(s) encontrado(s)`, 'success');
            } else {
                produtosGrid.innerHTML = `
                    <div class="no-results">
                        <i class="fas fa-search"></i>
                        <p>Nenhum produto encontrado para "${searchTerm}"</p>
                        <button class="btn secondary" onclick="app.loadProdutosGrid()">
                            Mostrar todos os produtos
                        </button>
                    </div>
                `;
                this.showToast('Nenhum produto encontrado', 'warning');
            }
            
        } catch (error) {
            console.error('Erro ao buscar produtos:', error);
            this.showToast('Erro ao buscar produtos: ' + error.message, 'error');
        }
    }

    async cancelarVenda() {
        try {
            if (this.currentVenda && this.currentVenda.id) {
                // Para vendas temporárias, apenas limpar
                if (typeof this.currentVenda.id === 'string' && this.currentVenda.id.startsWith('temp_')) {
                    this.showToast('Venda cancelada', 'success');
                } else {
                    // Cancelar a venda no servidor
                    await this.apiCall(`/api/vendas/${this.currentVenda.id}/cancelar`, 'POST');
                    this.showToast('Venda cancelada com sucesso', 'success');
                }
            }
            
            // Limpar venda atual
            this.currentVenda = null;
            
            // Voltar para o dashboard
            this.showPage('dashboard');
            
        } catch (error) {
            this.showToast('Erro ao cancelar venda: ' + error.message, 'error');
            console.error('Erro ao cancelar venda:', error);
            
            // Mesmo com erro, limpar a venda local
            this.currentVenda = null;
            this.showPage('dashboard');
        }
    }

    printReceipt() {
        window.print();
    }

    // Carregar página de categorias
    async loadCategorias() {
        try {
            const container = document.getElementById('categorias-container');
            
            // Buscar categorias do servidor
            const response = await this.apiCall('/api/categorias');
            const categorias = response.categorias || [];
            
            container.innerHTML = `
                <div class="page-header">
                    <h2>Categorias</h2>
                    <div class="page-actions">
                        <button class="btn primary" onclick="app.showAddCategoriaModal()">
                            <i class="fas fa-plus"></i>
                            Nova Categoria
                        </button>
                    </div>
                </div>
                
                <div class="content-section">
                    <div class="filters-section">
                        <input type="text" id="categoria-search" placeholder="Buscar categoria..." onkeyup="app.filterCategorias()">
                    </div>
                    
                    <div class="table-container">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>ID</th>
                                    <th>Nome</th>
                                    <th>Descrição</th>
                                    <th>Status</th>
                                    <th>Ações</th>
                                </tr>
                            </thead>
                            <tbody id="categorias-tbody">
                                ${categorias.map(categoria => `
                                    <tr>
                                        <td>${categoria.id}</td>
                                        <td>${categoria.nome}</td>
                                        <td>${categoria.descricao || '-'}</td>
                                        <td>
                                            <span class="status ${categoria.ativa ? 'active' : 'inactive'}">
                                                ${categoria.ativa ? 'Ativa' : 'Inativa'}
                                            </span>
                                        </td>
                                        <td>
                                            <button class="btn-icon" onclick="app.editCategoria(${categoria.id})" title="Editar">
                                                <i class="fas fa-edit"></i>
                                            </button>
                                            <button class="btn-icon danger" onclick="app.deleteCategoria(${categoria.id})" title="Excluir">
                                                <i class="fas fa-trash"></i>
                                            </button>
                                        </td>
                                    </tr>
                                `).join('')}
                            </tbody>
                        </table>
                    </div>
                </div>
            `;
        } catch (error) {
            console.error('Erro ao carregar categorias:', error);
            this.showToast('Erro ao carregar categorias: ' + error.message, 'error');
        }
    }

    // Carregar página de estoque
    async loadEstoque() {
        try {
            const container = document.getElementById('estoque-container');
            
            // Buscar produtos com estoque baixo
            const response = await this.apiCall('/api/produtos/estoque-baixo');
            const produtosEstoqueBaixo = response.produtos || [];
            
            container.innerHTML = `
                <div class="page-header">
                    <h2>Controle de Estoque</h2>
                    <div class="page-actions">
                        <button class="btn primary" onclick="app.showAjusteEstoqueModal()">
                            <i class="fas fa-boxes"></i>
                            Ajustar Estoque
                        </button>
                        <button class="btn secondary" onclick="app.showRelatorioEstoque()">
                            <i class="fas fa-chart-line"></i>
                            Relatório de Estoque
                        </button>
                    </div>
                </div>
                
                <div class="content-section">
                    <div class="stats-grid">
                        <div class="stat-card alert">
                            <div class="stat-icon">
                                <i class="fas fa-exclamation-triangle"></i>
                            </div>
                            <div class="stat-content">
                                <h3>${produtosEstoqueBaixo.length}</h3>
                                <p>Produtos com estoque baixo</p>
                            </div>
                        </div>
                    </div>
                    
                    ${produtosEstoqueBaixo.length > 0 ? `
                        <div class="alert-section">
                            <h3><i class="fas fa-exclamation-triangle"></i> Produtos com Estoque Baixo</h3>
                            <div class="table-container">
                                <table class="data-table">
                                    <thead>
                                        <tr>
                                            <th>Código</th>
                                            <th>Produto</th>
                                            <th>Estoque Atual</th>
                                            <th>Estoque Mínimo</th>
                                            <th>Ações</th>
                                        </tr>
                                    </thead>
                                    <tbody>
                                        ${produtosEstoqueBaixo.map(produto => `
                                            <tr>
                                                <td>${produto.codigo_interno}</td>
                                                <td>${produto.nome}</td>
                                                <td class="text-danger">${produto.estoque_atual}</td>
                                                <td>${produto.estoque_minimo}</td>
                                                <td>
                                                    <button class="btn btn-sm primary" onclick="app.ajustarEstoqueProduto(${produto.id})">
                                                        <i class="fas fa-plus"></i> Repor
                                                    </button>
                                                </td>
                                            </tr>
                                        `).join('')}
                                    </tbody>
                                </table>
                            </div>
                        </div>
                    ` : `
                        <div class="empty-state">
                            <i class="fas fa-check-circle"></i>
                            <h3>Estoque em Dia</h3>
                            <p>Todos os produtos estão com estoque adequado.</p>
                        </div>
                    `}
                </div>
            `;
        } catch (error) {
            console.error('Erro ao carregar estoque:', error);
            this.showToast('Erro ao carregar estoque: ' + error.message, 'error');
        }
    }

    // Funções do menu do usuário
    toggleSidebar() {
        const sidebar = document.querySelector('.sidebar');
        if (sidebar) {
            sidebar.classList.toggle('collapsed');
        }
    }

    showProfile() {
        this.showModal('Perfil do Usuário', `
            <div class="profile-form">
                <h3>Informações do Usuário</h3>
                <div class="form-group">
                    <label>Nome:</label>
                    <span>${this.currentUser?.nome_completo || 'N/A'}</span>
                </div>
                <div class="form-group">
                    <label>Usuário:</label>
                    <span>${this.currentUser?.username || 'N/A'}</span>
                </div>
                <div class="form-group">
                    <label>Email:</label>
                    <span>${this.currentUser?.email || 'N/A'}</span>
                </div>
                <div class="form-group">
                    <label>Perfil:</label>
                    <span>${this.currentUser?.perfil || 'N/A'}</span>
                </div>
                <div class="modal-actions">
                    <button class="btn primary" onclick="app.closeModal()">Fechar</button>
                </div>
            </div>
        `);
    }

    showSettings() {
        this.showModal('Configurações', `
            <div class="settings-form">
                <h3>Configurações do Sistema</h3>
                <div class="form-group">
                    <label for="theme-select">Tema:</label>
                    <select id="theme-select">
                        <option value="light">Claro</option>
                        <option value="dark">Escuro</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="notifications">Notificações:</label>
                    <input type="checkbox" id="notifications" checked>
                </div>
                <div class="modal-actions">
                    <button class="btn secondary" onclick="app.closeModal()">Cancelar</button>
                    <button class="btn primary" onclick="app.saveSettings()">Salvar</button>
                </div>
            </div>
        `);
    }

    saveSettings() {
        // Implementar salvamento das configurações
        this.showToast('Configurações salvas com sucesso!', 'success');
        this.closeModal();
    }

    // Modal para adicionar novo produto
    async showAddProdutoModal() {
        const modalContent = `
            <form id="add-produto-form">
                <div class="form-row">
                    <div class="form-group">
                        <label>Nome do Produto *:</label>
                        <input type="text" name="nome" required>
                    </div>
                    <div class="form-group">
                        <label>Código de Barras:</label>
                        <input type="text" name="codigo_barras">
                    </div>
                </div>
                
                <div class="form-row">
                    <div class="form-group">
                        <label>Preço de Custo:</label>
                        <input type="number" name="preco_custo" step="0.01" min="0">
                    </div>
                    <div class="form-group">
                        <label>Preço de Venda *:</label>
                        <input type="number" name="preco_venda" step="0.01" min="0" required>
                    </div>
                </div>
                
                <div class="form-row">
                    <div class="form-group">
                        <label>Estoque Inicial:</label>
                        <input type="number" name="estoque_inicial" min="0" value="0">
                    </div>
                    <div class="form-group">
                        <label>Estoque Mínimo:</label>
                        <input type="number" name="estoque_minimo" min="0" value="1">
                    </div>
                </div>
                
                <div class="form-group">
                    <label>Categoria:</label>
                    <select name="categoria_id" id="produto-categoria-select">
                        <option value="">Selecione uma categoria</option>
                    </select>
                </div>
                
                <div class="form-group">
                    <label>Descrição:</label>
                    <textarea name="descricao" rows="3"></textarea>
                </div>
                
                <div class="form-group">
                    <label>
                        <input type="checkbox" name="ativo" checked>
                        Produto ativo
                    </label>
                </div>
                
                <div class="modal-actions">
                    <button type="button" class="btn secondary" onclick="app.closeModal()">Cancelar</button>
                    <button type="submit" class="btn primary">Salvar Produto</button>
                </div>
            </form>
        `;

        this.showModal('Novo Produto', modalContent);

        // Carregar categorias no select
        await this.loadCategoriasInSelect('produto-categoria-select');

        // Adicionar event listener para o formulário
        document.getElementById('add-produto-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            await this.saveProduto(e.target);
        });
    }

    // Salvar novo produto
    async saveProduto(form) {
        const formData = new FormData(form);
        const data = Object.fromEntries(formData);
        
        // Converter checkbox para boolean
        data.ativo = formData.has('ativo');

        try {
            await this.apiCall('/api/produtos', 'POST', data);
            this.showToast('Produto adicionado com sucesso!', 'success');
            this.closeModal();
            await this.loadProdutos(); // Recarregar a lista de produtos
        } catch (error) {
            this.showToast('Erro ao adicionar produto: ' + error.message, 'error');
        }
    }

    // Modal para adicionar novo cliente
    showAddClienteModal() {
        const modalContent = `
            <form id="add-cliente-form">
                <div class="form-row">
                    <div class="form-group">
                        <label>Nome Completo *:</label>
                        <input type="text" name="nome" required>
                    </div>
                    <div class="form-group">
                        <label>CPF:</label>
                        <input type="text" name="cpf" placeholder="000.000.000-00">
                    </div>
                </div>
                
                <div class="form-row">
                    <div class="form-group">
                        <label>Email:</label>
                        <input type="email" name="email">
                    </div>
                    <div class="form-group">
                        <label>Telefone:</label>
                        <input type="tel" name="telefone" placeholder="(00) 00000-0000">
                    </div>
                </div>
                
                <div class="form-group">
                    <label>Data de Nascimento:</label>
                    <input type="date" name="data_nascimento">
                </div>
                
                <h4>Endereço</h4>
                <div class="form-row">
                    <div class="form-group">
                        <label>CEP:</label>
                        <input type="text" name="cep" placeholder="00000-000">
                    </div>
                    <div class="form-group">
                        <label>Logradouro:</label>
                        <input type="text" name="logradouro">
                    </div>
                </div>
                
                <div class="form-row">
                    <div class="form-group">
                        <label>Número:</label>
                        <input type="text" name="numero">
                    </div>
                    <div class="form-group">
                        <label>Complemento:</label>
                        <input type="text" name="complemento">
                    </div>
                </div>
                
                <div class="form-row">
                    <div class="form-group">
                        <label>Bairro:</label>
                        <input type="text" name="bairro">
                    </div>
                    <div class="form-group">
                        <label>Cidade:</label>
                        <input type="text" name="cidade">
                    </div>
                </div>
                
                <div class="form-row">
                    <div class="form-group">
                        <label>Estado:</label>
                        <select name="estado">
                            <option value="">Selecione...</option>
                            <option value="AC">Acre</option>
                            <option value="AL">Alagoas</option>
                            <option value="AP">Amapá</option>
                            <option value="AM">Amazonas</option>
                            <option value="BA">Bahia</option>
                            <option value="CE">Ceará</option>
                            <option value="DF">Distrito Federal</option>
                            <option value="ES">Espírito Santo</option>
                            <option value="GO">Goiás</option>
                            <option value="MA">Maranhão</option>
                            <option value="MT">Mato Grosso</option>
                            <option value="MS">Mato Grosso do Sul</option>
                            <option value="MG">Minas Gerais</option>
                            <option value="PA">Pará</option>
                            <option value="PB">Paraíba</option>
                            <option value="PR">Paraná</option>
                            <option value="PE">Pernambuco</option>
                            <option value="PI">Piauí</option>
                            <option value="RJ">Rio de Janeiro</option>
                            <option value="RN">Rio Grande do Norte</option>
                            <option value="RS">Rio Grande do Sul</option>
                            <option value="RO">Rondônia</option>
                            <option value="RR">Roraima</option>
                            <option value="SC">Santa Catarina</option>
                            <option value="SP">São Paulo</option>
                            <option value="SE">Sergipe</option>
                            <option value="TO">Tocantins</option>
                        </select>
                    </div>
                </div>
                
                <div class="form-group">
                    <label>Observações:</label>
                    <textarea name="observacoes" rows="3"></textarea>
                </div>
                
                <div class="modal-actions">
                    <button type="button" class="btn secondary" onclick="app.closeModal()">Cancelar</button>
                    <button type="submit" class="btn primary">Salvar Cliente</button>
                </div>
            </form>
        `;

        this.showModal('Novo Cliente', modalContent);

        // Adicionar event listener para o formulário
        document.getElementById('add-cliente-form').addEventListener('submit', async (e) => {
            e.preventDefault();
            await this.saveCliente(e.target);
        });
    }

    // Salvar novo cliente
    async saveCliente(form) {
        const formData = new FormData(form);
        const data = Object.fromEntries(formData);

        try {
            await this.apiCall('/api/clientes', 'POST', data);
            this.showToast('Cliente adicionado com sucesso!', 'success');
            this.closeModal();
            await this.loadClientes(); // Recarregar a lista de clientes
        } catch (error) {
            this.showToast('Erro ao adicionar cliente: ' + error.message, 'error');
        }
    }

    // Editar produto
    async editProduto(produtoId) {
        try {
            const response = await this.apiCall(`/api/produtos/${produtoId}`);
            const produto = response.produto;
            
            const modalContent = `
                <form id="edit-produto-form">
                    <div class="form-row">
                        <div class="form-group">
                            <label>Nome do Produto *:</label>
                            <input type="text" name="nome" value="${produto.nome}" required>
                        </div>
                        <div class="form-group">
                            <label>Código de Barras:</label>
                            <input type="text" name="codigo_barras" value="${produto.codigo_barras || ''}">
                        </div>
                    </div>
                    
                    <div class="form-row">
                        <div class="form-group">
                            <label>Preço de Custo:</label>
                            <input type="number" name="preco_custo" step="0.01" min="0" value="${produto.preco_custo || ''}">
                        </div>
                        <div class="form-group">
                            <label>Preço de Venda *:</label>
                            <input type="number" name="preco_venda" step="0.01" min="0" value="${produto.preco_venda}" required>
                        </div>
                    </div>
                    
                    <div class="form-row">
                        <div class="form-group">
                            <label>Estoque Atual:</label>
                            <input type="number" name="estoque_atual" min="0" value="${produto.estoque_atual}">
                        </div>
                        <div class="form-group">
                            <label>Estoque Mínimo:</label>
                            <input type="number" name="estoque_minimo" min="0" value="${produto.estoque_minimo}">
                        </div>
                    </div>
                    
                    <div class="form-group">
                        <label>Descrição:</label>
                        <textarea name="descricao" rows="3">${produto.descricao || ''}</textarea>
                    </div>
                    
                    <div class="form-group">
                        <label>
                            <input type="checkbox" name="ativo" ${produto.ativo ? 'checked' : ''}>
                            Produto ativo
                        </label>
                    </div>
                    
                    <div class="modal-actions">
                        <button type="button" class="btn secondary" onclick="app.closeModal()">Cancelar</button>
                        <button type="submit" class="btn primary">Salvar Alterações</button>
                    </div>
                </form>
            `;

            this.showModal('Editar Produto', modalContent);

            document.getElementById('edit-produto-form').addEventListener('submit', async (e) => {
                e.preventDefault();
                await this.updateProduto(produtoId, e.target);
            });

        } catch (error) {
            this.showToast('Erro ao carregar produto: ' + error.message, 'error');
        }
    }

    // Atualizar produto
    async updateProduto(produtoId, form) {
        const formData = new FormData(form);
        const data = Object.fromEntries(formData);
        data.ativo = formData.has('ativo');

        try {
            await this.apiCall(`/api/produtos/${produtoId}`, 'PUT', data);
            this.showToast('Produto atualizado com sucesso!', 'success');
            this.closeModal();
            await this.loadProdutos();
        } catch (error) {
            this.showToast('Erro ao atualizar produto: ' + error.message, 'error');
        }
    }

    // Deletar produto
    async deleteProduto(produtoId) {
        console.log('=== INÍCIO EXCLUSÃO PRODUTO ===');
        console.log('Produto ID:', produtoId);
        
        const confirmMsg = 'ATENÇÃO: Tem certeza que deseja excluir este produto?\n\n' +
                          '⚠️  Esta exclusão é PERMANENTE e irá:\n' +
                          '• Remover o produto definitivamente\n' +
                          '• Remover histórico de vendas relacionado\n' +
                          '• Esta ação NÃO pode ser desfeita\n\n' +
                          'Clique OK para confirmar a exclusão ou Cancelar para abortar.';
        
        if (confirm(confirmMsg)) {
            console.log('✅ Usuário confirmou exclusão');
            
            try {
                console.log('🔄 Fazendo chamada para API...');
                const url = `/api/produtos/${produtoId}?force=true`;
                console.log('URL:', url);
                
                const response = await fetch(url, {
                    method: 'DELETE',
                    headers: {
                        'Content-Type': 'application/json',
                        'Accept': 'application/json'
                    },
                    credentials: 'same-origin'
                });
                
                console.log('📡 Resposta recebida:', response.status, response.statusText);
                
                if (response.ok) {
                    const data = await response.json();
                    console.log('✅ Dados da resposta:', data);
                    
                    this.showToast('✅ Produto excluído com sucesso!', 'success');
                    await this.loadProdutos();
                    
                } else {
                    const errorData = await response.text();
                    console.error('❌ Erro na resposta:', errorData);
                    
                    let mensagem = 'Erro ao excluir produto';
                    if (response.status === 404) {
                        mensagem = 'Produto não encontrado';
                    } else if (response.status === 500) {
                        mensagem = 'Erro interno do servidor';
                    } else if (response.status === 403) {
                        mensagem = 'Sem permissão para excluir';
                    }
                    
                    this.showToast(mensagem, 'error');
                }
                
            } catch (error) {
                console.error('❌ Erro na requisição:', error);
                this.showToast('Erro de conexão - verifique se o servidor está rodando', 'error');
            }
        } else {
            console.log('❌ Usuário cancelou exclusão');
        }
        
        console.log('=== FIM EXCLUSÃO PRODUTO ===');
    }

    // Editar cliente
    async editCliente(clienteId) {
        try {
            const response = await this.apiCall(`/api/clientes/${clienteId}`);
            const cliente = response.cliente;
            
            const modalContent = `
                <form id="edit-cliente-form">
                    <div class="form-row">
                        <div class="form-group">
                            <label>Nome Completo *:</label>
                            <input type="text" name="nome" value="${cliente.nome}" required>
                        </div>
                        <div class="form-group">
                            <label>CPF:</label>
                            <input type="text" name="cpf" value="${cliente.cpf || ''}">
                        </div>
                    </div>
                    
                    <div class="form-row">
                        <div class="form-group">
                            <label>Email:</label>
                            <input type="email" name="email" value="${cliente.email || ''}">
                        </div>
                        <div class="form-group">
                            <label>Telefone:</label>
                            <input type="tel" name="telefone" value="${cliente.telefone || ''}">
                        </div>
                    </div>
                    
                    <div class="form-group">
                        <label>Data de Nascimento:</label>
                        <input type="date" name="data_nascimento" value="${cliente.data_nascimento || ''}">
                    </div>
                    
                    <div class="form-group">
                        <label>Observações:</label>
                        <textarea name="observacoes" rows="3">${cliente.observacoes || ''}</textarea>
                    </div>
                    
                    <div class="modal-actions">
                        <button type="button" class="btn secondary" onclick="app.closeModal()">Cancelar</button>
                        <button type="submit" class="btn primary">Salvar Alterações</button>
                    </div>
                </form>
            `;

            this.showModal('Editar Cliente', modalContent);

            document.getElementById('edit-cliente-form').addEventListener('submit', async (e) => {
                e.preventDefault();
                await this.updateCliente(clienteId, e.target);
            });

        } catch (error) {
            this.showToast('Erro ao carregar cliente: ' + error.message, 'error');
        }
    }

    // Atualizar cliente
    async updateCliente(clienteId, form) {
        const formData = new FormData(form);
        const data = Object.fromEntries(formData);

        try {
            await this.apiCall(`/api/clientes/${clienteId}`, 'PUT', data);
            this.showToast('Cliente atualizado com sucesso!', 'success');
            this.closeModal();
            await this.loadClientes();
        } catch (error) {
            this.showToast('Erro ao atualizar cliente: ' + error.message, 'error');
        }
    }

    // Deletar cliente
    async deleteCliente(clienteId) {
        console.log('=== INÍCIO EXCLUSÃO CLIENTE ===');
        console.log('Cliente ID:', clienteId);
        
        const confirmMsg = 'ATENÇÃO: Tem certeza que deseja excluir este cliente?\n\n' +
                          '⚠️  Esta exclusão é PERMANENTE e irá:\n' +
                          '• Remover o cliente definitivamente\n' +
                          '• Manter histórico de vendas (cliente será marcado como "Cliente Removido")\n' +
                          '• Esta ação NÃO pode ser desfeita\n\n' +
                          'Clique OK para confirmar a exclusão ou Cancelar para abortar.';
        
        if (confirm(confirmMsg)) {
            console.log('✅ Usuário confirmou exclusão de cliente');
            
            try {
                console.log('🔄 Fazendo chamada para API de clientes...');
                const url = `/api/clientes/${clienteId}?force=true`;
                console.log('URL:', url);
                
                const response = await fetch(url, {
                    method: 'DELETE',
                    headers: {
                        'Content-Type': 'application/json',
                        'Accept': 'application/json'
                    },
                    credentials: 'same-origin'
                });
                
                console.log('📡 Resposta recebida:', response.status, response.statusText);
                
                if (response.ok) {
                    const data = await response.json();
                    console.log('✅ Dados da resposta:', data);
                    
                    this.showToast('✅ Cliente excluído com sucesso!', 'success');
                    await this.loadClientes();
                    
                } else {
                    const errorData = await response.text();
                    console.error('❌ Erro na resposta:', errorData);
                    
                    let mensagem = 'Erro ao excluir cliente';
                    if (response.status === 404) {
                        mensagem = 'Cliente não encontrado';
                    } else if (response.status === 500) {
                        mensagem = 'Erro interno do servidor';
                    } else if (response.status === 403) {
                        mensagem = 'Sem permissão para excluir';
                    }
                    
                    this.showToast(mensagem, 'error');
                }
                
            } catch (error) {
                console.error('❌ Erro na requisição:', error);
                this.showToast('Erro de conexão - verifique se o servidor está rodando', 'error');
            }
        } else {
            console.log('❌ Usuário cancelou exclusão de cliente');
        }
        
        console.log('=== FIM EXCLUSÃO CLIENTE ===');
    }

    // Carregar categorias para o filtro
    async loadCategoriasFilter() {
        try {
            const response = await this.apiCall('/api/categorias');
            const categoriaFilter = document.getElementById('categoria-filter');
            if (categoriaFilter && response.categorias) {
                const currentOptions = categoriaFilter.innerHTML;
                categoriaFilter.innerHTML = currentOptions + 
                    response.categorias.map(categoria => 
                        `<option value="${categoria.id}">${categoria.nome}</option>`
                    ).join('');
            }
        } catch (error) {
            console.log('Categorias não disponíveis:', error.message);
        }
    }

    // Carregar categorias em um select específico
    async loadCategoriasInSelect(selectId) {
        try {
            const response = await this.apiCall('/api/categorias');
            const selectElement = document.getElementById(selectId);
            if (selectElement && response.categorias) {
                // Manter a opção "Selecione uma categoria" e adicionar as categorias
                const defaultOption = selectElement.querySelector('option[value=""]');
                selectElement.innerHTML = defaultOption ? defaultOption.outerHTML : '<option value="">Selecione uma categoria</option>';
                
                selectElement.innerHTML += response.categorias.map(categoria => 
                    `<option value="${categoria.id}">${categoria.nome}</option>`
                ).join('');
            }
        } catch (error) {
            console.log('Erro ao carregar categorias no select:', error.message);
        }
    }

    // Filtrar produtos
    filterProdutos() {
        const searchTerm = document.getElementById('produto-filter').value.toLowerCase();
        const categoriaId = document.getElementById('categoria-filter').value;
        const produtoCards = document.querySelectorAll('.produto-card');

        produtoCards.forEach(card => {
            const nome = card.querySelector('h4').textContent.toLowerCase();
            const codigo = card.querySelector('.produto-codigo').textContent.toLowerCase();
            
            const matchesSearch = nome.includes(searchTerm) || codigo.includes(searchTerm);
            const matchesCategoria = !categoriaId || card.dataset.categoriaId === categoriaId;
            
            if (matchesSearch && matchesCategoria) {
                card.style.display = 'block';
            } else {
                card.style.display = 'none';
            }
        });
    }

    // Filtrar clientes
    filterClientes() {
        const searchTerm = document.getElementById('cliente-filter').value.toLowerCase();
        const clienteCards = document.querySelectorAll('.cliente-card');

        clienteCards.forEach(card => {
            const nome = card.querySelector('h4').textContent.toLowerCase();
            const email = card.querySelector('.cliente-email').textContent.toLowerCase();
            const telefone = card.querySelector('.cliente-telefone').textContent.toLowerCase();
            
            const matches = nome.includes(searchTerm) || 
                          email.includes(searchTerm) || 
                          telefone.includes(searchTerm);
            
            if (matches) {
                card.style.display = 'block';
            } else {
                card.style.display = 'none';
            }
        });
    }

    // Ver vendas do cliente
    async viewClienteVendas(clienteId) {
        try {
            const response = await this.apiCall(`/api/clientes/${clienteId}/vendas`);
            const vendas = response.vendas || [];
            
            const modalContent = `
                <div class="cliente-vendas">
                    <h3>Histórico de Vendas</h3>
                    ${vendas.length > 0 ? `
                        <div class="vendas-list">
                            ${vendas.map(venda => `
                                <div class="venda-item">
                                    <div class="venda-info">
                                        <strong>Venda #${venda.numero_venda}</strong>
                                        <span>${new Date(venda.data_venda).toLocaleDateString('pt-BR')}</span>
                                    </div>
                                    <div class="venda-valor">
                                        ${this.formatCurrency(venda.total)}
                                    </div>
                                </div>
                            `).join('')}
                        </div>
                        <div class="vendas-resumo">
                            <strong>Total de vendas: ${vendas.length}</strong><br>
                            <strong>Valor total: ${this.formatCurrency(vendas.reduce((sum, v) => sum + v.total, 0))}</strong>
                        </div>
                    ` : `
                        <p class="no-vendas">Este cliente ainda não realizou nenhuma compra.</p>
                    `}
                    <div class="modal-actions">
                        <button class="btn primary" onclick="app.closeModal()">Fechar</button>
                    </div>
                </div>
            `;

            this.showModal('Histórico do Cliente', modalContent);

        } catch (error) {
            this.showToast('Erro ao carregar vendas do cliente: ' + error.message, 'error');
        }
    }

    togglePassword() {
        const passwordInput = document.getElementById('password');
        const toggleBtn = document.querySelector('.toggle-password');
        
        if (passwordInput && toggleBtn) {
            if (passwordInput.type === 'password') {
                passwordInput.type = 'text';
                toggleBtn.innerHTML = '<i class="fas fa-eye-slash"></i>';
            } else {
                passwordInput.type = 'password';
                toggleBtn.innerHTML = '<i class="fas fa-eye"></i>';
            }
        }
    }
}

// Global functions
window.app = new LCModaFeminina();

// Global function bindings for HTML onclick events
window.toggleSidebar = () => app.toggleSidebar();
window.toggleUserMenu = () => app.toggleUserMenu();
window.togglePassword = () => app.togglePassword();
window.logout = () => app.logout();
window.showPage = (page) => app.showPage(page);
window.closeModal = () => app.closeModal();
window.abrirScanner = () => app.abrirScanner();
window.fecharScanner = () => app.fecharScanner();
window.buscarProduto = () => app.buscarProduto();
window.cancelarVenda = () => app.cancelarVenda();
window.finalizarVenda = () => app.finalizarVenda();
window.novoCliente = () => app.showAddClienteModal();
window.abrirCaixa = () => app.abrirCaixa();
window.showProfile = () => app.showProfile();
window.showSettings = () => app.showSettings();
window.showAddProdutoModal = () => app.showAddProdutoModal();
window.showAddClienteModal = () => app.showAddClienteModal();
window.showAddCategoriaModal = () => app.showAddCategoriaModal();
window.showAjusteEstoqueModal = () => app.showAjusteEstoqueModal();

// Funções para categorias
window.filterCategorias = () => app.filterCategorias();
window.editCategoria = (id) => app.editCategoria(id);
window.deleteCategoria = (id) => app.deleteCategoria(id);

// Funções para estoque
window.ajustarEstoqueProduto = (id) => app.ajustarEstoqueProduto(id);
window.showRelatorioEstoque = () => app.showRelatorioEstoque();

// Inicializar aplicação quando DOM estiver carregado
document.addEventListener('DOMContentLoaded', function() {
    console.log('DOM carregado, inicializando aplicação...');
    app.init();
});

// Implementação das funções de categoria
LCModaFeminina.prototype.showAddCategoriaModal = function() {
    this.showModal('Nova Categoria', `
        <div class="form-container">
            <form id="categoria-form">
                <div class="form-group">
                    <label for="categoria-nome">Nome da Categoria:</label>
                    <input type="text" id="categoria-nome" name="nome" required>
                </div>
                <div class="form-group">
                    <label for="categoria-descricao">Descrição:</label>
                    <textarea id="categoria-descricao" name="descricao" rows="3"></textarea>
                </div>
                <div class="modal-actions">
                    <button type="button" class="btn secondary" onclick="app.closeModal()">Cancelar</button>
                    <button type="submit" class="btn primary">Salvar Categoria</button>
                </div>
            </form>
        </div>
    `);
    
    document.getElementById('categoria-form').addEventListener('submit', this.saveCategoria.bind(this));
};

LCModaFeminina.prototype.saveCategoria = async function(e) {
    e.preventDefault();
    
    try {
        const formData = new FormData(e.target);
        const data = {
            nome: formData.get('nome'),
            descricao: formData.get('descricao')
        };
        
        await this.apiCall('/api/categorias', 'POST', data);
        this.closeModal();
        this.showToast('Categoria criada com sucesso!', 'success');
        this.loadCategorias();
    } catch (error) {
        this.showToast('Erro ao criar categoria: ' + error.message, 'error');
    }
};

LCModaFeminina.prototype.updateCategoria = async function(e) {
    e.preventDefault();
    
    try {
        const formData = new FormData(e.target);
        const data = {
            nome: formData.get('nome'),
            descricao: formData.get('descricao'),
            ativa: formData.get('ativa') === 'true'
        };
        
        const id = formData.get('id');
        await this.apiCall(`/api/categorias/${id}`, 'PUT', data);
        this.closeModal();
        this.showToast('Categoria atualizada com sucesso!', 'success');
        this.loadCategorias();
    } catch (error) {
        this.showToast('Erro ao atualizar categoria: ' + error.message, 'error');
    }
};

LCModaFeminina.prototype.filterCategorias = function() {
    const searchTerm = document.getElementById('categoria-search').value.toLowerCase();
    const rows = document.querySelectorAll('#categorias-tbody tr');
    
    rows.forEach(row => {
        const nome = row.children[1].textContent.toLowerCase();
        const descricao = row.children[2].textContent.toLowerCase();
        
        if (nome.includes(searchTerm) || descricao.includes(searchTerm)) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
};

LCModaFeminina.prototype.editCategoria = async function(id) {
    try {
        // Buscar dados da categoria
        const response = await this.apiCall(`/api/categorias/${id}`);
        const categoria = response.categoria;
        
        this.showModal('Editar Categoria', `
            <div class="form-container">
                <form id="edit-categoria-form">
                    <input type="hidden" name="id" value="${categoria.id}">
                    <div class="form-group">
                        <label for="edit-categoria-nome">Nome da Categoria:</label>
                        <input type="text" id="edit-categoria-nome" name="nome" value="${categoria.nome}" required>
                    </div>
                    <div class="form-group">
                        <label for="edit-categoria-descricao">Descrição:</label>
                        <textarea id="edit-categoria-descricao" name="descricao" rows="3">${categoria.descricao || ''}</textarea>
                    </div>
                    <div class="form-group">
                        <label for="edit-categoria-ativa">Status:</label>
                        <select id="edit-categoria-ativa" name="ativa">
                            <option value="true" ${categoria.ativa ? 'selected' : ''}>Ativa</option>
                            <option value="false" ${!categoria.ativa ? 'selected' : ''}>Inativa</option>
                        </select>
                    </div>
                    <div class="modal-actions">
                        <button type="button" class="btn secondary" onclick="app.closeModal()">Cancelar</button>
                        <button type="submit" class="btn primary">Salvar Alterações</button>
                    </div>
                </form>
            </div>
        `);
        
        document.getElementById('edit-categoria-form').addEventListener('submit', this.updateCategoria.bind(this));
    } catch (error) {
        this.showToast('Erro ao carregar categoria: ' + error.message, 'error');
    }
};

LCModaFeminina.prototype.deleteCategoria = async function(id) {
    if (!confirm('Tem certeza que deseja excluir esta categoria? Esta ação não pode ser desfeita.')) {
        return;
    }
    
    try {
        await this.apiCall(`/api/categorias/${id}`, 'DELETE');
        this.showToast('Categoria excluída com sucesso!', 'success');
        this.loadCategorias(); // Recarregar a lista
    } catch (error) {
        this.showToast('Erro ao excluir categoria: ' + error.message, 'error');
    }
};

// Implementação das funções de estoque
LCModaFeminina.prototype.showAjusteEstoqueModal = function() {
    this.showModal('Ajustar Estoque', `
        <div class="form-container">
            <form id="estoque-form">
                <div class="form-group">
                    <label for="produto-select">Produto:</label>
                    <select id="produto-select" name="produto_id" required>
                        <option value="">Selecione um produto...</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="tipo-movimentacao">Tipo de Movimentação:</label>
                    <select id="tipo-movimentacao" name="tipo" required>
                        <option value="entrada">Entrada</option>
                        <option value="saida">Saída</option>
                        <option value="ajuste">Ajuste</option>
                    </select>
                </div>
                <div class="form-group">
                    <label for="quantidade">Quantidade:</label>
                    <input type="number" id="quantidade" name="quantidade" required min="1">
                </div>
                <div class="form-group">
                    <label for="motivo">Motivo:</label>
                    <input type="text" id="motivo" name="motivo" required>
                </div>
                <div class="modal-actions">
                    <button type="button" class="btn secondary" onclick="app.closeModal()">Cancelar</button>
                    <button type="submit" class="btn primary">Ajustar Estoque</button>
                </div>
            </form>
        </div>
    `);
    
    // Carregar produtos para o select
    this.loadProdutosSelect();
    document.getElementById('estoque-form').addEventListener('submit', this.saveAjusteEstoque.bind(this));
};

LCModaFeminina.prototype.loadProdutosSelect = async function() {
    try {
        const response = await this.apiCall('/api/produtos?per_page=100');
        const select = document.getElementById('produto-select');
        
        if (select && response.produtos) {
            response.produtos.forEach(produto => {
                const option = document.createElement('option');
                option.value = produto.id;
                option.textContent = `${produto.codigo_interno} - ${produto.nome}`;
                select.appendChild(option);
            });
        }
    } catch (error) {
        console.error('Erro ao carregar produtos:', error);
    }
};

LCModaFeminina.prototype.saveAjusteEstoque = async function(e) {
    e.preventDefault();
    
    try {
        const formData = new FormData(e.target);
        const data = {
            tipo: formData.get('tipo'),
            quantidade: parseInt(formData.get('quantidade')),
            motivo: formData.get('motivo')
        };
        
        const produtoId = formData.get('produto_id');
        await this.apiCall(`/api/produtos/${produtoId}/estoque`, 'POST', data);
        
        this.closeModal();
        this.showToast('Estoque ajustado com sucesso!', 'success');
        this.loadEstoque();
    } catch (error) {
        this.showToast('Erro ao ajustar estoque: ' + error.message, 'error');
    }
};

LCModaFeminina.prototype.ajustarEstoqueProduto = function(produtoId) {
    this.showAjusteEstoqueModal();
    // Pré-selecionar o produto
    setTimeout(() => {
        const select = document.getElementById('produto-select');
        if (select) {
            select.value = produtoId;
        }
    }, 100);
};

LCModaFeminina.prototype.showRelatorioEstoque = function() {
    this.showToast('Relatório de estoque será implementado em breve', 'info');
};

// Funções de Relatórios de Vendas
LCModaFeminina.prototype.gerarRelatorioVendas = async function() {
    try {
        const dataInicio = document.getElementById('vendas-inicio')?.value;
        const dataFim = document.getElementById('vendas-fim')?.value;
        
        let url = '/api/relatorios/vendas';
        const params = new URLSearchParams();
        
        if (dataInicio) params.append('data_inicio', dataInicio);
        if (dataFim) params.append('data_fim', dataFim);
        
        if (params.toString()) {
            url += '?' + params.toString();
        }
        
        const response = await this.apiCall(url);
        this.exibirRelatorioVendas(response);
        
    } catch (error) {
        this.showToast('Erro ao gerar relatório de vendas: ' + error.message, 'error');
    }
};

LCModaFeminina.prototype.exibirRelatorioVendas = function(data) {
    const resultadoContainer = document.getElementById('relatorio-resultado');
    if (!resultadoContainer) return;
    
    const vendas = data.vendas || [];
    const resumo = data.resumo || {};
    
    resultadoContainer.innerHTML = `
        <div class="relatorio-content">
            <h3>📊 Relatório de Vendas</h3>
            
            <div class="relatorio-resumo">
                <div class="resumo-card">
                    <h4>Total de Vendas</h4>
                    <div class="valor">${resumo.quantidade_vendas || 0}</div>
                </div>
                <div class="resumo-card">
                    <h4>Valor Total</h4>
                    <div class="valor">${this.formatCurrency(resumo.total_vendas || 0)}</div>
                </div>
                <div class="resumo-card">
                    <h4>Ticket Médio</h4>
                    <div class="valor">${this.formatCurrency(resumo.ticket_medio || 0)}</div>
                </div>
                <div class="resumo-card">
                    <h4>Total Desconto</h4>
                    <div class="valor">${this.formatCurrency(resumo.total_desconto || 0)}</div>
                </div>
            </div>
            
            <div class="relatorio-acoes">
                <button class="btn btn-secondary" onclick="app.exportarRelatorioVendas()">
                    <i class="fas fa-download"></i> Exportar CSV
                </button>
                <button class="btn btn-primary" onclick="app.imprimirRelatorioVendas()">
                    <i class="fas fa-print"></i> Imprimir
                </button>
            </div>
            
            <div class="relatorio-tabela">
                <table>
                    <thead>
                        <tr>
                            <th>Número</th>
                            <th>Data</th>
                            <th>Cliente</th>
                            <th>Vendedor</th>
                            <th>Forma Pagamento</th>
                            <th>Subtotal</th>
                            <th>Desconto</th>
                            <th>Total</th>
                            <th>Itens</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${vendas.map(venda => `
                            <tr>
                                <td>${venda.numero_venda}</td>
                                <td>${new Date(venda.data_finalizacao).toLocaleDateString('pt-BR')}</td>
                                <td>${venda.cliente}</td>
                                <td>${venda.vendedor}</td>
                                <td>${this.getFormaPagamentoLabel(venda.forma_pagamento)}</td>
                                <td>${this.formatCurrency(venda.subtotal)}</td>
                                <td>${this.formatCurrency(venda.desconto_valor)}</td>
                                <td>${this.formatCurrency(venda.total)}</td>
                                <td>${venda.quantidade_itens}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        </div>
    `;
    
    resultadoContainer.classList.remove('hidden');
};

// Função para exportar vendas da lista de vendas
LCModaFeminina.prototype.exportarVendas = async function() {
    try {
        const dataInicio = document.getElementById('data-inicio')?.value;
        const dataFim = document.getElementById('data-fim')?.value;
        
        let url = '/api/relatorios/vendas';
        const params = new URLSearchParams();
        
        if (dataInicio) params.append('data_inicio', dataInicio);
        if (dataFim) params.append('data_fim', dataFim);
        
        if (params.toString()) {
            url += '?' + params.toString();
        }
        
        const response = await this.apiCall(url);
        this.exportarDadosCSV(response.vendas, 'vendas', [
            { key: 'numero_venda', label: 'Número' },
            { key: 'data_finalizacao', label: 'Data', format: (date) => new Date(date).toLocaleDateString('pt-BR') },
            { key: 'cliente', label: 'Cliente' },
            { key: 'vendedor', label: 'Vendedor' },
            { key: 'forma_pagamento', label: 'Forma Pagamento' },
            { key: 'subtotal', label: 'Subtotal', format: (val) => Number(val).toFixed(2) },
            { key: 'desconto_valor', label: 'Desconto', format: (val) => Number(val).toFixed(2) },
            { key: 'total', label: 'Total', format: (val) => Number(val).toFixed(2) },
            { key: 'quantidade_itens', label: 'Qtd Itens' }
        ]);
        
    } catch (error) {
        this.showToast('Erro ao exportar vendas: ' + error.message, 'error');
    }
};

// Função para exportar relatório de vendas como CSV
LCModaFeminina.prototype.exportarRelatorioVendas = function() {
    const tabela = document.querySelector('#relatorio-resultado table');
    if (!tabela) {
        this.showToast('Nenhum relatório para exportar', 'warning');
        return;
    }
    
    this.exportarTabelaCSV(tabela, 'relatorio_vendas');
};

// Função para imprimir relatório de vendas
LCModaFeminina.prototype.imprimirRelatorioVendas = function() {
    const conteudo = document.getElementById('relatorio-resultado');
    if (!conteudo) {
        this.showToast('Nenhum relatório para imprimir', 'warning');
        return;
    }
    
    const janelaImpressao = window.open('', '_blank');
    janelaImpressao.document.write(`
        <!DOCTYPE html>
        <html>
        <head>
            <title>Relatório de Vendas - LC Moda Feminina</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; }
                .relatorio-content h3 { text-align: center; color: #333; }
                .relatorio-resumo { display: flex; gap: 20px; margin: 20px 0; }
                .resumo-card { border: 1px solid #ddd; padding: 15px; border-radius: 5px; flex: 1; text-align: center; }
                .resumo-card h4 { margin: 0 0 10px 0; color: #666; }
                .resumo-card .valor { font-size: 18px; font-weight: bold; color: #007bff; }
                table { width: 100%; border-collapse: collapse; margin-top: 20px; }
                th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                th { background-color: #f8f9fa; font-weight: bold; }
                .relatorio-acoes { display: none; }
                @media print { .relatorio-acoes { display: none !important; } }
            </style>
        </head>
        <body>
            ${conteudo.innerHTML}
        </body>
        </html>
    `);
    janelaImpressao.document.close();
    janelaImpressao.print();
    janelaImpressao.close();
};

// Função auxiliar para exportar dados como CSV
LCModaFeminina.prototype.exportarDadosCSV = function(dados, nomeArquivo, colunas) {
    if (!dados || dados.length === 0) {
        this.showToast('Nenhum dado para exportar', 'warning');
        return;
    }
    
    // Cabeçalho CSV
    const headers = colunas.map(col => col.label).join(',');
    
    // Linhas de dados
    const linhas = dados.map(item => {
        return colunas.map(col => {
            let valor = item[col.key] || '';
            if (col.format && typeof col.format === 'function') {
                valor = col.format(valor);
            }
            // Escapar aspas e adicionar aspas se contém vírgula
            if (typeof valor === 'string' && (valor.includes(',') || valor.includes('"'))) {
                valor = '"' + valor.replace(/"/g, '""') + '"';
            }
            return valor;
        }).join(',');
    });
    
    // Combinar tudo
    const csv = [headers, ...linhas].join('\n');
    
    // Download
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `${nomeArquivo}_${new Date().toISOString().split('T')[0]}.csv`;
    link.click();
    
    this.showToast('Arquivo CSV baixado com sucesso!', 'success');
};

// Função auxiliar para exportar tabela HTML como CSV
LCModaFeminina.prototype.exportarTabelaCSV = function(tabela, nomeArquivo) {
    const linhas = [];
    
    // Cabeçalho
    const headers = Array.from(tabela.querySelectorAll('thead th')).map(th => th.textContent.trim());
    linhas.push(headers.join(','));
    
    // Dados
    const rows = Array.from(tabela.querySelectorAll('tbody tr'));
    rows.forEach(row => {
        const cells = Array.from(row.querySelectorAll('td')).map(td => {
            let valor = td.textContent.trim();
            // Escapar aspas e adicionar aspas se contém vírgula
            if (valor.includes(',') || valor.includes('"')) {
                valor = '"' + valor.replace(/"/g, '""') + '"';
            }
            return valor;
        });
        linhas.push(cells.join(','));
    });
    
    // Baixar arquivo
    const csv = linhas.join('\n');
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `${nomeArquivo}_${new Date().toISOString().split('T')[0]}.csv`;
    link.click();
    
    this.showToast('Relatório exportado com sucesso!', 'success');
};

// Funções para vendas nos relatórios
LCModaFeminina.prototype.viewVenda = async function(vendaId) {
    try {
        const response = await this.apiCall(`/api/vendas/${vendaId}`);
        const venda = response.venda;
        
        const modalContent = `
            <div class="venda-details">
                <div class="venda-header">
                    <h3>Venda ${venda.numero_venda}</h3>
                    <span class="status ${venda.status}">${venda.status}</span>
                </div>
                
                <div class="venda-info">
                    <div class="info-row">
                        <strong>Data:</strong> ${new Date(venda.data_venda).toLocaleString('pt-BR')}
                    </div>
                    <div class="info-row">
                        <strong>Cliente:</strong> ${venda.cliente_nome || 'Cliente Avulso'}
                    </div>
                    <div class="info-row">
                        <strong>Vendedor:</strong> ${venda.vendedor_nome}
                    </div>
                    <div class="info-row">
                        <strong>Forma de Pagamento:</strong> ${venda.forma_pagamento || 'Não informado'}
                    </div>
                </div>
                
                <div class="venda-itens">
                    <h4>Itens da Venda</h4>
                    <table class="itens-table">
                        <thead>
                            <tr>
                                <th>Produto</th>
                                <th>Qtd</th>
                                <th>Preço Unit.</th>
                                <th>Total</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${venda.itens.map(item => `
                                <tr>
                                    <td>${item.produto_nome}</td>
                                    <td>${item.quantidade}</td>
                                    <td>${this.formatCurrency(item.preco_unitario)}</td>
                                    <td>${this.formatCurrency(item.total)}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
                
                <div class="venda-totais">
                    <div class="total-row">
                        <strong>Subtotal:</strong> ${this.formatCurrency(venda.subtotal)}
                    </div>
                    ${venda.desconto_valor > 0 ? `
                        <div class="total-row">
                            <strong>Desconto:</strong> -${this.formatCurrency(venda.desconto_valor)}
                        </div>
                    ` : ''}
                    <div class="total-row total-final">
                        <strong>Total:</strong> ${this.formatCurrency(venda.total)}
                    </div>
                </div>
                
                <div class="modal-actions">
                    <button class="btn btn-primary" onclick="app.printVenda(${vendaId})">
                        <i class="fas fa-print"></i> Imprimir
                    </button>
                    ${venda.status === 'finalizada' ? `
                        <button class="btn btn-danger" onclick="app.cancelarVenda(${vendaId})">
                            <i class="fas fa-times"></i> Cancelar Venda
                        </button>
                    ` : ''}
                    <button class="btn btn-secondary" onclick="app.closeModal()">
                        <i class="fas fa-times"></i> Fechar
                    </button>
                </div>
            </div>
        `;
        
        this.showModal('Detalhes da Venda', modalContent);
        
    } catch (error) {
        this.showToast('Erro ao carregar venda: ' + error.message, 'error');
    }
};

LCModaFeminina.prototype.printVenda = async function(vendaId) {
    try {
        const response = await this.apiCall(`/api/vendas/${vendaId}`);
        const venda = response.venda;
        
        // Criar janela de impressão
        const printWindow = window.open('', '_blank');
        const printContent = `
            <!DOCTYPE html>
            <html>
            <head>
                <title>Venda ${venda.numero_venda}</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 20px; }
                    .header { text-align: center; margin-bottom: 20px; }
                    .info { margin-bottom: 15px; }
                    .itens-table { width: 100%; border-collapse: collapse; margin: 15px 0; }
                    .itens-table th, .itens-table td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                    .itens-table th { background-color: #f5f5f5; }
                    .totais { margin-top: 20px; text-align: right; }
                    .total-final { font-weight: bold; font-size: 1.2em; }
                    @media print { body { margin: 0; } }
                </style>
            </head>
            <body>
                <div class="header">
                    <h2>LC MODA FEMININA</h2>
                    <h3>CUPOM FISCAL - ${venda.numero_venda}</h3>
                    <p>Data: ${new Date(venda.data_venda).toLocaleString('pt-BR')}</p>
                </div>
                
                <div class="info">
                    <p><strong>Cliente:</strong> ${venda.cliente_nome || 'Cliente Avulso'}</p>
                    <p><strong>Vendedor:</strong> ${venda.vendedor_nome}</p>
                    <p><strong>Forma de Pagamento:</strong> ${venda.forma_pagamento || 'Não informado'}</p>
                </div>
                
                <table class="itens-table">
                    <thead>
                        <tr>
                            <th>Produto</th>
                            <th>Qtd</th>
                            <th>Preço Unit.</th>
                            <th>Total</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${venda.itens.map(item => `
                            <tr>
                                <td>${item.produto_nome}</td>
                                <td>${item.quantidade}</td>
                                <td>R$ ${parseFloat(item.preco_unitario).toFixed(2)}</td>
                                <td>R$ ${parseFloat(item.total).toFixed(2)}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
                
                <div class="totais">
                    <p>Subtotal: R$ ${parseFloat(venda.subtotal).toFixed(2)}</p>
                    ${venda.desconto_valor > 0 ? `<p>Desconto: -R$ ${parseFloat(venda.desconto_valor).toFixed(2)}</p>` : ''}
                    <p class="total-final">TOTAL: R$ ${parseFloat(venda.total).toFixed(2)}</p>
                    ${venda.troco > 0 ? `<p>Troco: R$ ${parseFloat(venda.troco).toFixed(2)}</p>` : ''}
                </div>
                
                <div style="text-align: center; margin-top: 30px; font-size: 12px;">
                    <p>Obrigado pela preferência!</p>
                    <p>LC Moda Feminina - Sistema de Gestão</p>
                </div>
            </body>
            </html>
        `;
        
        printWindow.document.write(printContent);
        printWindow.document.close();
        printWindow.focus();
        
        // Aguardar carregamento e imprimir
        setTimeout(() => {
            printWindow.print();
            printWindow.close();
        }, 500);
        
    } catch (error) {
        this.showToast('Erro ao imprimir venda: ' + error.message, 'error');
    }
};

// Função auxiliar para melhorar tratamento de erros
LCModaFeminina.prototype.handleError = function(error, context = '') {
    console.error(`Erro em ${context}:`, error);
    
    // Limitar tamanho da mensagem de erro para o usuário
    let userMessage = error.message || 'Erro desconhecido';
    
    // Para erros de exclusão, ser mais específico
    if (context.includes('excluir') || context.includes('deletar')) {
        if (userMessage.includes('possui') && userMessage.includes('venda')) {
            userMessage = 'Produto possui vendas - exclusão forçada aplicada';
        } else if (userMessage.includes('não pode ser excluído')) {
            userMessage = 'Item possui histórico - exclusão forçada aplicada';
        } else if (userMessage.includes('404')) {
            userMessage = 'Item não encontrado - pode já ter sido excluído';
        } else {
            userMessage = `Erro ao excluir: ${userMessage}`;
        }
    } else {
        // Para outros contextos, usar mensagens mais amigáveis
        if (userMessage.includes('UNIQUE constraint')) {
            userMessage = 'Erro de dados - verifique se todos os campos estão corretos';
        } else if (userMessage.includes('duplicate')) {
            userMessage = 'Registro já existe - verifique os dados informados';
        } else if (userMessage.includes('foreign key')) {
            userMessage = 'Erro de relacionamento - verifique os dados selecionados';
        }
    }
    
    // Se a mensagem for muito longa, resumir
    if (userMessage.length > 150) {
        userMessage = userMessage.substring(0, 147) + '...';
    }
    
    this.showToast(userMessage, 'error');
};

LCModaFeminina.prototype.cancelarVenda = async function(vendaId) {
    if (!confirm('Tem certeza que deseja cancelar esta venda? Esta ação não pode ser desfeita.')) {
        return;
    }
    
    const motivo = prompt('Digite o motivo do cancelamento:');
    if (!motivo) {
        this.showToast('Cancelamento não realizado - motivo é obrigatório', 'warning');
        return;
    }
    
    try {
        await this.apiCall(`/api/vendas/${vendaId}/cancelar`, 'POST', { motivo });
        this.showToast('Venda cancelada com sucesso!', 'success');
        this.closeModal();
        await this.loadVendas();
    } catch (error) {
        this.handleError(error, 'cancelar venda');
    }
}



