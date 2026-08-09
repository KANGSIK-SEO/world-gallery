"""API-level tests. Network-dependent adapters are monkeypatched out so the
suite is fast, deterministic, and doesn't depend on any museum's uptime.
"""
import pytest
from fastapi.testclient import TestClient

from backend import main
from backend.adapters.base import Adapter, Artwork


class _FakeAdapter(Adapter):
    key = "fake"
    label = "Fake Museum"
    label_ko = "가짜 미술관"
    needs_key = False
    homepage = "https://example.org"

    async def search(self, query, limit=8):
        return [
            Artwork(
                source="fake",
                source_id="1",
                title=f"Result for {query}",
                artist="Test Artist",
                image_url="https://images.metmuseum.org/fake.jpg",
                source_url="https://example.org/1",
            )
        ]


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setattr(main, "REGISTRY", [_FakeAdapter()])
    main.search_cache._store.clear()
    return TestClient(main.app)


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_sources_lists_adapters(client):
    r = client.get("/api/sources")
    assert r.status_code == 200
    keys = [s["key"] for s in r.json()]
    assert keys == ["fake"]


def test_search_returns_normalized_results(client):
    r = client.get("/api/search", params={"q": "monet"})
    assert r.status_code == 200
    data = r.json()
    assert data["count"] == 1
    assert data["results"][0]["title"] == "Result for monet"
    # a known image host must come back proxied, not as a raw external URL
    assert data["results"][0]["image_url"].startswith("/api/img?u=")


def test_search_rejects_empty_query(client):
    r = client.get("/api/search", params={"q": ""})
    assert r.status_code == 422


def test_search_caps_limit(client):
    r = client.get("/api/search", params={"q": "monet", "limit": 999})
    assert r.status_code == 422


def test_search_translates_korean_artist_name(client):
    r = client.get("/api/search", params={"q": "고흐"})
    assert r.status_code == 200
    assert r.json()["translated_query"] == "van gogh"


def test_ask_returns_faq_answer(client):
    r = client.post("/api/ask", json={"question": "메트로폴리탄 입장료", "lang": "ko"})
    assert r.status_code == 200
    assert r.json()["matched"] is True


def test_ask_rejects_empty_question(client):
    r = client.post("/api/ask", json={"question": "", "lang": "ko"})
    assert r.status_code == 422


def test_ask_falls_back_to_ko_for_unsupported_lang(client):
    r = client.post("/api/ask", json={"question": "Met hours", "lang": "fr"})
    assert r.status_code == 200  # doesn't error, just treats unknown lang as ko


def test_img_proxy_rejects_disallowed_host(client):
    r = client.get("/api/img", params={"u": "https://evil.example.com/x.jpg"})
    assert r.status_code == 400
