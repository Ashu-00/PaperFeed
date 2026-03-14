# backend/tests/services/test_semantic_scholar.py
import pytest
from unittest.mock import AsyncMock, Mock, patch
import httpx
import math
from services.semantic_scholar import fetch_papers_data, fetch_top_papers_for_topic

BATCH_RESPONSE = [
    {
        "tldr": {"text": "Short summary."},
        "embedding": {"vector": [1.0, 0.0] + [0.0] * 766},
        "citationCount": 42,
    },
    None,  # paper not found in S2
]

@pytest.mark.asyncio
async def test_batch_fetch_parses_tldr_and_embedding():
    with patch("services.semantic_scholar.httpx.AsyncClient") as mock_client_class:
        mock_client = AsyncMock()
        mock_response = Mock()
        mock_response.json = Mock(return_value=BATCH_RESPONSE)
        mock_response.raise_for_status = Mock()
        mock_client.post = AsyncMock(return_value=mock_response)
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=None)
        mock_client_class.return_value = mock_client

        result = await fetch_papers_data(["2301.00001", "2301.00002"])
        assert "2301.00001" in result
        assert result["2301.00001"]["tldr"] == "Short summary."
        assert result["2301.00001"]["citation_count"] == 42
        # embedding should be L2-normalized
        emb = result["2301.00001"]["embedding"]
        norm = math.sqrt(sum(v**2 for v in emb))
        assert abs(norm - 1.0) < 1e-5

@pytest.mark.asyncio
async def test_null_paper_excluded():
    with patch("services.semantic_scholar.httpx.AsyncClient") as mock_client_class:
        mock_client = AsyncMock()
        mock_response = Mock()
        mock_response.json = Mock(return_value=BATCH_RESPONSE)
        mock_response.raise_for_status = Mock()
        mock_client.post = AsyncMock(return_value=mock_response)
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=None)
        mock_client_class.return_value = mock_client

        result = await fetch_papers_data(["2301.00001", "2301.00002"])
        assert "2301.00002" not in result

@pytest.mark.asyncio
async def test_missing_embedding_stored_as_none():
    with patch("services.semantic_scholar.httpx.AsyncClient") as mock_client_class:
        mock_client = AsyncMock()
        mock_response = Mock()
        mock_response.json = Mock(return_value=[{"tldr": None, "embedding": None, "citationCount": None}])
        mock_response.raise_for_status = Mock()
        mock_client.post = AsyncMock(return_value=mock_response)
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=None)
        mock_client_class.return_value = mock_client

        result = await fetch_papers_data(["2301.00001"])
        assert result["2301.00001"]["embedding"] is None
