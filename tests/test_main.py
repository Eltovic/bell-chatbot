import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert "timestamp" in response.json()

def test_admin_panel():
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]

def test_test_page():
    response = client.get("/test")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]

def test_public_config():
    response = client.get("/api/config/public")
    assert response.status_code == 200
    data = response.json()
    assert "bot_name" in data
    assert "welcome_message" in data
