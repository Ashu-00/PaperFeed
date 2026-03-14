# backend/services/arxiv.py
import httpx
import feedparser
from datetime import datetime, timezone

ARXIV_API = "http://export.arxiv.org/api/query"
ML_QUERY = "cat:cs.LG OR cat:cs.AI OR cat:stat.ML OR cat:cs.CV OR cat:cs.CL"

async def fetch_recent_papers(max_results: int = 500) -> list[dict]:
    params = {
        "search_query": ML_QUERY,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "start": 0,
        "max_results": max_results,
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.get(ARXIV_API, params=params)
        r.raise_for_status()  # raises HTTPStatusError if 4xx or 5xx
    feed = feedparser.parse(r.text)
    papers = []
    for entry in feed.entries:
        raw_id = entry.id.split("/abs/")[-1]
        arxiv_id = raw_id.split("v")[0]
        published = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
        pdf_url = next(
            (lk.href for lk in entry.links if lk.get("type") == "application/pdf"),
            f"https://arxiv.org/pdf/{arxiv_id}",
        )
        papers.append({
            "id": arxiv_id,
            "title": entry.title.replace("\n", " ").strip(),
            "authors": [a.name for a in getattr(entry, "authors", [])],
            "abstract": entry.summary.replace("\n", " ").strip(),
            "arxiv_url": f"https://arxiv.org/abs/{arxiv_id}",
            "pdf_url": pdf_url,
            "tags": [t.term for t in getattr(entry, "tags", [])],
            "published_at": published,
            "year": published.year,
        })
    return papers
