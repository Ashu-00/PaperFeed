# backend/tests/services/test_hf_papers.py
import pytest
from unittest.mock import AsyncMock, Mock, patch
import httpx
from services.hf_papers import fetch_hf_papers_index

SAMPLE = [{"paper": {"id": "2301.00001", "upvotes": 42}, "publishedAt": "2023-01-01T00:00:00Z"}]

@pytest.mark.asyncio
async def test_parses_upvotes():
    with patch("services.hf_papers.httpx.AsyncClient") as mock_client_class:
        mock_client = AsyncMock()
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json = Mock(return_value=SAMPLE)
        mock_response.raise_for_status = Mock()
        mock_client.get = AsyncMock(return_value=mock_response)
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=None)
        mock_client_class.return_value = mock_client

        idx = await fetch_hf_papers_index(days=1)
        assert idx["2301.00001"]["upvotes"] == 42
        assert idx["2301.00001"]["hf_url"] == "https://huggingface.co/papers/2301.00001"

@pytest.mark.asyncio
async def test_handles_api_failure_gracefully():
    with patch("services.hf_papers.httpx.AsyncClient") as mock_client_class:
        mock_client = AsyncMock()
        mock_response = Mock()
        mock_response.status_code = 503
        mock_response.raise_for_status = Mock(side_effect=httpx.HTTPStatusError("503", request=AsyncMock(), response=AsyncMock()))
        mock_client.get = AsyncMock(return_value=mock_response)
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=None)
        mock_client_class.return_value = mock_client

        idx = await fetch_hf_papers_index(days=1)
        assert idx == {}
