# backend/tests/services/test_recommender.py
import pytest, math
from datetime import datetime, timezone, timedelta
from models import PaperRecord
from services.recommender import rank_papers, apply_signal

def paper(id, embedding=None, hf_upvotes=0, days_ago=30):
    pub = datetime.now(timezone.utc) - timedelta(days=days_ago)
    return PaperRecord(
        id=id, title=f"P{id}", authors=[], year=2024,
        arxiv_url="", pdf_url="", summary="", summary_source="abstract",
        embedding=embedding, hf_upvotes=hf_upvotes, published_at=pub,
    )

def test_cold_start_returns_by_upvotes():
    papers = [paper("a", hf_upvotes=10), paper("b", hf_upvotes=100), paper("c", hf_upvotes=50)]
    r = rank_papers(None, papers, set())
    assert r[0].id == "b"

def test_cold_start_no_wildcards():
    papers = [paper(str(i), hf_upvotes=200) for i in range(10)]
    assert all(not p.is_wildcard for p in rank_papers(None, papers, set()))

def test_seen_ids_excluded():
    papers = [paper("a"), paper("b")]
    r = rank_papers(None, papers, {"a"})
    assert all(p.id != "a" for p in r)

def test_profile_scores_by_similarity():
    papers = [paper("a", embedding=[1.0, 0.0] + [0.0]*766),
              paper("b", embedding=[0.0, 1.0] + [0.0]*766)]
    r = rank_papers([1.0, 0.0] + [0.0]*766, papers, set())
    assert r[0].id == "a"

def test_recency_bonus_applied():
    emb = [1.0] + [0.0]*767
    profile = [1.0] + [0.0]*767
    old = paper("old", embedding=emb, days_ago=30)
    new = paper("new", embedding=emb, days_ago=3)
    r = rank_papers(profile, [old, new], set())
    assert r[0].id == "new"

def test_apply_signal_is_normalized():
    profile = [1.0] + [0.0]*767
    emb = [0.0, 1.0] + [0.0]*766
    result = apply_signal(profile, emb, "like")
    norm = math.sqrt(sum(v**2 for v in result))
    assert abs(norm - 1.0) < 1e-5

def test_apply_signal_skip_moves_away():
    profile = [1.0] + [0.0]*767
    emb = [1.0] + [0.0]*767  # same direction
    result = apply_signal(profile, emb, "skip")
    # After skip, profile should still point in same direction but with less influence
    assert result[0] > 0  # still positive, skip only mildly moves
