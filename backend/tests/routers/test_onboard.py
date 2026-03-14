# backend/tests/routers/test_onboard.py
import pytest
from unittest.mock import AsyncMock, patch

def test_onboard_returns_profile_vector(client):
    mock_embeddings = [[float(i)] * 768 for i in range(3)]
    with patch("routers.onboard.fetch_top_papers_for_topic",
               new_callable=AsyncMock, return_value=mock_embeddings[:1]):
        r = client.post("/onboard", json={"topics": ["nlp"]})
    assert r.status_code == 200
    data = r.json()
    assert data["profile_vector"] is not None
    assert len(data["profile_vector"]) == 768

def test_onboard_returns_null_when_no_embeddings(client):
    with patch("routers.onboard.fetch_top_papers_for_topic",
               new_callable=AsyncMock, return_value=[]):
        r = client.post("/onboard", json={"topics": ["nlp"]})
    assert r.status_code == 200
    assert r.json()["profile_vector"] is None
