# Bell — AI Chatbot Platform

A production-ready AI chatbot built with FastAPI and Google Gemini. Includes an embeddable JavaScript widget, admin panel, PostgreSQL session storage, and full VPS deployment support.

**Live demo:** [https://app.eastwaresolutions.com/test](https://app.eastwaresolutions.com/test)

---

## Features

- **Multi-provider AI** — Google Gemini, Anthropic Claude, or any OpenAI-compatible API
- **Embeddable widget** — drop a `<script>` tag into any website
- **Admin panel** — configure bot name, system prompt, model, and more from the browser
- **Persistent sessions** — PostgreSQL backend with in-memory fallback
- **Date-aware** — current date is injected into every request so the bot always knows today's date
- **Markdown rendering** — bot replies render bold, lists, code blocks in the widget
- **Rate limiting** — built-in middleware (20 req/IP/60s by default)
- **HTTPS ready** — Nginx + Let's Encrypt support included

---

## Quick Start

### 1. Clone & install

```bash
git clone https://github.com/Eltovic/bell-chatbot.git
cd bell-chatbot
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env.local
# Edit .env.local and add your API key:
# GEMINI_API_KEY=your-key-here
```

### 3. Run

```bash
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --loop asyncio
```

Open [http://localhost:8000](http://localhost:8000) for the admin panel.
Open [http://localhost:8000/test](http://localhost:8000/test) to test the chat.

> **Note:** Use `--loop asyncio` (not the default uvloop) to avoid import hangs.

---

## Embed on Your Website

Paste this into your website's HTML before `</body>`:

```html
<!-- Bell Chatbot Widget -->
<div id="chatbot-widget"></div>
<script src="https://app.eastwaresolutions.com/static/js/widget.js"></script>
<script>
  ChatBot.init({
    apiUrl: 'https://app.eastwaresolutions.com',
    position: 'bottom-right'
  });
</script>
```

Or self-host and replace the URL with your own server. The embed snippet is always available in the admin panel under **Webhook & Integration**.

---

## API Reference

### `POST /api/chat`
Send a message and get a reply.

```json
// Request
{ "message": "Hello", "session_id": "optional-existing-session-id" }

// Response
{ "reply": "Hi! How can I help?", "session_id": "20260313-uuid", "bot_name": "Bell" }
```

Store and re-send `session_id` on each message to maintain conversation history.

### `GET /api/config/public`
Returns public bot config — no auth required.
```json
{ "bot_name": "Bell", "welcome_message": "Hello! How can I help you today?" }
```

### `DELETE /api/session/{session_id}`
Clears conversation history for a session.

### `GET /admin/config` · `POST /admin/config`
Get or update bot configuration. Requires `x-admin-password` header.

---

## VPS Deployment

### Systemd service

```bash
# Copy and edit the service file
sudo cp chatbot.service /etc/systemd/system/bell.service
sudo nano /etc/systemd/system/bell.service   # set WorkingDirectory and API key

sudo systemctl daemon-reload
sudo systemctl enable bell
sudo systemctl start bell
sudo systemctl status bell
```

### Nginx reverse proxy

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

### HTTPS with Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your-domain.com
```

### Push updates from Mac to VPS

```bash
tar -czf /tmp/bell_update.tar.gz app/ templates/ static/
scp /tmp/bell_update.tar.gz root@YOUR_VPS_IP:/tmp/
ssh root@YOUR_VPS_IP "cd /opt/bell && tar -xzf /tmp/bell_update.tar.gz && systemctl restart bell"
```

---

## Project Structure

```
bell-chatbot/
├── app/
│   ├── main.py           # FastAPI app, startup, health endpoint
│   ├── config.py         # Config loader/saver (config.json)
│   ├── db.py             # PostgreSQL CRUD
│   ├── sessions.py       # Session management (DB + in-memory fallback)
│   ├── middleware.py      # Rate limiting
│   └── routers/
│       ├── chat.py       # POST /api/chat, GET /api/config/public
│       └── admin.py      # Admin API (auth required)
├── static/js/widget.js   # Embeddable chat widget
├── templates/
│   ├── admin.html        # Admin panel UI
│   └── test.html         # Chat test page
├── chatbot.service       # Systemd unit file
├── docker-compose.yml    # Docker setup
├── requirements.txt
└── .env.example          # Environment variable template
```

---

## Configuration

All settings are managed from the admin panel and stored in `config.json` (excluded from git).

| Setting | Default | Description |
|---|---|---|
| `bot_name` | `Assistant` | Display name shown in the widget |
| `welcome_message` | `Hello! How can I help you today?` | First message shown to users |
| `system_prompt` | — | Instructions that define the bot's behaviour |
| `model` | `gemini-2.5-flash` | AI model to use |
| `provider` | `google` | `google`, `anthropic`, or `openai` |
| `max_history` | `20` | Messages kept per session |
| `max_tokens` | `1024` | Max length of each reply |
| `server_url` | — | Public URL used in embed snippets |

---

## Security Checklist

- [ ] Change admin password immediately (Settings tab in admin panel)
- [ ] Replace `allow_origins=["*"]` in `app/main.py` with your website domain
- [ ] Store API key in environment variable, not in code
- [ ] Set up HTTPS with Let's Encrypt
- [ ] Consider restricting `/admin/*` routes by IP in Nginx

---

## Requirements

- Python 3.11+
- Google Gemini API key (or Anthropic / OpenAI-compatible)
- PostgreSQL (optional — falls back to in-memory sessions)

---

## License

MIT
