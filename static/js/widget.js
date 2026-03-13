(function () {
  const ChatBot = {
    config: {
      apiUrl: '',
      position: 'bottom-right',
      primaryColor: '#7c6af7',
      botName: 'Assistant',
      welcomeMessage: 'Hello! How can I help you today?',
    },
    sessionId: null,
    isOpen: false,

    init(userConfig) {
      Object.assign(this.config, userConfig);
      this.injectStyles();
      this.buildWidget();
      this.loadPublicConfig();
    },

    async loadPublicConfig() {
      try {
        const res = await fetch(`${this.config.apiUrl}/api/config/public`);
        const data = await res.json();
        this.config.botName = data.bot_name || this.config.botName;
        this.config.welcomeMessage = data.welcome_message || this.config.welcomeMessage;
        document.getElementById('cb-bot-name').textContent = this.config.botName;
        // Replace default welcome with server's welcome message
        const msgs = document.getElementById('cb-messages');
        msgs.innerHTML = '';
        this.appendMessage(this.config.welcomeMessage, 'bot');
      } catch (e) {}
    },

    injectStyles() {
      const c = this.config.primaryColor;
      const pos = this.config.position.includes('right') ? 'right:24px' : 'left:24px';
      const style = document.createElement('style');
      style.textContent = `
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

        #cb-launcher {
          position:fixed; ${pos}; bottom:24px;
          width:56px; height:56px; background:${c};
          border-radius:50%; cursor:pointer;
          display:flex; align-items:center; justify-content:center;
          box-shadow:0 4px 24px rgba(0,0,0,0.25);
          z-index:9999; transition:transform .2s, box-shadow .2s;
        }
        #cb-launcher:hover { transform:scale(1.08); box-shadow:0 6px 32px rgba(0,0,0,0.32); }
        #cb-launcher .cb-icon-chat { display:flex; }
        #cb-launcher .cb-icon-close { display:none; }
        #cb-launcher.open .cb-icon-chat { display:none; }
        #cb-launcher.open .cb-icon-close { display:flex; }
        #cb-launcher svg { width:24px; height:24px; }

        #cb-window {
          position:fixed; ${pos}; bottom:92px;
          width:380px; background:#fff; border-radius:20px;
          box-shadow:0 8px 48px rgba(0,0,0,0.16);
          display:flex; flex-direction:column;
          z-index:9998; overflow:hidden;
          font-family:'Inter',sans-serif;
          transform:scale(0.92) translateY(20px); opacity:0; pointer-events:none;
          transition:all .28s cubic-bezier(.34,1.56,.64,1);
        }
        #cb-window.open { transform:scale(1) translateY(0); opacity:1; pointer-events:all; }

        #cb-header {
          background:${c}; padding:14px 16px;
          display:flex; align-items:center; gap:10px; flex-shrink:0;
        }
        .cb-avatar {
          width:36px; height:36px;
          background:rgba(255,255,255,0.2); border-radius:50%;
          display:flex; align-items:center; justify-content:center;
          font-size:17px; flex-shrink:0;
        }
        .cb-header-info { flex:1; min-width:0; }
        #cb-bot-name { font-weight:600; font-size:14px; color:white; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; }
        .cb-online { font-size:11px; color:rgba(255,255,255,0.75); display:flex; align-items:center; gap:4px; margin-top:1px; }
        .cb-online-dot { width:6px; height:6px; background:#4af09a; border-radius:50%; box-shadow:0 0 5px #4af09a; }

        .cb-header-btns { display:flex; gap:4px; }
        .cb-hbtn {
          width:30px; height:30px; border-radius:8px; border:none;
          background:rgba(255,255,255,0.15); color:white; cursor:pointer;
          display:flex; align-items:center; justify-content:center;
          transition:background .2s;
        }
        .cb-hbtn:hover { background:rgba(255,255,255,0.28); }
        .cb-hbtn svg { width:15px; height:15px; }

        #cb-messages {
          flex:1; overflow-y:auto; padding:16px;
          display:flex; flex-direction:column; gap:8px;
          min-height:280px; max-height:360px;
          background:#f7f7fb;
        }
        #cb-messages::-webkit-scrollbar { width:3px; }
        #cb-messages::-webkit-scrollbar-thumb { background:#ddd; border-radius:4px; }

        .cb-message {
          max-width:85%; padding:10px 14px;
          border-radius:18px; font-size:13.5px; line-height:1.6;
          animation:cbFadeIn .2s ease; word-break:break-word;
        }
        @keyframes cbFadeIn { from{opacity:0;transform:translateY(8px)} to{opacity:1;transform:translateY(0)} }
        .cb-message.bot {
          background:#fff; color:#1a1a2e;
          border-bottom-left-radius:4px; align-self:flex-start;
          box-shadow:0 1px 4px rgba(0,0,0,0.07);
        }
        .cb-message.user {
          background:${c}; color:white;
          border-bottom-right-radius:4px; align-self:flex-end;
        }

        /* Markdown inside bot messages */
        .cb-message.bot p { margin:0 0 7px; }
        .cb-message.bot p:last-child { margin-bottom:0; }
        .cb-message.bot strong { font-weight:600; }
        .cb-message.bot em { font-style:italic; }
        .cb-message.bot code {
          background:#f0f0f8; padding:1px 5px; border-radius:4px;
          font-family:monospace; font-size:12.5px; color:#5b3af5;
        }
        .cb-message.bot pre {
          background:#f0f0f8; padding:10px 12px; border-radius:8px;
          margin:6px 0; overflow-x:auto; white-space:pre;
        }
        .cb-message.bot pre code { background:none; padding:0; color:#333; font-size:12px; }
        .cb-message.bot ul, .cb-message.bot ol { padding-left:18px; margin:4px 0; }
        .cb-message.bot li { margin:2px 0; }

        .cb-typing {
          display:flex; gap:4px; align-items:center;
          padding:12px 16px; background:#fff;
          border-radius:18px; border-bottom-left-radius:4px;
          align-self:flex-start; box-shadow:0 1px 4px rgba(0,0,0,0.07);
        }
        .cb-dot { width:7px; height:7px; background:#bbb; border-radius:50%; animation:cbDot 1.2s infinite; }
        .cb-dot:nth-child(2){animation-delay:.2s}
        .cb-dot:nth-child(3){animation-delay:.4s}
        @keyframes cbDot { 0%,60%,100%{transform:translateY(0)} 30%{transform:translateY(-5px)} }

        #cb-input-row {
          display:flex; align-items:flex-end; gap:8px;
          border-top:1px solid #eef0f5; background:#fff;
          padding:10px 14px;
        }
        #cb-input {
          flex:1; border:none; outline:none; resize:none;
          padding:6px 0; font-size:14px;
          font-family:'Inter',sans-serif; background:transparent;
          max-height:120px; min-height:22px; line-height:1.5;
          color:#1a1a2e; overflow-y:auto;
        }
        #cb-input::placeholder { color:#aaa; }
        #cb-send {
          background:${c}; border:none;
          width:36px; height:36px; border-radius:10px; flex-shrink:0;
          cursor:pointer; display:flex; align-items:center; justify-content:center;
          transition:filter .2s, transform .15s; margin-bottom:1px;
        }
        #cb-send:hover { filter:brightness(1.1); transform:scale(1.05); }
        #cb-send:active { transform:scale(0.94); }
        #cb-send svg { width:16px; height:16px; fill:white; }
        #cb-send:disabled { opacity:0.5; cursor:default; transform:none; }

        #cb-powered {
          text-align:center; font-size:10px; color:#bbb;
          padding:5px 0 7px; background:#fff; letter-spacing:0.02em;
        }
      `;
      document.head.appendChild(style);
    },

    buildWidget() {
      const launcher = document.createElement('div');
      launcher.id = 'cb-launcher';
      launcher.innerHTML = `
        <span class="cb-icon-chat"><svg viewBox="0 0 24 24" fill="white"><path d="M20 2H4a2 2 0 0 0-2 2v18l4-4h14a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2z"/></svg></span>
        <span class="cb-icon-close"><svg viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2.5"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg></span>
      `;
      launcher.addEventListener('click', () => this.toggle());

      const win = document.createElement('div');
      win.id = 'cb-window';
      win.innerHTML = `
        <div id="cb-header">
          <div class="cb-avatar">🤖</div>
          <div class="cb-header-info">
            <div id="cb-bot-name">${this.config.botName}</div>
            <div class="cb-online"><span class="cb-online-dot"></span>Online</div>
          </div>
          <div class="cb-header-btns">
            <button class="cb-hbtn" id="cb-new-chat" title="New conversation">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                <path d="M12 5v14M5 12h14"/>
              </svg>
            </button>
            <button class="cb-hbtn" id="cb-close" title="Close">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
              </svg>
            </button>
          </div>
        </div>
        <div id="cb-messages"></div>
        <div id="cb-input-row">
          <textarea id="cb-input" rows="1" placeholder="Type a message… (Shift+Enter for new line)" autocomplete="off"></textarea>
          <button id="cb-send">
            <svg viewBox="0 0 24 24"><path d="M22 2L11 13M22 2L15 22l-4-9-9-4 20-7z"/></svg>
          </button>
        </div>
        <div id="cb-powered">Powered by AI</div>
      `;

      document.body.appendChild(launcher);
      document.body.appendChild(win);

      win.querySelector('#cb-close').addEventListener('click', () => this.toggle(false));
      win.querySelector('#cb-send').addEventListener('click', () => this.sendMessage());
      win.querySelector('#cb-new-chat').addEventListener('click', () => this.newConversation());

      const input = win.querySelector('#cb-input');
      input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
          e.preventDefault();
          this.sendMessage();
        }
      });
      input.addEventListener('input', () => {
        input.style.height = 'auto';
        input.style.height = Math.min(input.scrollHeight, 120) + 'px';
      });

      this.appendMessage(this.config.welcomeMessage, 'bot');
    },

    toggle(forceState) {
      this.isOpen = forceState !== undefined ? forceState : !this.isOpen;
      document.getElementById('cb-window').classList.toggle('open', this.isOpen);
      document.getElementById('cb-launcher').classList.toggle('open', this.isOpen);
      if (this.isOpen) document.getElementById('cb-input').focus();
    },

    newConversation() {
      this.sessionId = null;
      document.getElementById('cb-messages').innerHTML = '';
      this.appendMessage(this.config.welcomeMessage, 'bot');
    },

    renderMarkdown(raw) {
      // Escape HTML to prevent XSS
      let s = raw
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;');

      // Fenced code blocks
      s = s.replace(/```[\w]*\n?([\s\S]*?)```/g, (_, code) =>
        `<pre><code>${code.trim()}</code></pre>`
      );

      // Inline code
      s = s.replace(/`([^`\n]+)`/g, '<code>$1</code>');

      // Bold
      s = s.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
      s = s.replace(/__(.+?)__/g, '<strong>$1</strong>');

      // Italic
      s = s.replace(/\*([^*\n]+)\*/g, '<em>$1</em>');
      s = s.replace(/_([^_\n]+)_/g, '<em>$1</em>');

      // Lists — collect runs of list lines and wrap in <ul>/<ol>
      const lines = s.split('\n');
      const out = [];
      let listType = null;

      for (const line of lines) {
        const ul = line.match(/^[\*\-] (.+)/);
        const ol = line.match(/^\d+\. (.+)/);
        if (ul) {
          if (listType !== 'ul') { if (listType) out.push(`</${listType}>`); out.push('<ul>'); listType = 'ul'; }
          out.push(`<li>${ul[1]}</li>`);
        } else if (ol) {
          if (listType !== 'ol') { if (listType) out.push(`</${listType}>`); out.push('<ol>'); listType = 'ol'; }
          out.push(`<li>${ol[1]}</li>`);
        } else {
          if (listType) { out.push(`</${listType}>`); listType = null; }
          out.push(line);
        }
      }
      if (listType) out.push(`</${listType}>`);
      s = out.join('\n');

      // Paragraphs: split on blank lines, wrap non-block content in <p>
      const blocks = s.split(/\n{2,}/);
      s = blocks.map(block => {
        const t = block.trim();
        if (!t) return '';
        if (/^<(pre|ul|ol|li)/.test(t)) return t;
        return '<p>' + t.replace(/\n/g, '<br>') + '</p>';
      }).join('');

      return s;
    },

    appendMessage(text, role) {
      const msgs = document.getElementById('cb-messages');
      const div = document.createElement('div');
      div.className = `cb-message ${role}`;
      if (role === 'bot') {
        div.innerHTML = this.renderMarkdown(text);
      } else {
        div.textContent = text;
      }
      msgs.appendChild(div);
      msgs.scrollTop = msgs.scrollHeight;
      return div;
    },

    showTyping() {
      const msgs = document.getElementById('cb-messages');
      const div = document.createElement('div');
      div.className = 'cb-typing';
      div.id = 'cb-typing-indicator';
      div.innerHTML = '<div class="cb-dot"></div><div class="cb-dot"></div><div class="cb-dot"></div>';
      msgs.appendChild(div);
      msgs.scrollTop = msgs.scrollHeight;
    },

    hideTyping() {
      const t = document.getElementById('cb-typing-indicator');
      if (t) t.remove();
    },

    async sendMessage() {
      const input = document.getElementById('cb-input');
      const text = input.value.trim();
      if (!text) return;

      input.value = '';
      input.style.height = 'auto';
      input.disabled = true;
      document.getElementById('cb-send').disabled = true;
      this.appendMessage(text, 'user');
      this.showTyping();

      try {
        const res = await fetch(`${this.config.apiUrl}/api/chat`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ message: text, session_id: this.sessionId })
        });

        this.hideTyping();

        if (res.status === 429) {
          this.appendMessage("You're sending messages too quickly. Please wait a moment.", 'bot');
        } else if (!res.ok) {
          this.appendMessage("Sorry, I'm having trouble responding right now.", 'bot');
        } else {
          const data = await res.json();
          this.sessionId = data.session_id;
          this.appendMessage(data.reply, 'bot');
        }
      } catch {
        this.hideTyping();
        this.appendMessage("Connection error. Please try again.", 'bot');
      }

      input.disabled = false;
      document.getElementById('cb-send').disabled = false;
      input.focus();
    }
  };

  window.ChatBot = ChatBot;
})();
