// Состояние приложения
const state = {
    selectedChat: null,
    messages: [],
    inputMessage: '',
    isSidebarOpen: window.innerWidth >= 1024,
    chats: [
        { 
            id: 1, 
            title: 'Новый чат', 
            messages: [] 
        },
        { 
            id: 2, 
            title: 'Помощь с кодом', 
            messages: [
                { text: 'Как мне создать веб-страницу?', sender: 'user' },
                { text: 'Я помогу вам с созданием веб-страницы!', sender: 'ai' }
            ] 
        },
        { 
            id: 3, 
            title: 'Идеи для проекта', 
            messages: [
                { text: 'Нужны идеи для стартапа', sender: 'user' },
                { text: 'Как насчет приложения для управления личными финансами с ИИ-аналитикой?', sender: 'ai' }
            ] 
        },
    ]
};

// Инициализация приложения
document.addEventListener('DOMContentLoaded', () => {
    initializeApp();
    renderChatList();
    updateUI();
    setupEventListeners();
});

// Инициализация приложения
function initializeApp() {
    // Проверяем размер экрана при загрузке
    if (window.innerWidth < 1024) {
        state.isSidebarOpen = false;
        document.getElementById('sidebar').classList.remove('open');
    } else {
        state.isSidebarOpen = true;
        document.getElementById('sidebar').classList.add('open');
    }
}

// Настройка обработчиков событий
function setupEventListeners() {
    // Кнопка нового чата
    document.getElementById('new-chat-btn').addEventListener('click', createNewChat);
    document.getElementById('welcome-new-chat').addEventListener('click', createNewChat);
    
    // Открытие/закрытие сайдбара
    document.getElementById('open-sidebar').addEventListener('click', toggleSidebar);
    document.getElementById('close-sidebar').addEventListener('click', toggleSidebar);
    
    // Отправка сообщения
    document.getElementById('send-message-btn').addEventListener('click', handleSendMessage);
    document.getElementById('message-input').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleSendMessage();
    });
    
    // Ввод сообщения
    document.getElementById('message-input').addEventListener('input', (e) => {
        state.inputMessage = e.target.value;
        updateSendButtonState();
    });
    
    // Адаптивность при изменении размера окна
    window.addEventListener('resize', () => {
        if (window.innerWidth >= 1024) {
            state.isSidebarOpen = true;
            document.getElementById('sidebar').classList.add('open');
        } else {
            state.isSidebarOpen = false;
            document.getElementById('sidebar').classList.remove('open');
        }
    });
}

// Функция для получения ответа ИИ
function getAIResponse(message) {
    const responses = [
        "Это интересный вопрос! Давайте рассмотрим это подробнее.",
        "Я понимаю, что вы имеете в виду. Вот мой ответ...",
        "Отличный вопрос! Искусственный интеллект постоянно развивается.",
        "Благодарю за ваш запрос. Я постараюсь дать максимально полезный ответ.",
        "Это важная тема. Давайте разберем ее пошагово.",
        "Интересная перспектива! Я бы предложил рассмотреть следующее...",
        "Хорошо, давайте решим эту задачу вместе.",
        "Я вижу, что вы ищете решение. Вот что я могу предложить..."
    ];
    return responses[Math.floor(Math.random() * responses.length)];
}

// Обработчики событий
function handleSendMessage() {
    if (!state.inputMessage.trim()) return;
    
    const newMessage = {
        text: state.inputMessage,
        sender: 'user'
    };
    
    const aiResponse = {
        text: getAIResponse(state.inputMessage),
        sender: 'ai'
    };
    
    // Обновляем сообщения
    state.messages = [...state.messages, newMessage, aiResponse];
    
    // Обновляем чаты
    state.chats = state.chats.map(chat => 
        chat.id === state.selectedChat 
            ? { ...chat, messages: [...chat.messages, newMessage, aiResponse] } 
            : chat
    );
    
    state.inputMessage = '';
    document.getElementById('message-input').value = '';
    
    // Перерисовываем интерфейс
    renderMessages();
    renderChatList();
    updateSendButtonState();
}

function createNewChat() {
    const newChat = {
        id: Date.now(),
        title: 'Новый чат',
        messages: []
    };
    
    state.chats = [newChat, ...state.chats];
    state.selectedChat = newChat.id;
    state.messages = [];
    
    renderChatList();
    updateUI();
    
    // На мобильных устройствах закрываем сайдбар после выбора чата
    if (window.innerWidth < 1024) {
        state.isSidebarOpen = false;
        document.getElementById('sidebar').classList.remove('open');
    }
    
    // Фокус на поле ввода
    setTimeout(() => {
        document.getElementById('message-input').focus();
    }, 100);
}

function deleteChat(chatId, event) {
    if (event) event.stopPropagation();
    
    state.chats = state.chats.filter(chat => chat.id !== chatId);
    
    if (state.selectedChat === chatId) {
        state.selectedChat = null;
        state.messages = [];
    }
    
    renderChatList();
    updateUI();
}

function selectChat(chatId) {
    state.selectedChat = chatId;
    const chat = state.chats.find(c => c.id === chatId);
    state.messages = chat?.messages || [];
    
    updateUI();
    renderMessages();
    
    // На мобильных устройствах закрываем сайдбар после выбора чата
    if (window.innerWidth < 1024) {
        state.isSidebarOpen = false;
        document.getElementById('sidebar').classList.remove('open');
    }
    
    // Фокус на поле ввода
    setTimeout(() => {
        document.getElementById('message-input').focus();
    }, 100);
}

function toggleSidebar() {
    state.isSidebarOpen = !state.isSidebarOpen;
    const sidebar = document.getElementById('sidebar');
    
    if (state.isSidebarOpen) {
        sidebar.classList.add('open');
    } else {
        sidebar.classList.remove('open');
    }
}

// Функции рендеринга
function renderChatList() {
    const chatsContainer = document.getElementById('chats-container');
    chatsContainer.innerHTML = '';
    
    state.chats.forEach(chat => {
        const chatElement = document.createElement('div');
        chatElement.className = `chat-item ${state.selectedChat === chat.id ? 'active' : ''}`;
        chatElement.addEventListener('click', () => selectChat(chat.id));
        
        chatElement.innerHTML = `
            <div class="chat-header">
                <div class="chat-title">${chat.title}</div>
                <button class="delete-chat-btn" onclick="deleteChat(${chat.id}, event)">
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" width="16" height="16">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                    </svg>
                </button>
            </div>
            <div class="chat-preview">
                ${chat.messages.length > 0 ? chat.messages[chat.messages.length - 1].text : 'Нет сообщений'}
            </div>
        `;
        
        chatsContainer.appendChild(chatElement);
    });
}

function renderMessages() {
    const messagesContainer = document.getElementById('messages-container');
    
    if (state.selectedChat) {
        messagesContainer.innerHTML = `
            <div class="messages-list">
                ${state.messages.map(message => `
                    <div class="message ${message.sender}">
                        <div class="message-bubble">${message.text}</div>
                    </div>
                `).join('')}
            </div>
        `;
        
        // Прокрутка к последнему сообщению
        setTimeout(() => {
            messagesContainer.scrollTop = messagesContainer.scrollHeight;
        }, 0);
    } else {
        messagesContainer.innerHTML = `
            <div class="welcome-screen">
                <div class="welcome-icon">
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 10h.01M12 10h.01M16 10h.01M9 16H5a2 2 0 01-2-2V6a2 2 0 012-2h14a2 2 0 012 2v8a2 2 0 01-2 2h-5l-5 5v-5z" />
                    </svg>
                </div>
                <h3>Добро пожаловать в AI Chat</h3>
                <p>Выберите существующий чат из списка слева или создайте новый, чтобы начать общение с искусственным интеллектом.</p>
                <button id="welcome-new-chat" class="new-chat-btn large">
                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor">
                        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
                    </svg>
                    Создать новый чат
                </button>
            </div>
        `;
        
        // Добавляем обработчик события для кнопки в приветственном экране
        document.getElementById('welcome-new-chat').addEventListener('click', createNewChat);
    }
}

function updateUI() {
    // Обновляем заголовок чата
    const chatTitle = document.getElementById('chat-title');
    if (state.selectedChat) {
        const chat = state.chats.find(c => c.id === state.selectedChat);
        chatTitle.textContent = chat?.title || 'Чат';
    } else {
        chatTitle.textContent = 'Выберите чат';
    }
    
    // Показываем/скрываем поле ввода
    const inputContainer = document.getElementById('input-container');
    if (state.selectedChat) {
        inputContainer.classList.remove('hidden');
    } else {
        inputContainer.classList.add('hidden');
    }
    
    // Обновляем сообщения
    renderMessages();
    updateSendButtonState();
}

function updateSendButtonState() {
    const sendButton = document.getElementById('send-message-btn');
    sendButton.disabled = !state.inputMessage.trim();
}

// Делаем функции глобальными для обработки событий в HTML
window.deleteChat = deleteChat;
window.selectChat = selectChat;