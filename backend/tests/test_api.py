from fastapi.testclient import TestClient
from app.main import app, BACKEND_KEY

c = TestClient(app)
H = {"x-backend-key": BACKEND_KEY}

def test_health():
    assert c.get("/health").status_code == 200

def test_rejects_direct_access():
    assert c.post("/v1/chat", json={"prompt": "hi"}).status_code == 401

def test_mock_and_custom():
    for p in ("mock", "custom"):
        assert c.post("/v1/chat", json={"prompt": "great", "provider": p}, headers=H).status_code == 200

def test_bad_provider():
    assert c.post("/v1/chat", json={"prompt": "hi", "provider": "x"}, headers=H).status_code == 400
