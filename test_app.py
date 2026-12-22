import json

import httpx
import pytest
from fastapi.testclient import TestClient

from app import app, get_llm

client = TestClient(app)
GOOD = json.dumps({"summary": "Charged twice.", "category": "billing",
                   "priority": "high", "action_items": ["Refund duplicate"]})
BODY = {"ticket_id": "T-1", "text": "I was charged twice."}


def use_llm(*replies):
    """Fake LLM that returns (or raises) each reply in turn."""
    queue = list(replies)

    def fake(messages):
        item = queue.pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    app.dependency_overrides[get_llm] = lambda: fake


@pytest.fixture(autouse=True)
def reset():
    yield
    app.dependency_overrides.clear()


def test_happy_path_with_code_fences():
    use_llm(f"```json\n{GOOD}\n```")
    data = client.post("/summarize-ticket", json=BODY).json()
    assert data["source"] == "llm" and data["category"] == "billing"


# Edge case 1: bad input is rejected before any LLM call
@pytest.mark.parametrize("body", [
    {"ticket_id": "T-1", "text": "   "},
    {"ticket_id": "T-1", "text": "x" * 8001},
    {"text": "missing id"},
    {**BODY, "extra": 1},
])
def test_invalid_input_returns_422(body):
    use_llm()
    assert client.post("/summarize-ticket", json=body).status_code == 422


# Edge case 2: invalid JSON or wrong schema, repaired on retry or falls back
def test_retry_recovers():
    use_llm("Sure! Here is the summary.", GOOD)
    assert client.post("/summarize-ticket", json=BODY).json()["source"] == "llm"


def test_invalid_twice_uses_fallback():
    use_llm("not json", '{"summary": "x", "priority": "URGENT"}')
    res = client.post("/summarize-ticket", json=BODY)
    assert res.status_code == 200
    assert res.json()["source"] == "fallback" and res.json()["needs_review"]


# Edge case 3: LLM provider is down or slow
def test_timeout_uses_fallback():
    use_llm(httpx.ReadTimeout("slow"), httpx.ConnectError("down"))
    res = client.post("/summarize-ticket", json=BODY)
    assert res.status_code == 200 and res.json()["source"] == "fallback"
