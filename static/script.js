/**
 * StudyNest — Main JavaScript
 * Handles: sidebar toggle, chat polling, video call modal
 */

// ─── Sidebar Mobile Toggle ────────────────────────────────
const sidebar = document.getElementById('sidebar');
const mobileToggle = document.getElementById('mobileToggle');

if (mobileToggle && sidebar) {
  mobileToggle.addEventListener('click', () => {
    sidebar.classList.toggle('open');
  });

  // Close sidebar when clicking outside on mobile
  document.addEventListener('click', (e) => {
    if (window.innerWidth < 768 &&
        sidebar.classList.contains('open') &&
        !sidebar.contains(e.target) &&
        e.target !== mobileToggle) {
      sidebar.classList.remove('open');
    }
  });
}

// ─── Chat System ──────────────────────────────────────────
let lastTimestamp = "";
let pollingInterval = null;
let currentGroupCode = null;
let currentUserEmail = null;

/**
 * Initialize the chat for a given group.
 * Called from the chat.html template.
 */
function initChat(groupCode, userEmail) {
  currentGroupCode = groupCode;
  currentUserEmail = userEmail;

  if (!groupCode) return;

  // Load initial messages
  fetchMessages();

  // Poll for new messages every 1.5 seconds
  if (pollingInterval) clearInterval(pollingInterval);
  pollingInterval = setInterval(fetchMessages, 1500);

  // Send on Enter key
  const input = document.getElementById('chatInput');
  if (input) {
    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
      }
    });
  }
}

/**
 * Fetch messages from server (incremental using lastTimestamp).
 */
async function fetchMessages() {
  if (!currentGroupCode) return;

  try {
    const url = `/get_messages?group_code=${encodeURIComponent(currentGroupCode)}&after=${encodeURIComponent(lastTimestamp)}`;
    const res = await fetch(url);
    if (!res.ok) return;

    const msgs = await res.json();
    if (msgs.length > 0) {
      appendMessages(msgs);
      lastTimestamp = msgs[msgs.length - 1].timestamp;
    }
  } catch (err) {
    console.error("Polling error:", err);
  }
}

/**
 * Append new messages to the chat area.
 */
function appendMessages(msgs) {
  const area = document.getElementById('messagesArea');
  if (!area) return;

  // On first load (empty area), clear placeholder
  const placeholder = area.querySelector('.chat-placeholder');
  if (placeholder) placeholder.remove();

  msgs.forEach(msg => {
    const isMe = msg.sender_email === currentUserEmail;
    const bubble = document.createElement('div');
    bubble.className = `msg-bubble ${isMe ? 'me' : 'other'}`;

    const time = msg.timestamp.split(" ")[1]?.substring(0, 5) || "";

    bubble.innerHTML = `
      ${!isMe ? `<div class="msg-sender">${escapeHtml(msg.sender_name)}</div>` : ''}
      <div class="msg-text">${escapeHtml(msg.text)}</div>
      <div class="msg-time">${time}</div>
    `;
    area.appendChild(bubble);
  });

  // Auto-scroll to bottom
  area.scrollTop = area.scrollHeight;
}

/**
 * Send a chat message.
 */
async function sendMessage() {
  const input = document.getElementById('chatInput');
  if (!input) return;

  const text = input.value.trim();
  if (!text || !currentGroupCode) return;

  input.value = "";

  try {
    const res = await fetch('/send_message', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ group_code: currentGroupCode, text: text })
    });

    if (!res.ok) {
      console.error("Failed to send message");
    }
    // Immediately fetch to show our own message
    await fetchMessages();
  } catch (err) {
    console.error("Send error:", err);
  }
}

/**
 * Simple HTML escaping to prevent XSS.
 */
function escapeHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#x27;");
}

// ─── Video Call Modal ─────────────────────────────────────
/**
 * Open Jitsi Meet in an inline modal iframe.
 * @param {string} roomName - Jitsi room name (group code)
 */
function openVideoCall(roomName) {
  const modal = document.getElementById('videoModal');
  const iframe = document.getElementById('jitsiFrame');
  if (!modal || !iframe) return;

  // Set the Jitsi URL with the group code as room name
  iframe.src = `https://meet.jit.si/StudyNest_${roomName}`;
  modal.classList.add('open');
}

function closeVideoCall() {
  const modal = document.getElementById('videoModal');
  const iframe = document.getElementById('jitsiFrame');
  if (!modal || !iframe) return;

  modal.classList.remove('open');
  iframe.src = "";  // Stop the call
}

// Close modal on backdrop click
document.addEventListener('click', (e) => {
  const modal = document.getElementById('videoModal');
  if (modal && e.target === modal) {
    closeVideoCall();
  }
});

// ─── Copy group code to clipboard ────────────────────────
function copyCode(code) {
  navigator.clipboard.writeText(code).then(() => {
    showToast("Code copied: " + code);
  }).catch(() => {
    // Fallback
    const el = document.createElement('textarea');
    el.value = code;
    document.body.appendChild(el);
    el.select();
    document.execCommand('copy');
    document.body.removeChild(el);
    showToast("Code copied: " + code);
  });
}

// ─── Simple Toast Notification ───────────────────────────
function showToast(message) {
  const existing = document.querySelector('.toast');
  if (existing) existing.remove();

  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.textContent = message;
  toast.style.cssText = `
    position: fixed; bottom: 2rem; right: 2rem;
    background: var(--ink); color: #fff;
    padding: 0.75rem 1.25rem; border-radius: 8px;
    font-size: 0.88rem; font-weight: 500;
    z-index: 9999; box-shadow: 0 4px 16px rgba(0,0,0,0.2);
    animation: slideUp 0.3s ease;
  `;
  document.body.appendChild(toast);
  setTimeout(() => toast.remove(), 2500);
}

// Add toast animation
const style = document.createElement('style');
style.textContent = `
  @keyframes slideUp {
    from { transform: translateY(20px); opacity: 0; }
    to   { transform: translateY(0);    opacity: 1; }
  }
`;
document.head.appendChild(style);
