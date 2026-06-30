// API Configurations
const OLLAMA_HOST = 'http://localhost:11434';
const MODEL_NAME = 'phi3.5-financial';

// DOM Elements
const statusDot = document.getElementById('status-dot');
const statusText = document.getElementById('status-text');
const messagesContainer = document.getElementById('messages-container');
const chatForm = document.getElementById('chat-form');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const clearBtn = document.getElementById('clear-btn');

// Conversation History State
let conversationHistory = [];
let isConnected = false;

// Auto-resize textarea as user types
userInput.addEventListener('input', () => {
    userInput.style.height = 'auto';
    userInput.style.height = `${userInput.scrollHeight - 16}px`;
});

// Submit on Enter key, add newline on Shift+Enter
userInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        chatForm.requestSubmit();
    }
});

// Check Ollama Server Connection
async function checkConnection() {
    try {
        const response = await fetch(`${OLLAMA_HOST}/api/tags`);
        if (response.ok) {
            const data = await response.json();
            // Check if our customized model is listed
            const models = data.models || [];
            const modelExists = models.some(m => m.name.startsWith(MODEL_NAME));
            
            if (modelExists) {
                setConnectionStatus(true, 'Connecté au serveur & modèle prêt');
            } else {
                setConnectionStatus(true, 'Serveur connecté - Modèle absent ou en cours de chargement');
            }
        } else {
            setConnectionStatus(false, 'Erreur de connexion serveur');
        }
    } catch (error) {
        setConnectionStatus(false, 'Serveur hors ligne (ollama serve)');
    }
}

function setConnectionStatus(connected, message) {
    isConnected = connected;
    if (connected) {
        statusDot.className = 'status-dot connected';
        statusDot.style.backgroundColor = 'var(--accent-color)';
        statusText.innerText = message;
        sendBtn.disabled = false;
    } else {
        statusDot.className = 'status-dot disconnected';
        statusDot.style.backgroundColor = 'var(--error-color)';
        statusText.innerText = message;
        sendBtn.disabled = true;
    }
}

// Format avatars for chat bubbles
function getAvatarSvg(role) {
    if (role === 'user') {
        return 'U';
    } else {
        return `<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
            <line x1="9" y1="9" x2="15" y2="9"></line>
            <line x1="9" y1="13" x2="15" y2="13"></line>
            <line x1="9" y1="17" x2="15" y2="17"></line>
        </svg>`;
    }
}

// Append a message bubble to the container
function appendMessage(role, content) {
    // Remove welcome message if it is still present
    const welcome = document.querySelector('.welcome-message');
    if (welcome) {
        welcome.remove();
    }

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;

    const avatarDiv = document.createElement('div');
    avatarDiv.className = 'message-avatar';
    avatarDiv.innerHTML = getAvatarSvg(role);

    const bubbleDiv = document.createElement('div');
    bubbleDiv.className = 'message-bubble';
    
    if (role === 'assistant') {
        // Use marked.js to render Markdown
        bubbleDiv.innerHTML = marked.parse(content);
    } else {
        bubbleDiv.innerText = content;
    }

    messageDiv.appendChild(avatarDiv);
    messageDiv.appendChild(bubbleDiv);
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
    
    return bubbleDiv;
}

// Apply Suggestion Chips
function applySuggestion(text) {
    userInput.value = text;
    userInput.style.height = 'auto';
    userInput.style.height = `${userInput.scrollHeight - 16}px`;
    userInput.focus();
    if (isConnected) {
        chatForm.requestSubmit();
    }
}

// Handle Form Submission with API Streaming
chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const promptText = userInput.value.trim();
    if (!promptText || !isConnected) return;

    // Clear input field
    userInput.value = '';
    userInput.style.height = 'auto';

    // 1. Add User Message to UI and History
    appendMessage('user', promptText);
    conversationHistory.push({ role: 'user', content: promptText });

    // 2. Add Assistant Shell & Loading State
    const assistantBubble = appendMessage('assistant', '');
    const typingIndicator = document.createElement('div');
    typingIndicator.className = 'typing-indicator';
    typingIndicator.innerHTML = '<span></span><span></span><span></span>';
    assistantBubble.appendChild(typingIndicator);
    
    // Disable send button while streaming
    sendBtn.disabled = true;

    try {
        // 3. Request Ollama API
        const response = await fetch(`${OLLAMA_HOST}/api/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                model: MODEL_NAME,
                messages: conversationHistory,
                stream: true
            })
        });

        if (!response.ok) {
            throw new Error(`API error: ${response.statusText}`);
        }

        // 4. Stream response handling
        typingIndicator.remove();
        let fullResponse = '';
        
        const reader = response.body.getReader();
        const decoder = new TextDecoder('utf-8');
        let buffer = '';

        while (true) {
            const { done, value } = await reader.read();
            if (done) break;

            // Decode buffer chunk
            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split('\n');
            
            // Keep the last partial line in the buffer
            buffer = lines.pop();

            for (const line of lines) {
                if (line.trim() === '') continue;
                try {
                    const parsed = JSON.parse(line);
                    if (parsed.message && parsed.message.content) {
                        fullResponse += parsed.message.content;
                        // Real-time markdown rendering
                        assistantBubble.innerHTML = marked.parse(fullResponse);
                        messagesContainer.scrollTop = messagesContainer.scrollHeight;
                    }
                } catch (err) {
                    console.warn('Could not parse JSON line:', line, err);
                }
            }
        }

        // Handle any leftover buffer content
        if (buffer.trim() !== '') {
            try {
                const parsed = JSON.parse(buffer);
                if (parsed.message && parsed.message.content) {
                    fullResponse += parsed.message.content;
                    assistantBubble.innerHTML = marked.parse(fullResponse);
                }
            } catch (err) {
                // Not a valid JSON line or incomplete
            }
        }

        // Add Assistant Message to History
        conversationHistory.push({ role: 'assistant', content: fullResponse });

    } catch (error) {
        console.error('Inference Error:', error);
        typingIndicator.remove();
        assistantBubble.innerHTML = `<span style="color: var(--error-color)">⚠️ Erreur lors de la génération : ${error.message}. Vérifiez le serveur Ollama.</span>`;
    } finally {
        sendBtn.disabled = false;
        userInput.focus();
    }
});

// Clear Chat Action
clearBtn.addEventListener('click', () => {
    if (confirm('Voulez-vous effacer tout l\'historique des conversations ?')) {
        conversationHistory = [];
        messagesContainer.innerHTML = `
            <div class="welcome-message">
                <div class="welcome-avatar">
                    <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
                        <rect x="3" y="3" width="18" height="18" rx="2" ry="2"></rect>
                        <line x1="9" y1="9" x2="15" y2="9"></line>
                        <line x1="9" y1="13" x2="15" y2="13"></line>
                        <line x1="9" y1="17" x2="15" y2="17"></line>
                    </svg>
                </div>
                <h2>Comment puis-je vous aider aujourd'hui ?</h2>
                <p>Je suis l'assistant IA de TechCorp spécialisé dans l'analyse financière, l'évaluation d'investissements et les concepts économiques. Toutes nos conversations restent chiffrées en local.</p>
            </div>
        `;
    }
});

// Run Initial Connectivity Checks & Periodic Heartbeat
checkConnection();
setInterval(checkConnection, 5000);
