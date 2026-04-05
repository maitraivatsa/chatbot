/**
 * NOVA AI Assistant — Main Application Controller
 * Orchestrates chat, voice, system stats, and all UI interactions
 */

document.addEventListener('DOMContentLoaded', () => {
    // ===== Initialize Modules =====
    const chat = new ChatUI('chatMessages');
    const voice = new VoiceModule();

    // ===== DOM Elements =====
    const messageInput = document.getElementById('messageInput');
    const sendBtn = document.getElementById('sendBtn');
    const micBtn = document.getElementById('micBtn');
    const resetBtn = document.getElementById('resetChat');
    const menuToggle = document.getElementById('menuToggle');
    const sidebar = document.getElementById('sidebar');
    const toggleVoiceBtn = document.getElementById('toggleVoice');
    const toggleWakeWordBtn = document.getElementById('toggleWakeWord');
    const voiceOverlay = document.getElementById('voiceOverlay');
    const voiceCancelBtn = document.getElementById('voiceCancelBtn');
    const voiceStatus = document.getElementById('voiceStatus');
    const voiceTranscript = document.getElementById('voiceTranscript');
    const statusDot = document.querySelector('.status-dot');
    const statusText = document.querySelector('.status-text');
    const alarmNotification = document.getElementById('alarmNotification');
    const alarmDismiss = document.getElementById('alarmDismiss');

    // Quick command buttons
    const cmdBtns = document.querySelectorAll('.cmd-btn');

    let isProcessing = false;

    // ===== Send Message =====
    async function sendMessage(text) {
        if (!text.trim() || isProcessing) return;

        isProcessing = true;

        // Update status
        setStatus('processing', 'Processing...');

        // Add user message to chat
        chat.addUserMessage(text);

        // Clear input
        messageInput.value = '';
        messageInput.style.height = 'auto';

        // Show typing indicator
        chat.showTyping();

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: text })
            });

            chat.hideTyping();

            if (!response.ok) {
                throw new Error(`Server error: ${response.status}`);
            }

            const data = await response.json();

            // Add assistant response
            chat.addAssistantMessage(
                data.response,
                data.action,
                data.execution
            );

            // Speak the response
            voice.speak(data.response);

            // Update system stats if system info was requested
            if (data.action === 'SYSTEM_INFO' && data.execution && data.execution.data) {
                updateSystemStats(data.execution.data);
            }

            // Refresh alarms if alarm was set
            if (data.action === 'SET_ALARM' || data.action === 'SET_TIMER') {
                refreshAlarms();
            }

        } catch (error) {
            chat.hideTyping();
            chat.addErrorMessage(`Connection error: ${error.message}. Make sure the server is running.`);
            console.error('Chat error:', error);
        }

        isProcessing = false;
        setStatus('online', 'NOVA Online');
    }

    // ===== Status Update =====
    function setStatus(state, text) {
        statusDot.className = 'status-dot ' + state;
        statusText.textContent = text;
    }

    // ===== Event Listeners =====

    // Send button click
    sendBtn.addEventListener('click', () => {
        sendMessage(messageInput.value);
    });

    // Enter key to send (Shift+Enter for new line)
    messageInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage(messageInput.value);
        }
    });

    // Auto-resize textarea
    messageInput.addEventListener('input', () => {
        messageInput.style.height = 'auto';
        messageInput.style.height = Math.min(messageInput.scrollHeight, 120) + 'px';
    });

    // Keyboard shortcut: Ctrl+M for voice
    document.addEventListener('keydown', (e) => {
        if (e.ctrlKey && e.key === 'm') {
            e.preventDefault();
            toggleMic();
        }
    });

    // Microphone button
    micBtn.addEventListener('click', toggleMic);

    function toggleMic() {
        if (voice.isListening) {
            voice.stopListening();
            voiceOverlay.classList.remove('active');
            micBtn.classList.remove('recording');
        } else {
            voiceOverlay.classList.add('active');
            micBtn.classList.add('recording');
            voiceTranscript.textContent = '';
            voiceStatus.textContent = 'Listening...';
            setStatus('listening', 'Listening...');
            voice.startListening();
        }
    }

    // Voice result callback
    voice.onResult = (text) => {
        voiceOverlay.classList.remove('active');
        micBtn.classList.remove('recording');
        sendMessage(text);
    };

    voice.onInterim = (text) => {
        voiceTranscript.textContent = text;
    };

    voice.onListeningStart = () => {
        setStatus('listening', 'Listening...');
    };

    voice.onListeningEnd = () => {
        if (!isProcessing) {
            setStatus('online', 'NOVA Online');
        }
        micBtn.classList.remove('recording');
        voiceOverlay.classList.remove('active');
    };

    // Voice error callback
    voice.onError = (errorMsg) => {
        voiceOverlay.classList.remove('active');
        micBtn.classList.remove('recording');
        setStatus('online', 'NOVA Online');
        chat.addErrorMessage(errorMsg);
    };

    // Voice cancel button
    voiceCancelBtn.addEventListener('click', () => {
        voice.stopListening();
        voiceOverlay.classList.remove('active');
        micBtn.classList.remove('recording');
        setStatus('online', 'NOVA Online');
    });

    // Toggle voice output
    toggleVoiceBtn.addEventListener('click', () => {
        const enabled = voice.toggleVoice();
        toggleVoiceBtn.classList.toggle('active', enabled);
    });
    toggleVoiceBtn.classList.add('active'); // Voice on by default

    // Toggle wake word
    toggleWakeWordBtn.addEventListener('click', () => {
        const enabled = voice.toggleWakeWord();
        toggleWakeWordBtn.classList.toggle('active', enabled);
        if (enabled) {
            setStatus('listening', 'Wake word active');
        } else {
            setStatus('online', 'NOVA Online');
        }
    });

    // Quick command buttons
    cmdBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const cmd = btn.getAttribute('data-cmd');
            if (cmd) sendMessage(cmd);
        });
    });

    // Reset chat
    resetBtn.addEventListener('click', async () => {
        try {
            await fetch('/api/reset', { method: 'POST' });
            chat.clearMessages();
        } catch (e) {
            console.error('Reset failed:', e);
        }
    });

    // Mobile menu toggle
    menuToggle.addEventListener('click', () => {
        sidebar.classList.toggle('open');
    });

    // Close sidebar on outside click (mobile)
    document.addEventListener('click', (e) => {
        if (window.innerWidth <= 768 &&
            sidebar.classList.contains('open') &&
            !sidebar.contains(e.target) &&
            !menuToggle.contains(e.target)) {
            sidebar.classList.remove('open');
        }
    });

    // Alarm dismiss
    alarmDismiss.addEventListener('click', () => {
        alarmNotification.classList.remove('show');
        const audio = document.getElementById('alarmAudio');
        if (audio) audio.pause();
    });

    // ===== System Stats Updates =====
    async function fetchSystemStats() {
        try {
            const response = await fetch('/api/system-info');
            if (response.ok) {
                const data = await response.json();
                if (data.data) {
                    updateSystemStats(data.data);
                }
            }
        } catch (e) {
            // Silent fail — system stats are non-critical
        }
    }

    function updateSystemStats(data) {
        if (data.cpu) {
            document.getElementById('cpuUsage').textContent = data.cpu.usage_percent + '%';
            document.getElementById('cpuBar').style.width = data.cpu.usage_percent + '%';
        }
        if (data.memory) {
            document.getElementById('ramUsage').textContent = data.memory.usage_percent + '%';
            document.getElementById('ramBar').style.width = data.memory.usage_percent + '%';
        }
        if (data.disk) {
            document.getElementById('diskUsage').textContent = data.disk.usage_percent + '%';
            document.getElementById('diskBar').style.width = data.disk.usage_percent + '%';
        }
        if (data.battery) {
            const batteryPct = data.battery.percent;
            document.getElementById('batteryLevel').textContent =
                batteryPct !== 'N/A' ? batteryPct + '%' : 'N/A';
            document.getElementById('batteryBar').style.width =
                batteryPct !== 'N/A' ? batteryPct + '%' : '0%';
        }
    }

    // ===== Alarm Polling =====
    async function checkAlarms() {
        try {
            const response = await fetch('/api/alarms');
            if (response.ok) {
                const data = await response.json();

                // Update sidebar alarms list
                updateAlarmsList(data.active);

                // Show notification for triggered alarms
                if (data.triggered && data.triggered.length > 0) {
                    data.triggered.forEach(alarm => {
                        showAlarmNotification(alarm);
                    });
                }
            }
        } catch (e) {
            // Silent fail
        }
    }

    function updateAlarmsList(alarms) {
        const list = document.getElementById('alarmsList');
        if (!alarms || alarms.length === 0) {
            list.innerHTML = '<p class="no-alarms">No active alarms</p>';
            return;
        }

        list.innerHTML = alarms.map(a => `
            <div class="alarm-item">
                <div class="alarm-item-info">
                    <span class="alarm-item-label">${a.label}</span>
                    <span class="alarm-item-time">${a.time} · ${a.type}</span>
                </div>
                <button class="alarm-item-cancel" onclick="cancelAlarm('${a.id}')">Cancel</button>
            </div>
        `).join('');
    }

    function showAlarmNotification(alarm) {
        document.getElementById('alarmLabel').textContent = alarm.label;
        document.getElementById('alarmTime').textContent = alarm.time;
        alarmNotification.classList.add('show');

        // Play alarm sound
        const audio = document.getElementById('alarmAudio');
        if (audio) {
            audio.loop = true;
            audio.play().catch(() => {});
        }

        // Speak the alarm
        voice.speak(`Alarm! ${alarm.label}`);

        // Auto-dismiss after 30 seconds
        setTimeout(() => {
            alarmNotification.classList.remove('show');
            if (audio) audio.pause();
        }, 30000);
    }

    // Global cancel alarm function
    window.cancelAlarm = async (alarmId) => {
        try {
            await fetch(`/api/alarms/${alarmId}`, { method: 'DELETE' });
            refreshAlarms();
        } catch (e) {
            console.error('Cancel alarm failed:', e);
        }
    };

    function refreshAlarms() {
        checkAlarms();
    }

    // ===== Initial Setup =====

    // Fetch initial system stats
    fetchSystemStats();

    // Periodic updates
    setInterval(fetchSystemStats, 15000);  // System stats every 15s
    setInterval(checkAlarms, 3000);         // Check alarms every 3s

    // Focus input
    messageInput.focus();

    console.log(`
    ╔══════════════════════════════════════╗
    ║  🚀 NOVA AI Assistant v1.0.0        ║
    ║  Voice: ${voice.isSupported() ? '✅ Supported' : '❌ Not supported'}              ║
    ║  Ready to assist!                    ║
    ╚══════════════════════════════════════╝
    `);
});
