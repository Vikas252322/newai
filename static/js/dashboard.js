/* ============================================================
   LUMINA AI — DASHBOARD / CHAT SCRIPT (FINAL FIXED)
   ============================================================ */

const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const chatMessages = document.getElementById('chatMessages');
const chatTitle = document.getElementById('chatTitle');


// ==============================
// SAFE FORMAT RESPONSE
// ==============================
function formatResponse(text) {
  if (!text || typeof text !== "string") {
    return "⚠️ Server busy. Try again.";
  }

  text = text.replace(/```(\w*)\n?([\s\S]*?)```/g, (_, lang, code) =>
    `<pre><code>${escapeHtml(code.trim())}</code></pre>`
  );

  text = text.replace(/`([^`]+)`/g, '<code>$1</code>');
  text = text.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  text = text.replace(/\*(.+?)\*/g, '<em>$1</em>');
  text = text.replace(/\n/g, '<br>');

  return text;
}

function escapeHtml(str) {
  if (!str) return "";
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}


// ==============================
// ADD USER MESSAGE
// ==============================
function addUserMessage(text) {
  const pair = document.createElement('div');
  pair.className = 'message-pair';

  pair.innerHTML = `
    <div class="msg user-msg">
      <div class="msg-bubble user-bubble">${escapeHtml(text)}</div>
      <div class="msg-meta">now</div>
    </div>
  `;

  chatMessages.appendChild(pair);
  scrollToBottom();
  return pair;
}


// ==============================
// ADD AI MESSAGE
// ==============================
function addAiMessage(pair, responseText, timestamp) {
  const aiDiv = document.createElement('div');
  aiDiv.className = 'msg ai-msg';

  aiDiv.innerHTML = `
    <div class="msg-avatar">◈</div>
    <div class="msg-content">
      <div class="msg-bubble ai-bubble">${formatResponse(responseText)}</div>
      <div class="msg-meta">${timestamp || ''}</div>
    </div>
  `;

  pair.appendChild(aiDiv);
  scrollToBottom();
}


// ==============================
// SCROLL
// ==============================
function scrollToBottom() {
  chatMessages.scrollTop = chatMessages.scrollHeight;
}


// ==============================
// SEND MESSAGE (FIXED)
// ==============================
async function sendMessage() {
  const text = messageInput.value.trim();
  if (!text || sendBtn.disabled) return;

  messageInput.value = '';
  sendBtn.disabled = true;

  const pair = addUserMessage(text);

  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: text,
        session_id: activeSessionId || ''
      })
    });

    const data = await res.json();

    // ✅ SAFE RESPONSE
    let botReply = "⚠️ Server busy. Try again.";

    if (data && typeof data.response === "string") {
      botReply = data.response;
    }

    addAiMessage(pair, botReply, data.timestamp);

    if (data.session_id) {
      activeSessionId = data.session_id;
    }

  } catch (err) {
    addAiMessage(pair, "❌ Network error. Check server.", "");
  }

  setTimeout(() => {
    sendBtn.disabled = false;
  }, 3000);
}


// ==============================
// ENABLE BUTTON
// ==============================
messageInput.addEventListener('input', () => {
  sendBtn.disabled = messageInput.value.trim().length === 0;
});