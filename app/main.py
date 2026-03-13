from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import asyncio
import time
import json
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from app.routers import chat, admin
from app.middleware import RateLimitMiddleware
from app.config import load_db_config
from app import db as _db

# Load environment variables from .env.local (for development) or .env
env_files = [
    Path(__file__).resolve().parent.parent / ".env.local",
    Path(__file__).resolve().parent.parent / ".env"
]
for env_file in env_files:
    if env_file.exists():
        load_dotenv(env_file)
        break
if not load_dotenv():
    # Fallback to any .env file
    load_dotenv()

app = FastAPI(title="Claude Virtual Assistant API")

@app.on_event("startup")
async def startup_db():
    print(f"[system] Starting Bell — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    cfg = load_db_config()
    if cfg.get("enabled") and cfg.get("host") and cfg.get("name"):
        asyncio.create_task(_connect_db_background(cfg))
    asyncio.create_task(_prewarm_genai())

async def _prewarm_genai():
    """Import and init google-genai in background so first chat request is instant."""
    loop = asyncio.get_event_loop()
    def _import():
        try:
            from app.routers.chat import get_client
            get_client()
            print("[genai] Client pre-warmed successfully")
        except Exception as e:
            print(f"[genai] Pre-warm failed: {e}")
    await loop.run_in_executor(None, _import)

async def _connect_db_background(cfg: dict):
    loop = asyncio.get_event_loop()
    ok = await loop.run_in_executor(None, lambda: _db.connect(cfg))
    if ok:
        print("[db] Connected to PostgreSQL")
    else:
        print("[db] PostgreSQL connection failed — using in-memory sessions")

@app.on_event("shutdown")
async def shutdown_db():
    _db.disconnect()

# CORS - allow your website domain here
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Replace with your website domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting middleware
app.add_middleware(RateLimitMiddleware)

# Static files & templates
BASE_DIR = Path(__file__).resolve().parent.parent
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# Routers
app.include_router(chat.router, prefix="/api")
app.include_router(admin.router, prefix="/admin")

@app.get("/", response_class=HTMLResponse)
async def admin_panel(request: Request):
    return templates.TemplateResponse("admin.html", {"request": request})

@app.get("/test", response_class=HTMLResponse)
async def test_chat(request: Request):
    return templates.TemplateResponse("test.html", {"request": request})

@app.get("/health")
async def health():
    now = datetime.now()
    return {
        "status": "ok",
        "timestamp": time.time(),
        "date": now.strftime("%Y-%m-%d"),
        "datetime": now.strftime("%Y-%m-%d %H:%M:%S")
    }
