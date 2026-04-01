const messagesEl = document.getElementById('messages');
const inputEl = document.getElementById('message-input');
const sendBtn = document.getElementById('send-btn');
const newChatBtn = document.getElementById('new-chat');
const sessionListEl = document.getElementById('session-list');
const toggleSidebarBtn = document.getElementById('toggle-sidebar');
const sidebarEl = document.getElementById('sidebar');
const backdropEl = document.getElementById('sidebar-backdrop');
const closeSidebarBtn = document.getElementById('close-sidebar');

let activeSessionId = null;

// --- Sidebar drawer (mobile) ---

function openSidebar() {
  sidebarEl.classList.add('open');
  backdropEl.classList.add('open');
}

function closeSidebar() {
  sidebarEl.classList.remove('open');
  backdropEl.classList.remove('open');
}

toggleSidebarBtn.addEventListener('click', openSidebar);
closeSidebarBtn.addEventListener('click', closeSidebar);
backdropEl.addEventListener('click', closeSidebar);

// --- Session rendering ---

function formatTime(isoString) {
  const d = new Date(isoString);
  return d.toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  });
}

function renderSidebar(sessions) {
  sessionListEl.replaceChildren();
  sessions.forEach((s) => {
    const btn = document.createElement('button');
    btn.className = 'session-item' + (s.id === activeSessionId ? ' active' : '');
    btn.dataset.id = s.id;

    const time = document.createElement('div');
    time.className = 'session-time';
    time.textContent = formatTime(s.created_at);

    const preview = document.createElement('div');
    preview.className = 'session-preview';
    const text = s.first_message || 'New chat';
    preview.textContent = text.length > 45 ? text.slice(0, 45) + '\u2026' : text;

    btn.appendChild(time);
    btn.appendChild(preview);
    btn.addEventListener('click', () => activateSession(s.id));
    sessionListEl.appendChild(btn);
  });
}

async function loadSessions() {
  try {
    const resp = await fetch('/sessions');
    if (!resp.ok) return;
    const sessions = await resp.json();
    renderSidebar(sessions);
  } catch {
    // sidebar stays stale on network failure — acceptable
  }
}

// --- Session actions ---

async function activateSession(id) {
  const resp = await fetch(`/sessions/${id}/activate`, { method: 'POST' });
  if (!resp.ok) return;
  const data = await resp.json();
  activeSessionId = id;
  messagesEl.replaceChildren();
  (data.display_messages ?? []).forEach((m) => appendMessage(m.text, m.role));
  await loadSessions();
  closeSidebar();
}

// --- Messages ---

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
      activeSessionId = data.session_id;
      appendMessage(data.response, 'lurie');
      await loadSessions();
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
  const resp = await fetch('/sessions', { method: 'POST' });
  if (!resp.ok) return;
  const data = await resp.json();
  activeSessionId = data.id;
  messagesEl.replaceChildren();
  await loadSessions();
  closeSidebar();
  inputEl.focus();
});

// --- Init ---
loadSessions();
