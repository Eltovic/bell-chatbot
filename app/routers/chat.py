from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel
from typing import List, Optional
import os
import asyncio
import httpx
from datetime import datetime
from app.config import load_config
from app.sessions import get_session, save_session, create_session_id

router = APIRouter()

_client = None

def get_client():
    """Return a cached Gemini client (lazy import on first call)."""
    global _client
    if _client is None:
        from google import genai
        cfg = load_config()
        api_key = cfg.get("api_key") or os.environ.get("GEMINI_API_KEY", "")
        _client = genai.Client(api_key=api_key)
    return _client

def _reset_client():
    """Reset cached client when provider/key changes."""
    global _client
    _client = None

def _call_gemini(config: dict, history: list, message: str) -> str:
    from google.genai import types
    gemini_history = [
        types.Content(
            role="user" if msg["role"] == "user" else "model",
            parts=[types.Part(text=msg["content"])]
        )
        for msg in history[:-1]
    ]
    return get_client().chats.create(
        model=config["model"],
        config=types.GenerateContentConfig(
            system_instruction=config["system_prompt"],
            max_output_tokens=config["max_tokens"],
        ),
        history=gemini_history,
    ).send_message(message).text

def _call_anthropic(config: dict, history: list, message: str) -> str:
    messages = [{"role": m["role"], "content": m["content"]} for m in history[:-1]]
    messages.append({"role": "user", "content": message})
    resp = httpx.post(
        f"{config['host'].rstrip('/')}/v1/messages",
        headers={"x-api-key": config["api_key"], "anthropic-version": "2023-06-01", "Content-Type": "application/json"},
        json={"model": config["model"], "system": config["system_prompt"], "messages": messages, "max_tokens": config["max_tokens"]},
        timeout=60
    )
    resp.raise_for_status()
    return resp.json()["content"][0]["text"]

def _call_openai_compatible(config: dict, history: list, message: str) -> str:
    messages = [{"role": "system", "content": config["system_prompt"]}]
    messages += [{"role": m["role"], "content": m["content"]} for m in history[:-1]]
    messages.append({"role": "user", "content": message})
    resp = httpx.post(
        f"{config['host'].rstrip('/')}/v1/chat/completions",
        headers={"Authorization": f"Bearer {config['api_key']}", "Content-Type": "application/json"},
        json={"model": config["model"], "messages": messages, "max_tokens": config["max_tokens"]},
        timeout=60
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"]

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    reply: str
    session_id: str
    bot_name: str

@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    config = load_config()

    # Session management
    session_id = request.session_id or create_session_id()
    history = get_session(session_id)

    # Add user message
    history.append({"role": "user", "content": request.message})

    # Trim history to max allowed
    max_history = config.get("max_history", 20)
    if len(history) > max_history:
        history = history[-max_history:]

    # Inject current date so the assistant always knows today's date
    today = datetime.now().strftime("%A, %d %B %Y")
    config["system_prompt"] = f"Today's date is {today}.\n\n{config['system_prompt']}"

    provider = config.get("provider", "google")

    try:
        loop = asyncio.get_event_loop()
        if provider == "anthropic":
            reply = await loop.run_in_executor(None, lambda: _call_anthropic(config, history, request.message))
        elif provider in ("openai", "xai"):
            reply = await loop.run_in_executor(None, lambda: _call_openai_compatible(config, history, request.message))
        else:
            reply = await loop.run_in_executor(None, lambda: _call_gemini(config, history, request.message))

        # Add assistant reply to history and save
        history.append({"role": "assistant", "content": reply})
        save_session(session_id, history)

        return ChatResponse(
            reply=reply,
            session_id=session_id,
            bot_name=config["bot_name"]
        )

    except Exception as e:
        print(f"API Error: {str(e)}")
        raise HTTPException(status_code=502, detail=f"AI service error: {str(e)}")

@router.get("/config/public")
async def public_config():
    """Returns safe public config for the chat widget"""
    config = load_config()
    return {
        "bot_name": config["bot_name"],
        "welcome_message": config["welcome_message"]
    }

@router.delete("/session/{session_id}")
async def clear_session(session_id: str):
    """Clear conversation history for a session"""
    save_session(session_id, [])
    return {"message": "Session cleared"}
