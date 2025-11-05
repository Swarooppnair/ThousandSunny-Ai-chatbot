from flask import Flask, render_template_string, request, jsonify
import requests

# ======================
# CONFIGURATION
# ======================
OPENROUTER_API_KEY = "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"
MODEL = "openai/gpt-4o-mini"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

app = Flask(__name__)

# ======================
# FRONTEND: ThousandSunny — ChatGPT-style UI
# ======================
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ThousandSunny</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }
        body {
            background: #0b0b0b;
            color: #e0e0e0;
            height: 100vh;
            display: flex;
            overflow: hidden;
        }
        .sidebar {
            width: 260px;
            background: #1a1a1a;
            display: flex;
            flex-direction: column;
            height: 100vh;
            border-right: 1px solid #333;
        }
        .logo {
            padding: 20px 16px 16px;
            font-size: 22px;
            font-weight: 700;
            color: #10a37f;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .logo i {
            font-size: 24px;
        }
        .new-chat-btn {
            margin: 12px 12px 16px;
            padding: 12px;
            background: #2d2d2d;
            color: white;
            border: 1px solid #444;
            border-radius: 6px;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 10px;
            font-weight: 500;
        }
        .new-chat-btn:hover {
            background: #3a3a3a;
        }
        .conversations {
            flex: 1;
            overflow-y: auto;
            padding: 0 4px;
        }
        .conv-item {
            padding: 12px 12px;
            color: #ccc;
            cursor: pointer;
            border-left: 3px solid transparent;
            font-size: 14px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-radius: 6px;
            margin: 0 4px 4px;
        }
        .conv-item:hover {
            background: #252525;
        }
        .conv-item.active {
            color: white;
            border-left: 3px solid #10a37f;
            background: #202020;
        }
        .conv-title {
            flex: 1;
            overflow: hidden;
            text-overflow: ellipsis;
            padding-right: 6px;
        }
        .delete-btn {
            opacity: 0;
            background: none;
            border: none;
            color: #ff6b6b;
            cursor: pointer;
            font-size: 14px;
            padding: 4px;
            margin-left: 8px;
            border-radius: 4px;
        }
        .conv-item:hover .delete-btn {
            opacity: 1;
        }
        .delete-btn:hover {
            background: rgba(255, 107, 107, 0.2);
        }
        .main {
            flex: 1;
            display: flex;
            flex-direction: column;
            height: 100vh;
        }
        header {
            padding: 16px 24px;
            background: #1a1a1a;
            border-bottom: 1px solid #333;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .chat-title {
            font-size: 18px;
            font-weight: 600;
            color: #fff;
            max-width: 60%;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }
        .rename-input {
            background: #2d2d2d;
            color: white;
            border: 1px solid #444;
            border-radius: 4px;
            padding: 4px 8px;
            font-size: 16px;
            width: 200px;
            display: none;
        }
        .chat-messages {
            flex: 1;
            overflow-y: auto;
            padding: 24px;
            display: flex;
            flex-direction: column;
            gap: 24px;
        }
        .message {
            max-width: 85%;
            padding: 16px 20px;
            border-radius: 12px;
            line-height: 1.6;
            white-space: pre-wrap;
            word-break: break-word;
        }
        .user-message {
            background: #343541;
            align-self: flex-end;
        }
        .ai-message {
            background: #444654;
            align-self: flex-start;
        }
        .typing {
            background: #444654;
            align-self: flex-start;
            padding: 16px 20px;
            border-radius: 12px;
            display: none;
        }
        .typing span {
            height: 8px; width: 8px; float: left; margin: 0 3px; background: #10a37f; border-radius: 50%; opacity: 0.4;
        }
        .typing span:nth-child(1) { animation: typing 1.4s infinite; }
        .typing span:nth-child(2) { animation: typing 1.4s infinite 0.2s; }
        .typing span:nth-child(3) { animation: typing 1.4s infinite 0.4s; }
        @keyframes typing { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-5px); opacity:1; } }

        .input-area {
            padding: 16px 24px;
            background: #1a1a1a;
            border-top: 1px solid #333;
            display: flex;
            gap: 12px;
        }
        #userInput {
            flex: 1;
            padding: 14px 18px;
            border-radius: 8px;
            background: #343541;
            color: white;
            font-size: 16px;
            border: 1px solid #444;
            resize: none;
            max-height: 150px;
            outline: none;
        }
        #userInput:focus { border-color: #10a37f; }
        #sendBtn {
            width: 48px;
            height: 48px;
            border-radius: 6px;
            background: #10a37f;
            color: white;
            border: none;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 18px;
        }
        #sendBtn:hover { background: #0e8f6d; }
        #sendBtn:disabled { opacity: 0.6; cursor: not-allowed; }

        ::-webkit-scrollbar { width: 8px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: #444; border-radius: 4px; }
        ::-webkit-scrollbar-thumb:hover { background: #666; }
    </style>
</head>
<body>
    <div class="sidebar">
        <div class="logo">
            <i class="fas fa-sun"></i>
            <span>ThousandSunny</span>
        </div>
        <button class="new-chat-btn" id="newChatBtn">
            <i class="fas fa-plus"></i> New Chat
        </button>
        <div class="conversations" id="conversationsList"></div>
    </div>

    <div class="main">
        <header>
            <div class="chat-title" id="chatTitle">New Chat</div>
            <button class="new-chat-btn" style="margin:0;" onclick="renameCurrentChat()">
                <i class="fas fa-edit"></i> Rename
            </button>
            <input type="text" id="renameInput" class="rename-input" maxlength="40">
        </header>
        <div class="chat-messages" id="chatMessages">
            <div class="message ai-message">Hello! I'm your AI companion aboard the ThousandSunny. How can I help you today? 🌞</div>
        </div>
        <div class="typing" id="typingIndicator">
            <span></span><span></span><span></span>
        </div>
        <div class="input-area">
            <textarea id="userInput" placeholder="Send a message..." rows="1"></textarea>
            <button id="sendBtn" onclick="sendMessage()">
                <i class="fas fa-paper-plane"></i>
            </button>
        </div>
    </div>

    <script>
        let conversations = JSON.parse(localStorage.getItem('conversations')) || {};
        let currentChatId = localStorage.getItem('currentChatId');

        // Ensure at least one chat exists
        if (!currentChatId || !conversations[currentChatId]) {
            currentChatId = Date.now().toString();
            conversations[currentChatId] = { title: 'New Chat', messages: [] };
            saveConversations();
        }

        const chatMessages = document.getElementById('chatMessages');
        const userInput = document.getElementById('userInput');
        const conversationsList = document.getElementById('conversationsList');
        const chatTitle = document.getElementById('chatTitle');
        const renameInput = document.getElementById('renameInput');
        const typingIndicator = document.getElementById('typingIndicator');

        loadConversationsList();
        loadChat(currentChatId);

        function saveConversations() {
            localStorage.setItem('conversations', JSON.stringify(conversations));
            localStorage.setItem('currentChatId', currentChatId);
        }

        function generateChatPreview(messages) {
            if (messages.length === 0) return 'New Chat';
            const firstUserMsg = messages.find(m => m.role === 'user');
            return firstUserMsg ? firstUserMsg.content.substring(0, 30) + (firstUserMsg.content.length > 30 ? '...' : '') : 'New Chat';
        }

        function loadConversationsList() {
            conversationsList.innerHTML = '';
            const sorted = Object.entries(conversations).sort((a, b) => (b[1].updatedAt || 0) - (a[1].updatedAt || 0));
            sorted.forEach(([id, conv]) => {
                const el = document.createElement('div');
                el.className = 'conv-item ' + (id === currentChatId ? 'active' : '');
                
                const titleSpan = document.createElement('span');
                titleSpan.className = 'conv-title';
                titleSpan.textContent = conv.title || generateChatPreview(conv.messages);
                titleSpan.onclick = (e) => {
                    e.stopPropagation();
                    switchChat(id);
                };
                
                const deleteBtn = document.createElement('button');
                deleteBtn.className = 'delete-btn';
                deleteBtn.innerHTML = '<i class="fas fa-trash"></i>';
                deleteBtn.onclick = (e) => {
                    e.stopPropagation();
                    deleteChat(id);
                };
                
                el.appendChild(titleSpan);
                el.appendChild(deleteBtn);
                conversationsList.appendChild(el);
            });
        }

        function switchChat(id) {
            if (currentChatId === id) return;
            currentChatId = id;
            loadChat(id);
            loadConversationsList();
            saveConversations();
        }

        function loadChat(id) {
            chatMessages.innerHTML = '';
            const conv = conversations[id];
            chatTitle.textContent = conv.title || 'New Chat';
            if (conv.messages.length === 0) {
                addMessageToDOM("Hello! I'm your AI companion aboard the ThousandSunny. How can I help you today? 🌞", false);
            } else {
                conv.messages.forEach(msg => {
                    addMessageToDOM(msg.content, msg.role === 'user');
                });
            }
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }

        function addMessageToDOM(text, isUser = false) {
            const msgDiv = document.createElement('div');
            msgDiv.classList.add('message', isUser ? 'user-message' : 'ai-message');
            msgDiv.textContent = text;
            chatMessages.appendChild(msgDiv);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }

        function showTyping(show) {
            typingIndicator.style.display = show ? 'block' : 'none';
            if (show) chatMessages.scrollTop = chatMessages.scrollHeight;
        }

        function updateCurrentChatTitle(title) {
            conversations[currentChatId].title = title;
            conversations[currentChatId].updatedAt = Date.now();
            chatTitle.textContent = title;
            saveConversations();
            loadConversationsList();
        }

        function renameCurrentChat() {
            const currentTitle = conversations[currentChatId].title || 'New Chat';
            renameInput.style.display = 'inline-block';
            renameInput.value = currentTitle;
            renameInput.focus();
            const done = () => {
                const newTitle = renameInput.value.trim().substring(0, 40) || 'New Chat';
                updateCurrentChatTitle(newTitle);
                renameInput.style.display = 'none';
                renameInput.removeEventListener('blur', done);
                renameInput.removeEventListener('keydown', handleKey);
            };
            const handleKey = (e) => { if (e.key === 'Enter') done(); };
            renameInput.addEventListener('blur', done);
            renameInput.addEventListener('keydown', handleKey);
        }

        function deleteChat(id) {
            if (Object.keys(conversations).length <= 1) {
                alert("You must have at least one chat.");
                return;
            }
            if (!confirm("Delete this conversation? This cannot be undone.")) return;

            delete conversations[id];
            saveConversations();

            if (id === currentChatId) {
                const remainingIds = Object.keys(conversations);
                currentChatId = remainingIds[0] || null;
                if (currentChatId) {
                    loadChat(currentChatId);
                } else {
                    currentChatId = Date.now().toString();
                    conversations[currentChatId] = { title: 'New Chat', messages: [] };
                    loadChat(currentChatId);
                }
            }
            loadConversationsList();
        }

        async function sendMessage() {
            const text = userInput.value.trim();
            if (!text) return;

            addMessageToDOM(text, true);
            userInput.value = '';

            conversations[currentChatId].messages.push({ role: 'user', content: text, timestamp: Date.now() });
            if (!conversations[currentChatId].title || conversations[currentChatId].title === 'New Chat') {
                updateCurrentChatTitle(generateChatPreview(conversations[currentChatId].messages));
            }

            showTyping(true);

            try {
                const response = await fetch('/api/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: text })
                });

                const data = await response.json();
                showTyping(false);

                if (response.ok) {
                    typeMessage(data.reply);
                    conversations[currentChatId].messages.push({ role: 'assistant', content: data.reply, timestamp: Date.now() });
                    conversations[currentChatId].updatedAt = Date.now();
                    saveConversations();
                } else {
                    addMessageToDOM("⚠️ " + (data.error || "Failed to get response."), false);
                }
            } catch (err) {
                showTyping(false);
                addMessageToDOM("🌐 Network error: " + err.message, false);
            }
        }

        function typeMessage(text) {
            let i = 0;
            const msgDiv = document.createElement('div');
            msgDiv.classList.add('message', 'ai-message');
            chatMessages.appendChild(msgDiv);
            const typing = () => {
                if (i < text.length) {
                    msgDiv.textContent = text.substring(0, i + 1);
                    chatMessages.scrollTop = chatMessages.scrollHeight;
                    i++;
                    setTimeout(typing, 15);
                }
            };
            typing();
        }

        // Events
        document.getElementById('newChatBtn').onclick = () => {
            const newId = Date.now().toString();
            conversations[newId] = { title: 'New Chat', messages: [] };
            switchChat(newId);
        };

        userInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });
        userInput.addEventListener('input', () => {
            userInput.style.height = 'auto';
            userInput.style.height = Math.min(userInput.scrollHeight, 150) + 'px';
        });
    </script>
</body>
</html>
'''

# ======================
# BACKEND API
# ======================
@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        if not user_message:
            return jsonify({'error': 'Message cannot be empty'}), 400

        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:5000",
            "X-Title": "ThousandSunny"
        }

        payload = {
            "model": MODEL,
            "messages": [
                {"role": "system", "content": "You are a helpful, friendly, and concise AI assistant. Respond in a natural, conversational tone. You are the AI companion aboard the pirate ship 'Thousand Sunny'."},
                {"role": "user", "content": user_message}
            ]
        }

        response = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=30)
        if response.status_code == 200:
            ai_reply = response.json()['choices'][0]['message']['content']
            return jsonify({'reply': ai_reply})
        else:
            return jsonify({'error': f'API error: {response.status_code}'}), 500

    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

# ======================
if __name__ == '__main__':
    print("⛵ ThousandSunny AI Chat running at http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)