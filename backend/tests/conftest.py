# backend/tests/conftest.py
import pytest
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient

@pytest.fixture
def client():
    with patch("pool.paper_pool.start", new_callable=AsyncMock), \
         patch("pool.paper_pool.stop", new_callable=AsyncMock):
        from main import app
        with TestClient(app) as c:
            yield c
