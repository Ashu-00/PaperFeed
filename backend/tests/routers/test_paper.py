# backend/tests/routers/test_paper.py
import pytest
from unittest.mock import AsyncMock, patch
from datetime import datetime, timezone
from models import PaperRecord

def mock_record():
    return PaperRecord(
        id="2301.00001", title="T", authors=[], year=2024,
        arxiv_url="u", pdf_url="p", summary="S", summary_source="abstract",
        embedding=[0.1]*768, published_at=datetime.now(timezone.utc),
    )

def test_get_paper_returns_response(client):
    with patch("pool.paper_pool.get_paper", new_callable=AsyncMock, return_value=mock_record()):
        r = client.get("/paper/2301.00001")
    assert r.status_code == 200
    assert r.json()["id"] == "2301.00001"
    assert "embedding" not in r.json()

def test_get_paper_not_found_returns_404(client):
    with patch("pool.paper_pool.get_paper", new_callable=AsyncMock, return_value=None):
        r = client.get("/paper/notexist")
    assert r.status_code == 404
