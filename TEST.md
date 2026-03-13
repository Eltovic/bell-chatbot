# Testing Environment Setup

## Quick Start
```bash
# 1. Create virtual environment (if not already created)
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up environment variables
cp .env.example .env
# Edit .env and set ANTHROPIC_API_KEY to your actual key

# 4. Run the server
python -m uvicorn app.main:app --reload

# 5. Access admin panel
# Visit: http://localhost:8000
# Login with: changeme123 (default password)
```

## Testing the API

### Test Chat Endpoint
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, what services do you offer?",
    "session_id": "test-session-123"
  }'
```

### Test Admin Login
```bash
curl -X POST http://localhost:8000/admin/login \
  -H "Content-Type: application/json" \
  -d '{"password": "changeme123"}'
```

### Get Config (with auth)
```bash
curl -X GET http://localhost:8000/admin/config \
  -H "x-admin-password: changeme123"
```

### Get Public Config
```bash
curl http://localhost:8000/api/config/public
```

### Get Stats (with auth)
```bash
curl -X GET http://localhost:8000/admin/stats \
  -H "x-admin-password: changeme123"
```

## Environment Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `ANTHROPIC_API_KEY` | API key for Claude API | (required) |
| `HOST` | Server host | 0.0.0.0 |
| `PORT` | Server port | 8000 |
| `DEBUG` | Debug mode | false |

## Default Admin Credentials
- **Password**: `changeme123`
- **Location**: Stored in `config.json`

⚠️ **Change this in production!**

## File Structure
```
.
├── .env                  # Local environment variables (git ignored)
├── .env.example          # Template for environment setup
├── .env.test             # Test environment reference
├── config.json           # Bot configuration (auto-created)
├── app/
│   ├── main.py          # FastAPI server entry point
│   ├── config.py        # Configuration management
│   ├── routers/
│   │   ├── chat.py      # Chat API endpoints
│   │   └── admin.py     # Admin API endpoints
│   └── sessions.py      # Session/conversation memory
├── templates/
│   ├── admin.html       # Admin panel UI
│   └── test.html        # Chat widget test page
└── static/
    └── js/widget.js     # Embeddable chat widget
```

## Troubleshooting

### "Connection error. Is the server running?"
- Ensure uvicorn is running on port 8000
- Check firewall settings

### "Invalid password"
- Verify you're using the correct password from `config.json`
- Default is `changeme123`

### "ANTHROPIC_API_KEY not found"
- Set the environment variable: `export ANTHROPIC_API_KEY=sk-...`
- Or add it to `.env` file and restart server

### Module not found errors
- Run `pip install -r requirements.txt` to ensure all dependencies are installed
