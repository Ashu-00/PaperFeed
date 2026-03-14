# backend/services/semantic_scholar.py
import os
import httpx
import numpy as np
from typing import TypedDict

S2_API = "https://api.semanticscholar.org/graph/v1"
EMBEDDING_DIM = 768

TOPIC_QUERIES = {
    "nlp": "natural language processing transformers BERT GPT language models",
    "vision": "computer vision image recognition convolutional neural networks",
    "rl": "reinforcement learning policy gradient reward deep RL",
    "generative": "generative adversarial diffusion model image generation",
    "robotics": "robot learning manipulation locomotion control",
    "graph": "graph neural network GNN knowledge graph relational",
    "theory": "learning theory generalization bounds PAC statistical learning",
}

class S2Data(TypedDict, total=False):
    tldr: str | None
    embedding: list[float] | None
    citation_count: int | None

def _l2_normalize(v: list[float]) -> list[float]:
    arr = np.array(v, dtype=np.float32)
    norm = np.linalg.norm(arr)
    return v if norm == 0 else (arr / norm).tolist()

def _headers(api_key: str | None) -> dict:
    return {"x-api-key": api_key} if api_key else {}

async def fetch_papers_data(
    arxiv_ids: list[str],
    api_key: str | None = None,
) -> dict[str, S2Data]:
    if not arxiv_ids:
        return {}
    key = api_key or os.getenv("S2_API_KEY")
    ids = [f"arXiv:{aid}" for aid in arxiv_ids[:500]]
    async with httpx.AsyncClient(timeout=60.0) as client:
        r = await client.post(
            f"{S2_API}/paper/batch",
            headers=_headers(key),
            json={"ids": ids, "fields": "tldr,embedding,citationCount"},
        )
        r.raise_for_status()
    result: dict[str, S2Data] = {}
    for arxiv_id, item in zip(arxiv_ids, r.json()):
        if item is None:
            continue
        tldr_obj = item.get("tldr")
        tldr = tldr_obj.get("text") if tldr_obj else None
        emb_obj = item.get("embedding")
        raw_emb = emb_obj.get("vector") if emb_obj else None
        embedding = _l2_normalize(raw_emb) if raw_emb and len(raw_emb) == EMBEDDING_DIM else None
        result[arxiv_id] = S2Data(
            tldr=tldr,
            embedding=embedding,
            citation_count=item.get("citationCount"),
        )
    return result

async def fetch_top_papers_for_topic(
    topic: str,
    api_key: str | None = None,
    limit: int = 5,
) -> list[list[float]]:
    """Returns list of L2-normalized embeddings for top-cited papers in topic."""
    query = TOPIC_QUERIES.get(topic)
    if not query:
        return []
    key = api_key or os.getenv("S2_API_KEY")
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.get(
            f"{S2_API}/paper/search",
            headers=_headers(key),
            params={"query": query, "fields": "embedding,citationCount",
                    "sort": "citationCount:desc", "limit": limit * 3},
        )
        r.raise_for_status()
    embeddings = []
    for item in r.json().get("data", []):
        emb_obj = item.get("embedding")
        raw = emb_obj.get("vector") if emb_obj else None
        if raw and len(raw) == EMBEDDING_DIM:
            embeddings.append(_l2_normalize(raw))
        if len(embeddings) >= limit:
            break
    return embeddings
