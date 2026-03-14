# backend/services/hf_papers.py
import httpx
from datetime import datetime, timedelta, timezone
from typing import TypedDict

HF_API = "https://huggingface.co/api"

class HFData(TypedDict):
    upvotes: int
    hf_url: str

async def fetch_hf_papers_index(days: int = 30) -> dict[str, HFData]:
    """
    Fetch HF Papers for the last `days` days via unofficial HF API.
    Returns dict keyed by arXiv ID. Failures are non-fatal (returns partial/empty).
    Note: hf_models_count and hf_datasets_count are not exposed by the daily_papers
    endpoint and will remain 0. These fields are reserved for a future scraping step.
    """
    index: dict[str, HFData] = {}
    today = datetime.now(timezone.utc).date()
    async with httpx.AsyncClient(timeout=30.0) as client:
        for delta in range(days):
            date_str = (today - timedelta(days=delta)).strftime("%Y-%m-%d")
            try:
                r = await client.get(f"{HF_API}/daily_papers", params={"date": date_str})
                if r.status_code == 404:
                    continue
                r.raise_for_status()
                for item in r.json():
                    paper = item.get("paper", {})
                    arxiv_id = paper.get("id", "")
                    if arxiv_id:
                        index[arxiv_id] = HFData(
                            upvotes=paper.get("upvotes", 0),
                            hf_url=f"https://huggingface.co/papers/{arxiv_id}",
                        )
            except Exception:
                continue  # HF failure is non-fatal
    return index
