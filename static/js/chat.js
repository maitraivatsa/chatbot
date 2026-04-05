/**
 * NOVA AI Assistant — Chat UI Module
 * Handles chat message rendering, typing indicators, and auto-scroll
 */

class ChatUI {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.messageCount = 0;
    }

    /**
     * Add a user message to the chat
     */
    addUserMessage(text) {
        this.messageCount++;
        const msgHtml = `
            <div class="message user-message" style="animation-delay: 0s;">
                <div class="message-avatar">
                    <span>👤</span>
                </div>
                <div class="message-content">
                    <div class="message-bubble">${this.escapeHtml(text)}</div>
                    <span class="message-time">${this.getTimeString()}</span>
                </div>
            </div>
        `;
        this.container.insertAdjacentHTML('beforeend', msgHtml);
        this.scrollToBottom();
    }

    /**
     * Add an assistant message to the chat
     */
    addAssistantMessage(text, action = null, execResult = null) {
        this.messageCount++;

        // Format the response text (basic markdown)
        const formattedText = this.formatMarkdown(text);

        // Build action badge
        let actionBadge = '';
        if (action && action !== 'CHAT') {
            const isSuccess = execResult && execResult.status === 'success';
            const statusClass = isSuccess ? 'success' : (execResult && execResult.status === 'error' ? 'error' : '');
            const statusIcon = isSuccess ? '✅' : (statusClass === 'error' ? '❌' : '⚡');
            actionBadge = `<div class="action-badge ${statusClass}">${statusIcon} ${action.replace('_', ' ')}</div>`;
        }

        // Build system info display if applicable
        let extraContent = '';
        if (action === 'SYSTEM_INFO' && execResult && execResult.data) {
            extraContent = this.renderSystemInfo(execResult.data);
        }

        const msgHtml = `
            <div class="message assistant-message" style="animation-delay: 0s;">
                <div class="message-avatar">
                    <div class="avatar-glow"></div>
                    <span>🤖</span>
                </div>
                <div class="message-content">
                    <div class="message-bubble">
                        ${formattedText}
                        ${extraContent}
                        ${actionBadge}
                    </div>
                    <span class="message-time">${this.getTimeString()}</span>
                </div>
            </div>
        `;
        this.container.insertAdjacentHTML('beforeend', msgHtml);
        this.scrollToBottom();
    }

    /**
     * Add an error message
     */
    addErrorMessage(text) {
        const msgHtml = `
            <div class="message assistant-message" style="animation-delay: 0s;">
                <div class="message-avatar">
                    <span>⚠️</span>
                </div>
                <div class="message-content">
                    <div class="message-bubble" style="border-color: var(--accent-red);">
                        ${this.escapeHtml(text)}
                        <div class="action-badge error">❌ ERROR</div>
                    </div>
                    <span class="message-time">${this.getTimeString()}</span>
                </div>
            </div>
        `;
        this.container.insertAdjacentHTML('beforeend', msgHtml);
        this.scrollToBottom();
    }

    /**
     * Show typing indicator
     */
    showTyping() {
        const typingHtml = `
            <div class="typing-indicator" id="typingIndicator">
                <div class="message-avatar">
                    <div class="avatar-glow"></div>
                    <span>🤖</span>
                </div>
                <div class="typing-dots">
                    <span class="typing-dot"></span>
                    <span class="typing-dot"></span>
                    <span class="typing-dot"></span>
                </div>
            </div>
        `;
        this.container.insertAdjacentHTML('beforeend', typingHtml);
        this.scrollToBottom();
    }

    /**
     * Remove typing indicator
     */
    hideTyping() {
        const indicator = document.getElementById('typingIndicator');
        if (indicator) indicator.remove();
    }

    /**
     * Render system info as a grid
     */
    renderSystemInfo(data) {
        let items = '';

        if (data.cpu) {
            items += `
                <div class="sys-info-item">
                    <div class="sys-info-label">CPU Usage</div>
                    <div class="sys-info-value">${data.cpu.usage_percent}%</div>
                </div>
                <div class="sys-info-item">
                    <div class="sys-info-label">CPU Cores</div>
                    <div class="sys-info-value">${data.cpu.logical_cores} cores</div>
                </div>
            `;
        }
        if (data.memory) {
            items += `
                <div class="sys-info-item">
                    <div class="sys-info-label">RAM Usage</div>
                    <div class="sys-info-value">${data.memory.usage_percent}% (${data.memory.used_gb}/${data.memory.total_gb} GB)</div>
                </div>
            `;
        }
        if (data.disk) {
            items += `
                <div class="sys-info-item">
                    <div class="sys-info-label">Disk Usage</div>
                    <div class="sys-info-value">${data.disk.usage_percent}% (${data.disk.free_gb} GB free)</div>
                </div>
            `;
        }
        if (data.battery) {
            items += `
                <div class="sys-info-item">
                    <div class="sys-info-label">Battery</div>
                    <div class="sys-info-value">${data.battery.percent}% ${data.battery.plugged_in ? '🔌' : '🔋'}</div>
                </div>
            `;
        }
        if (data.network) {
            items += `
                <div class="sys-info-item">
                    <div class="sys-info-label">IP Address</div>
                    <div class="sys-info-value">${data.network.ip_address}</div>
                </div>
            `;
        }
        if (data.system) {
            items += `
                <div class="sys-info-item">
                    <div class="sys-info-label">Uptime</div>
                    <div class="sys-info-value">${data.system.uptime}</div>
                </div>
            `;
        }

        return `<div class="system-info-grid">${items}</div>`;
    }

    /**
     * Basic markdown formatting
     */
    formatMarkdown(text) {
        let html = this.escapeHtml(text);

        // Bold: **text**
        html = html.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');

        // Italic: *text*
        html = html.replace(/\*(.*?)\*/g, '<em>$1</em>');

        // Code: `text`
        html = html.replace(/`(.*?)`/g, '<code style="background:rgba(6,182,212,0.1);padding:2px 6px;border-radius:4px;font-family:var(--font-mono);font-size:0.85em;color:var(--accent-cyan);">$1</code>');

        // Line breaks
        html = html.replace(/\n/g, '<br>');

        // Emoji-safe
        return html;
    }

    /**
     * Escape HTML to prevent XSS
     */
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    /**
     * Get formatted time string
     */
    getTimeString() {
        const now = new Date();
        return now.toLocaleTimeString('en-US', {
            hour: 'numeric',
            minute: '2-digit',
            hour12: true
        });
    }

    /**
     * Scroll to the bottom of the chat
     */
    scrollToBottom() {
        const chatContainer = this.container.closest('.chat-container');
        if (chatContainer) {
            setTimeout(() => {
                chatContainer.scrollTop = chatContainer.scrollHeight;
            }, 100);
        }
    }

    /**
     * Clear all messages except welcome
     */
    clearMessages() {
        const messages = this.container.querySelectorAll('.message:not(.welcome-msg), .typing-indicator');
        messages.forEach(m => m.remove());
        this.messageCount = 0;
    }
}
