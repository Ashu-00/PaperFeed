# backend/tests/services/test_arxiv.py
import pytest
from unittest.mock import AsyncMock, Mock, patch
import httpx
from services.arxiv import fetch_recent_papers

SAMPLE_ATOM = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/2301.00001v2</id>
    <title>Test Paper</title>
    <author><name>Alice</name></author>
    <summary>Abstract text.</summary>
    <published>2023-01-01T00:00:00Z</published>
    <category term="cs.LG" scheme="http://arxiv.org/schemas/atom"/>
    <link href="https://arxiv.org/pdf/2301.00001" rel="related" type="application/pdf"/>
  </entry>
</feed>"""

@pytest.mark.asyncio
async def test_parses_entry():
    with patch("services.arxiv.httpx.AsyncClient") as mock_client_class:
        mock_client = AsyncMock()
        mock_response = Mock()
        mock_response.text = SAMPLE_ATOM
        mock_response.raise_for_status = Mock()
        mock_client.get = AsyncMock(return_value=mock_response)
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=None)
        mock_client_class.return_value = mock_client

        papers = await fetch_recent_papers(max_results=1)
        assert len(papers) == 1
        p = papers[0]
        assert p["id"] == "2301.00001"  # version stripped
        assert p["title"] == "Test Paper"
        assert p["authors"] == ["Alice"]
        assert "cs.LG" in p["tags"]
        assert p["year"] == 2023

@pytest.mark.asyncio
async def test_raises_on_http_error():
    with patch("services.arxiv.httpx.AsyncClient") as mock_client_class:
        mock_client = AsyncMock()
        error = httpx.HTTPStatusError("503", request=AsyncMock(), response=AsyncMock())
        mock_client.get = AsyncMock(side_effect=error)
        mock_client.__aenter__ = AsyncMock(return_value=mock_client)
        mock_client.__aexit__ = AsyncMock(return_value=None)
        mock_client_class.return_value = mock_client

        with pytest.raises(httpx.HTTPStatusError):
            await fetch_recent_papers()
