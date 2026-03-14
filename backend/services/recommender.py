# backend/services/recommender.py
from datetime import datetime, timezone
import numpy as np
from models import PaperRecord, PaperResponse

SIGNAL_WEIGHTS = {
    "like":  {"decay": 0.8,  "signal": 0.2},
    "save":  {"decay": 0.8,  "signal": 0.2},
    "dwell": {"decay": 0.9,  "signal": 0.1},
    "skip":  {"decay": 0.95, "signal": -0.05},
}
RECENCY_BONUS = 0.1
RECENCY_DAYS = 7
WILDCARD_UPVOTES = 50
WILDCARD_POSITIONS = {5, 10, 15, 20}
FEED_SIZE = 20

def apply_signal(profile: list[float], embedding: list[float], signal_type: str) -> list[float]:
    w = SIGNAL_WEIGHTS.get(signal_type)
    if w is None:
        return profile
    p = np.array(profile, dtype=np.float32)
    e = np.array(embedding, dtype=np.float32)
    updated = p * w["decay"] + e * w["signal"]
    norm = np.linalg.norm(updated)
    return profile if norm == 0 else (updated / norm).tolist()

def rank_papers(
    profile: list[float] | None,
    papers: list[PaperRecord],
    seen_ids: set[str],
) -> list[PaperResponse]:
    candidates = [p for p in papers if p.id not in seen_ids]

    if profile is None:
        candidates.sort(key=lambda p: p.hf_upvotes, reverse=True)
        return [p.to_response() for p in candidates[:FEED_SIZE]]

    prof = np.array(profile, dtype=np.float32)
    now = datetime.now(timezone.utc)
    scored: list[tuple[float, PaperRecord]] = []
    unembedded: list[PaperRecord] = []

    for p in candidates:
        if p.embedding is not None:
            emb = np.array(p.embedding, dtype=np.float32)
            score = float(np.dot(prof, emb))
            pub = p.published_at if p.published_at.tzinfo else p.published_at.replace(tzinfo=timezone.utc)
            if (now - pub).days <= RECENCY_DAYS:
                score += RECENCY_BONUS
            scored.append((score, p))
        else:
            unembedded.append(p)

    scored.sort(key=lambda x: x[0], reverse=True)

    # Wildcard pool: high-upvote papers outside top-25% similarity quartile
    wildcard_pool: list[PaperRecord] = []
    if scored:
        q75 = float(np.percentile([s for s, _ in scored], 75))
        wildcard_pool = [
            p for s, p in scored if s < q75 and p.hf_upvotes > WILDCARD_UPVOTES
        ] + [p for p in unembedded if p.hf_upvotes > WILDCARD_UPVOTES]

    # Exclude wildcard candidates from main/fallback iterators to prevent duplicates
    wildcard_ids = {p.id for p in wildcard_pool}
    wc_iter = iter(wildcard_pool)
    main_iter = iter(p for _, p in scored if p.id not in wildcard_ids)
    fallback_iter = iter(p for p in unembedded if p.id not in wildcard_ids)

    results: list[PaperResponse] = []
    for pos in range(1, FEED_SIZE + 1):
        if pos in WILDCARD_POSITIONS:
            wc = next(wc_iter, None)
            if wc is not None:
                results.append(wc.to_response(is_wildcard=True))
                continue
        p = next(main_iter, None) or next(fallback_iter, None)
        if p is None:
            break
        results.append(p.to_response())

    return results
