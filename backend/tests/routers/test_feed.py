# backend/tests/routers/test_feed.py
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime, timezone
from models import PaperRecord, PaperResponse

def mock_paper(id="2301.00001"):
    return PaperRecord(
        id=id, title="T", authors=[], year=2024,
        arxiv_url="", pdf_url="", summary="S", summary_source="abstract",
        embedding=[0.1]*768, hf_upvotes=10, published_at=datetime.now(timezone.utc),
    )

def test_feed_returns_papers(client):
    with patch("pool.paper_pool.get_papers", new_callable=AsyncMock,
               return_value=[mock_paper()]):
        r = client.post("/feed", json={"profile_vector": None, "seen_ids": []})
    assert r.status_code == 200
    data = r.json()
    assert "papers" in data
    assert isinstance(data["papers"], list)

def test_feed_rejects_wrong_dimension(client):
    r = client.post("/feed", json={"profile_vector": [0.1, 0.2], "seen_ids": []})
    assert r.status_code == 422

def test_feed_applies_pending_signals_and_returns_profile(client):
    emb = [0.0, 1.0] + [0.0]*766
    p = mock_paper()
    p.embedding = emb
    with patch("pool.paper_pool.get_papers", new_callable=AsyncMock, return_value=[p]), \
         patch("pool.paper_pool.get_paper", new_callable=AsyncMock, return_value=p):
        r = client.post("/feed", json={
            "profile_vector": [1.0] + [0.0]*767,
            "seen_ids": [],
            "pending_signals": [{"paper_id": "2301.00001", "signal_type": "like"}],
        })
    assert r.status_code == 200
    data = r.json()
    assert data["profile_vector"] is not None
    assert len(data["profile_vector"]) == 768
