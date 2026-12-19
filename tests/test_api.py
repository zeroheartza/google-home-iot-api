"""API tests with a fake Google Assistant: no command reaches real devices."""
import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app
from app.schemas.common import CommandResult
from app.services.assistant import AssistantError, get_assistant


class FakeAssistant:
    def __init__(self):
        self.sent: list[str] = []
        self.fail = False

    def run(self, command: str) -> CommandResult:
        if self.fail:
            raise AssistantError("boom")
        self.sent.append(command)
        return CommandResult(action=command)


@pytest.fixture
def fake():
    f = FakeAssistant()
    app.dependency_overrides[get_assistant] = lambda: f
    yield f
    app.dependency_overrides.clear()


@pytest.fixture
def client(fake, monkeypatch):
    monkeypatch.setattr(settings, "api_key", None)
    return TestClient(app)


def test_health(client):
    assert client.get("/health").json() == {"ok": True}


@pytest.mark.parametrize(
    "method, path, body, expected",
    [
        ("post", "/lights/bedroom light/on", None, "turn on bedroom light"),
        ("post", "/lights/bedroom light/off", None, "turn off bedroom light"),
        ("post", "/lights/bedroom light/brightness", {"percent": 50}, "set bedroom light brightness to 50 percent"),
        ("post", "/lights/bedroom light/color", {"color": "red"}, "change bedroom light to red"),
        ("get", "/lights/bedroom light/status", None, "is bedroom light on"),
        ("post", "/lights/all-off", None, "turn off all lights"),
        ("post", "/ac/bedroom ac/on", None, "turn on bedroom ac"),
        ("post", "/ac/bedroom ac/off", None, "turn off bedroom ac"),
        ("post", "/ac/bedroom ac/temperature", {"degrees": 25}, "set bedroom ac to 25 degrees"),
        ("post", "/ac/bedroom ac/mode", {"mode": "cool"}, "set bedroom ac to cool mode"),
        ("post", "/ac/bedroom ac/up", None, "increase bedroom ac temperature by 1 degree"),
        ("post", "/ac/bedroom ac/down", None, "decrease bedroom ac temperature by 1 degree"),
        ("get", "/ac/bedroom ac/status", None, "what is bedroom ac set to"),
        ("post", "/command", {"text": "turn on bedroom light"}, "turn on bedroom light"),
    ],
)
def test_commands(client, fake, method, path, body, expected):
    r = client.request(method.upper(), path, json=body)
    assert r.status_code == 200
    assert r.json() == {"ok": True, "action": expected, "reply": None}
    assert fake.sent == [expected]


@pytest.mark.parametrize(
    "path, body",
    [
        ("/lights/x/brightness", {"percent": 500}),
        ("/ac/x/temperature", {"degrees": 10}),
        ("/ac/x/mode", {"mode": "turbo"}),
        ("/command", {"text": ""}),
    ],
)
def test_validation(client, fake, path, body):
    assert client.post(path, json=body).status_code == 422
    assert fake.sent == []


def test_api_key(client, monkeypatch):
    monkeypatch.setattr(settings, "api_key", "secret")
    assert client.get("/health").status_code == 401
    assert client.get("/health", headers={"X-API-Key": "wrong"}).status_code == 401
    assert client.get("/health", headers={"X-API-Key": "secret"}).status_code == 200


def test_assistant_error(client, fake):
    fake.fail = True
    r = client.post("/lights/bedroom light/on")
    assert r.status_code == 502
