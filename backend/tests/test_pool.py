# backend/tests/test_pool.py
import pytest
from unittest.mock import AsyncMock, patch
from models import PaperRecord
from datetime import datetime, timezone

def make_record(id="2301.00001"):
    return PaperRecord(
        id=id, title="T", authors=[], year=2024,
        arxiv_url="", pdf_url="", summary="S", summary_source="abstract",
        published_at=datetime.now(timezone.utc),
    )

@pytest.mark.asyncio
async def test_get_papers_returns_empty_before_refresh():
    from pool import PaperPool
    pool = PaperPool()
    assert await pool.get_papers() == []

@pytest.mark.asyncio
async def test_get_paper_by_id():
    from pool import PaperPool
    pool = PaperPool()
    r = make_record("2301.00001")
    pool._papers = [r]
    result = await pool.get_paper("2301.00001")
    assert result is not None
    assert result.id == "2301.00001"

@pytest.mark.asyncio
async def test_get_paper_missing_returns_none():
    from pool import PaperPool
    pool = PaperPool()
    assert await pool.get_paper("nonexistent") is None
