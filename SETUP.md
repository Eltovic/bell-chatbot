# Claude Virtual Assistant - VPS Deployment Guide

## Project Structure
```
chatbot/
├── app/
│   ├── main.py          # FastAPI app entry point
│   ├── middleware.py     # Rate limiting
│   ├── config.py        # Config manager
│   ├── sessions.py      # Conversation memory
│   └── routers/
│       ├── chat.py      # /api/chat webhook
│       └── admin.py     # Admin API
├── static/js/widget.js  # Embeddable chat widget
├── templates/admin.html # Admin UI
├── config.json          # Bot settings (auto-created)
├── requirements.txt
└── chatbot.service      # Systemd service
```

---

## Step 1 — Upload to VPS

```bash
# On your local machine
scp -r ./chatbot ubuntu@YOUR_VPS_IP:/opt/chatbot
```

Or use git:
```bash
git clone your-repo /opt/chatbot
```

---

## Step 2 — Install Dependencies

```bash
cd /opt/chatbot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Step 3 — Set API Key

```bash
export ANTHROPIC_API_KEY=sk-ant-...
# Or add it permanently to /etc/environment
echo 'ANTHROPIC_API_KEY=sk-ant-...' | sudo tee -a /etc/environment
```

---

## Step 4 — Run the Server

**Development:**
```bash
cd /opt/chatbot
source venv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**Production (systemd):**
```bash
# Edit the service file first
nano chatbot.service   # Update User, WorkingDirectory, API key

sudo cp chatbot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable chatbot
sudo systemctl start chatbot
sudo systemctl status chatbot
```

---

## Step 5 — Open Firewall Port

```bash
sudo ufw allow 8000
# Or use Nginx reverse proxy on port 80/443 (recommended)
```

**Nginx config (optional, for HTTPS):**
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## Step 6 — Admin Panel

Open in browser: `http://YOUR_VPS_IP:8000`

- **Username:** `admin`
- **Password:** `changeme123`  ← **Change this immediately in Settings!**

From the admin panel you can:
- Write/edit bot instructions (system prompt)
- Set the bot name and welcome message
- View active sessions and message stats
- Copy the embed snippet for your website

---

## Step 7 — Embed on Your Website

Paste into your website's HTML before `</body>`:

```html
<div id="chatbot-widget"></div>
<script src="http://YOUR_VPS_IP:8000/static/js/widget.js"></script>
<script>
  ChatBot.init({
    apiUrl: 'http://YOUR_VPS_IP:8000',
    position: 'bottom-right'   // or 'bottom-left'
  });
</script>
```

---

## API Reference

### POST /api/chat
Send a message and get a reply.

```json
Request:  { "message": "Hello", "session_id": "optional-uuid" }
Response: { "reply": "Hi! ...", "session_id": "uuid", "bot_name": "Assistant" }
```

### GET /api/config/public
Returns bot name and welcome message (no auth required).

### DELETE /api/session/{session_id}
Clears conversation history for a session.

### GET/POST /admin/config *(requires Basic Auth)*
Get or update bot configuration.

---

## Rate Limiting

Default: **20 requests per IP per 60 seconds**.

To change, edit `app/middleware.py`:
```python
app.add_middleware(RateLimitMiddleware, max_requests=20, window_seconds=60)
```

---

## Security Checklist

- [ ] Change admin password (Settings tab)
- [ ] Replace `allow_origins=["*"]` in `main.py` with your website domain
- [ ] Set up HTTPS with Let's Encrypt / Nginx
- [ ] Store `ANTHROPIC_API_KEY` in environment, not in code
- [ ] Consider IP allowlisting for `/admin/*` routes
