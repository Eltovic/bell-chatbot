import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.config import load_config

client = TestClient(app)

def test_admin_login_success():
    config = load_config()
    password = config.get("admin_password", "changeme123")
    
    response = client.post("/admin/login", json={"password": password})
    assert response.status_code == 200
    assert response.json()["success"] is True

def test_admin_login_failure():
    response = client.post("/admin/login", json={"password": "wrongpassword"})
    assert response.status_code == 401
    
def test_get_config_with_auth():
    config = load_config()
    password = config.get("admin_password", "changeme123")
    
    response = client.get(
        "/admin/config",
        headers={"x-admin-password": password}
    )
    assert response.status_code == 200
    data = response.json()
    assert "system_prompt" in data
    assert "bot_name" in data
    assert "admin_password" not in data  # Should be hidden

def test_get_config_without_auth():
    response = client.get("/admin/config")
    assert response.status_code == 401

def test_get_config_with_wrong_password():
    response = client.get(
        "/admin/config",
        headers={"x-admin-password": "wrongpassword"}
    )
    assert response.status_code == 401

def test_get_stats_with_auth():
    config = load_config()
    password = config.get("admin_password", "changeme123")
    
    response = client.get(
        "/admin/stats",
        headers={"x-admin-password": password}
    )
    assert response.status_code == 200
    data = response.json()
    assert "active_sessions" in data
    assert "total_messages" in data
