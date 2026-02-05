// CityGPT - Multi-Agent Orchestration Logic

class ChatApp {
    constructor() {
        this.chatMessages = document.getElementById('chatMessages');
        this.chatForm = document.getElementById('chatForm');
        this.userInput = document.getElementById('userInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.panelContent = document.getElementById('panelContent');
        this.statusIndicator = document.getElementById('statusIndicator');

        this.init();
    }

    init() {
        // Event Listeners
        this.chatForm.addEventListener('submit', (e) => this.handleSubmit(e));
        this.userInput.addEventListener('input', () => this.autoResize());
        this.userInput.addEventListener('keydown', (e) => this.handleKeyPress(e));

        // Initial setup
        this.checkHealth();
    }

    async checkHealth() {
        try {
            const response = await fetch('/api/health');
            const data = await response.json();
            this.updateStatus('System Online', 'success');
        } catch (error) {
            this.updateStatus('System Offline', 'error');
            console.error('Health check failed:', error);
        }
    }

    updateStatus(text, type) {
        const statusText = this.statusIndicator.querySelector('.status-text');
        const statusDot = this.statusIndicator.querySelector('.status-dot');

        statusText.textContent = text;
        statusDot.style.background = type === 'success' ? '#10b981' : '#ef4444';
        statusDot.style.boxShadow = type === 'success' ? '0 0 12px #10b981' : '0 0 12px #ef4444';
    }

    handleKeyPress(e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            this.chatForm.dispatchEvent(new Event('submit'));
        }
    }

    autoResize() {
        this.userInput.style.height = 'auto';
        this.userInput.style.height = this.userInput.scrollHeight + 'px';
    }

    async handleSubmit(e) {
        e.preventDefault();

        const message = this.userInput.value.trim();
        if (!message) return;

        // Add user message
        this.addMessage(message, 'user');

        // Clear input
        this.userInput.value = '';
        this.autoResize();

        // UI State
        this.setInputState(false);
        const loadingId = this.addLoadingMessage();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message })
            });

            this.removeMessage(loadingId);

            if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);

            const data = await response.json();

            if (data.success) {
                this.addMessage(data.response, 'bot');
                if (data.scenario) {
                    this.displayScenario(data.scenario);
                }
            } else {
                this.addMessage(`System Alert: ${data.error}`, 'bot', true);
            }

        } catch (error) {
            console.error('Execution error:', error);
            this.removeMessage(loadingId);
            this.addMessage('Agents encountered a disturbance in the nebula. Please retry.', 'bot', true);
        } finally {
            this.setInputState(true);
        }
    }

    addMessage(text, type, isError = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${type}-message`;
        if (isError) messageDiv.classList.add('error-message');

        const avatarSVG = type === 'bot'
            ? '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/></svg>'
            : '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/></svg>';

        const author = type === 'bot' ? 'ORCHESTRATOR' : 'COMMANDER';
        const time = new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });

        messageDiv.innerHTML = `
            <div class="message-avatar">${avatarSVG}</div>
            <div class="message-content">
                <div class="message-header">
                    <span class="message-author">${author}</span>
                    <span class="message-time">${time}</span>
                </div>
                <div class="message-text">${this.formatText(text)}</div>
            </div>
        `;

        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
        return messageDiv.id = `msg-${Date.now()}`;
    }

    addLoadingMessage() {
        const messageDiv = document.createElement('div');
        const id = `loading-${Date.now()}`;
        messageDiv.id = id;
        messageDiv.className = 'message bot-message loading-message';

        messageDiv.innerHTML = `
            <div class="message-avatar">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                    <path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/>
                </svg>
            </div>
            <div class="message-content">
                <div class="message-header">
                    <span class="message-author">PROCESSING</span>
                </div>
                <div class="message-text">
                    <div class="loading-dot"></div>
                    <div class="loading-dot"></div>
                    <div class="loading-dot"></div>
                </div>
                <div class="agent-progress">
                    <div class="agent-dot active" title="Planner"></div>
                    <div class="agent-dot" title="Supervisor"></div>
                    <div class="agent-dot" title="Tools"></div>
                </div>
            </div>
        `;

        this.chatMessages.appendChild(messageDiv);
        this.scrollToBottom();
        return id;
    }

    removeMessage(id) {
        const message = document.getElementById(id);
        if (message) message.remove();
    }

    formatText(text) {
        return text
            .replace(/\*\*(.*?)\*\*/g, '<strong style="color:var(--electric-cyan)">$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/\n/g, '<br>');
    }

    scrollToBottom() {
        this.chatMessages.scrollTo({
            top: this.chatMessages.scrollHeight,
            behavior: 'smooth'
        });
    }

    setInputState(enabled) {
        this.userInput.disabled = !enabled;
        this.sendBtn.disabled = !enabled;
        if (enabled) this.userInput.focus();
    }

    displayScenario(scenario) {
        const info = `
            <div class="scenario-info">
                <div class="scenario-info-item">
                    <span class="scenario-info-label">Nebula Path:</span>
                    <span class="scenario-info-value">${scenario.filename}</span>
                </div>
                <div class="scenario-info-item">
                    <span class="scenario-info-label">Signal Size:</span>
                    <span class="scenario-info-value">${(scenario.size / 1024).toFixed(2)} KB</span>
                </div>
            </div>
            
            <div class="json-viewer">
                <pre>${JSON.stringify(scenario.content, null, 2)}</pre>
            </div>
            
            <button class="download-btn" onclick="app.downloadScenario('${scenario.filename}')">
                Download Intelligence Bundle
            </button>
        `;

        this.panelContent.innerHTML = info;
    }

    async downloadScenario(filename) {
        window.location.href = `/api/scenario/${filename}`;
    }
}

// Global initialization
let app;
document.addEventListener('DOMContentLoaded', () => { app = new ChatApp(); });
