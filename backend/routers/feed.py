# backend/routers/feed.py
from fastapi import APIRouter
from models import FeedRequest, FeedResponse
from pool import paper_pool
from services.recommender import rank_papers, apply_signal

router = APIRouter()

@router.post("/feed", response_model=FeedResponse)
async def feed(req: FeedRequest):
    papers = await paper_pool.get_papers()
    seen = set(req.seen_ids)
    profile = req.profile_vector

    # Apply pending signals to update profile
    if profile is not None and req.pending_signals:
        for sig in req.pending_signals:
            record = await paper_pool.get_paper(sig.paper_id)
            if record and record.embedding:
                profile = apply_signal(profile, record.embedding, sig.signal_type)

    ranked = rank_papers(profile, papers, seen)
    return FeedResponse(papers=ranked, profile_vector=profile)
