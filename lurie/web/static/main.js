const messagesEl = document.getElementById('messages');
const inputEl = document.getElementById('message-input');
const sendBtn = document.getElementById('send-btn');
const newChatBtn = document.getElementById('new-chat');

function appendMessage(text, role) {
  const el = document.createElement('div');
  el.className = `message ${role}`;
  el.textContent = text;
  messagesEl.appendChild(el);
  el.scrollIntoView({ behavior: 'smooth', block: 'end' });
  return el;
}

function showLoading() {
  const el = document.createElement('div');
  el.className = 'loading';
  el.id = 'loading-indicator';
  for (let i = 0; i < 3; i++) {
    el.appendChild(document.createElement('span'));
  }
  messagesEl.appendChild(el);
  el.scrollIntoView({ behavior: 'smooth', block: 'end' });
}

function removeLoading() {
  const el = document.getElementById('loading-indicator');
  if (el) el.remove();
}

function setDisabled(disabled) {
  inputEl.disabled = disabled;
  sendBtn.disabled = disabled;
}

async function sendMessage() {
  const text = inputEl.value.trim();
  if (!text) return;

  inputEl.value = '';
  appendMessage(text, 'user');
  setDisabled(true);
  showLoading();

  try {
    const resp = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text }),
    });
    removeLoading();
    if (resp.ok) {
      const data = await resp.json();
      appendMessage(data.response, 'lurie');
    } else {
      const data = await resp.json().catch(() => ({ detail: 'Unknown error' }));
      appendMessage(`Error: ${data.detail || 'Unknown error'}`, 'error');
    }
  } catch (err) {
    removeLoading();
    appendMessage(`Error: ${err.message}`, 'error');
  } finally {
    setDisabled(false);
    inputEl.focus();
  }
}

sendBtn.addEventListener('click', sendMessage);

inputEl.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

newChatBtn.addEventListener('click', async () => {
  await fetch('/chat/reset', { method: 'POST' });
  messagesEl.replaceChildren();
  inputEl.focus();
});
