# backend/tests/test_models.py
import pytest
from pydantic import ValidationError
from models import FeedRequest, PaperResponse

def test_feed_request_rejects_wrong_dimension():
    with pytest.raises(ValidationError, match="768"):
        FeedRequest(profile_vector=[0.1, 0.2])

def test_feed_request_accepts_768_floats():
    req = FeedRequest(profile_vector=[0.0] * 768)
    assert len(req.profile_vector) == 768

def test_feed_request_accepts_null_profile():
    req = FeedRequest()
    assert req.profile_vector is None

def test_feed_request_truncates_seen_ids_to_200():
    req = FeedRequest(seen_ids=[str(i) for i in range(300)])
    assert len(req.seen_ids) == 200

def test_paper_response_has_no_embedding_field():
    assert "embedding" not in PaperResponse.model_fields
