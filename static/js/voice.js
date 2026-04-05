/**
 * NOVA AI Assistant — Voice Module
 * Handles speech recognition (STT) and speech synthesis (TTS)
 * using the Web Speech API
 * 
 * NOTE: Chrome sends audio to Google servers (needs internet).
 *       Microsoft Edge uses on-device recognition (works offline).
 *       For best results, use Microsoft Edge on Windows.
 */

class VoiceModule {
    constructor() {
        this.recognition = null;
        this.synthesis = window.speechSynthesis;
        this.isListening = false;
        this.isVoiceEnabled = true;
        this.isWakeWordEnabled = false;
        this.wakeWord = 'hey nova';
        this.hasPermission = false;
        this.networkErrorCount = 0;
        this.maxNetworkRetries = 2;

        this.onResult = null;
        this.onListeningStart = null;
        this.onListeningEnd = null;
        this.onInterim = null;
        this.onError = null;

        this._initRecognition();
    }

    _initRecognition() {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            console.warn('[NOVA Voice] Speech Recognition not supported.');
            return;
        }

        this.recognition = new SpeechRecognition();
        this.recognition.continuous = false;
        this.recognition.interimResults = true;
        this.recognition.lang = 'en-US';
        this.recognition.maxAlternatives = 1;

        this.recognition.onstart = () => {
            console.log('[NOVA Voice] Recognition started');
            this.isListening = true;
            this.hasPermission = true;
            this.networkErrorCount = 0; // Reset on successful start
            if (this.onListeningStart) this.onListeningStart();
        };

        this.recognition.onresult = (event) => {
            let finalTranscript = '';
            let interimTranscript = '';

            for (let i = event.resultIndex; i < event.results.length; i++) {
                const transcript = event.results[i][0].transcript;
                if (event.results[i].isFinal) {
                    finalTranscript += transcript;
                } else {
                    interimTranscript += transcript;
                }
            }

            if (interimTranscript && this.onInterim) {
                this.onInterim(interimTranscript);
            }

            if (finalTranscript) {
                console.log('[NOVA Voice] Final transcript:', finalTranscript);
                this.isListening = false;
                this.networkErrorCount = 0;
                if (this.onResult) this.onResult(finalTranscript.trim());
            }
        };

        this.recognition.onerror = (event) => {
            console.error('[NOVA Voice] Error:', event.error);
            this.isListening = false;

            let errorMsg = '';
            let shouldStopWakeWord = false;

            switch (event.error) {
                case 'not-allowed':
                    errorMsg = 'Microphone access denied. Please allow microphone permission in your browser settings and refresh the page.';
                    this.hasPermission = false;
                    shouldStopWakeWord = true;
                    break;

                case 'no-speech':
                    errorMsg = 'No speech detected. Please try again.';
                    break;

                case 'audio-capture':
                    errorMsg = 'No microphone found. Please connect a microphone and try again.';
                    shouldStopWakeWord = true;
                    break;

                case 'network':
                    this.networkErrorCount++;
                    if (this.networkErrorCount >= this.maxNetworkRetries) {
                        const isChrome = /Chrome/.test(navigator.userAgent) && !/Edg/.test(navigator.userAgent);
                        if (isChrome) {
                            errorMsg = 'Voice recognition network error. Chrome requires internet for speech recognition. Try using Microsoft Edge instead — it has offline speech recognition built-in. Or check your internet connection.';
                        } else {
                            errorMsg = 'Voice recognition network error. Please check your internet connection and try again.';
                        }
                        shouldStopWakeWord = true;
                    } else {
                        console.log(`[NOVA Voice] Network error ${this.networkErrorCount}/${this.maxNetworkRetries}, will retry...`);
                    }
                    break;

                case 'aborted':
                    // User or system cancelled — no error message needed
                    break;

                case 'service-not-allowed':
                    errorMsg = 'Speech recognition service is not available. Please try Microsoft Edge browser.';
                    shouldStopWakeWord = true;
                    break;

                default:
                    errorMsg = `Speech recognition error: ${event.error}`;
            }

            if (errorMsg && this.onError) {
                this.onError(errorMsg);
            }

            // Stop wake word mode on fatal errors
            if (shouldStopWakeWord) {
                this.isWakeWordEnabled = false;
            }

            if (this.onListeningEnd) this.onListeningEnd();
        };

        this.recognition.onend = () => {
            console.log('[NOVA Voice] Recognition ended');
            const wasListening = this.isListening;
            this.isListening = false;

            if (this.onListeningEnd) this.onListeningEnd();

            // Restart if in wake word mode (only if no fatal errors)
            if (this.isWakeWordEnabled && this.hasPermission && this.networkErrorCount < this.maxNetworkRetries) {
                setTimeout(() => this.startWakeWordListening(), 500);
            }
        };
    }

    /**
     * Request microphone permission first, then start listening
     */
    async startListening() {
        if (!this.recognition) {
            if (this.onError) {
                this.onError('Speech recognition is not supported in your browser. Please use Google Chrome or Microsoft Edge.');
            }
            return;
        }

        if (this.isListening) {
            this.stopListening();
            return;
        }

        // Reset network error counter for fresh attempt
        this.networkErrorCount = 0;

        // Request microphone permission explicitly first
        try {
            const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
            stream.getTracks().forEach(track => track.stop());
            this.hasPermission = true;
        } catch (err) {
            console.error('[NOVA Voice] Microphone permission denied:', err);
            if (this.onError) {
                this.onError('Microphone access denied. Please click the lock/site-settings icon in your browser address bar, allow microphone access, then refresh the page.');
            }
            if (this.onListeningEnd) this.onListeningEnd();
            return;
        }

        // Start recognition
        try {
            this.recognition.continuous = false;
            this.recognition.start();
            console.log('[NOVA Voice] Starting recognition...');
        } catch (e) {
            console.error('[NOVA Voice] Could not start recognition:', e);
            if (e.name === 'InvalidStateError') {
                // Already started — abort and restart
                this.recognition.abort();
                setTimeout(() => {
                    try {
                        this.recognition.start();
                    } catch (e2) {
                        console.error('[NOVA Voice] Retry failed:', e2);
                        if (this.onError) this.onError('Could not start voice recognition. Please refresh the page and try again.');
                        if (this.onListeningEnd) this.onListeningEnd();
                    }
                }, 300);
            } else {
                if (this.onError) this.onError('Could not start voice recognition. Please try again.');
                if (this.onListeningEnd) this.onListeningEnd();
            }
        }
    }

    /**
     * Stop listening
     */
    stopListening() {
        this.isWakeWordEnabled = false;
        if (this.recognition) {
            try {
                this.recognition.abort();
            } catch (e) {
                console.error('[NOVA Voice] Could not stop recognition:', e);
            }
        }
        this.isListening = false;
    }

    /**
     * Start wake word listening mode (continuous)
     */
    async startWakeWordListening() {
        if (!this.recognition || !this.isWakeWordEnabled) return;
        if (this.isListening) return;

        // Check network error limit
        if (this.networkErrorCount >= this.maxNetworkRetries) {
            this.isWakeWordEnabled = false;
            console.warn('[NOVA Voice] Too many network errors, stopping wake word mode');
            return;
        }

        // Request permission if we don't have it
        if (!this.hasPermission) {
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                stream.getTracks().forEach(track => track.stop());
                this.hasPermission = true;
            } catch (err) {
                console.error('[NOVA Voice] No mic permission for wake word');
                this.isWakeWordEnabled = false;
                if (this.onError) this.onError('Microphone permission needed for wake word feature.');
                return;
            }
        }

        try {
            this.recognition.continuous = true;
            this.recognition.start();
        } catch (e) {
            console.error('[NOVA Voice] Could not start wake word listening:', e);
        }
    }

    /**
     * Toggle wake word mode
     */
    toggleWakeWord() {
        this.isWakeWordEnabled = !this.isWakeWordEnabled;
        this.networkErrorCount = 0; // Reset on toggle
        if (this.isWakeWordEnabled) {
            this.startWakeWordListening();
        } else {
            this.recognition.continuous = false;
            this.stopListening();
        }
        return this.isWakeWordEnabled;
    }

    /**
     * Speak text using TTS
     */
    speak(text) {
        if (!this.isVoiceEnabled || !this.synthesis) return;

        // Cancel any ongoing speech
        this.synthesis.cancel();

        // Clean up text for speech
        const cleanText = text
            .replace(/[*#_`]/g, '')
            .replace(/\[.*?\]/g, '')
            .replace(/https?:\/\/\S+/g, '')
            .replace(/\{.*?\}/g, '')
            .trim();

        if (!cleanText) return;

        // Split long text into chunks (browser TTS has limits)
        const maxLen = 200;
        const sentences = cleanText.match(/[^.!?]+[.!?]+/g) || [cleanText];
        let chunks = [];
        let current = '';

        for (const sentence of sentences) {
            if ((current + sentence).length > maxLen) {
                if (current) chunks.push(current.trim());
                current = sentence;
            } else {
                current += sentence;
            }
        }
        if (current) chunks.push(current.trim());

        // Speak each chunk
        chunks.forEach((chunk) => {
            const utterance = new SpeechSynthesisUtterance(chunk);
            utterance.rate = 1.0;
            utterance.pitch = 1.0;
            utterance.volume = 0.9;

            // Try to use a good voice
            const voices = this.synthesis.getVoices();
            const preferredVoices = voices.filter(v =>
                v.lang.startsWith('en') && (
                    v.name.includes('Google') ||
                    v.name.includes('Microsoft Zira') ||
                    v.name.includes('Microsoft David') ||
                    v.name.includes('Samantha')
                )
            );

            if (preferredVoices.length > 0) {
                utterance.voice = preferredVoices[0];
            } else {
                const englishVoice = voices.find(v => v.lang.startsWith('en'));
                if (englishVoice) utterance.voice = englishVoice;
            }

            this.synthesis.speak(utterance);
        });
    }

    /**
     * Stop speaking
     */
    stopSpeaking() {
        if (this.synthesis) {
            this.synthesis.cancel();
        }
    }

    /**
     * Toggle voice output
     */
    toggleVoice() {
        this.isVoiceEnabled = !this.isVoiceEnabled;
        if (!this.isVoiceEnabled) {
            this.stopSpeaking();
        }
        return this.isVoiceEnabled;
    }

    /**
     * Check if speech recognition is supported
     */
    isSupported() {
        return !!(window.SpeechRecognition || window.webkitSpeechRecognition);
    }
}

// Load voices when available
if (window.speechSynthesis) {
    window.speechSynthesis.onvoiceschanged = () => {
        window.speechSynthesis.getVoices();
    };
}
