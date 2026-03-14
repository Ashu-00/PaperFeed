# backend/pool.py
import asyncio
import logging
import os
from models import PaperRecord
from services.arxiv import fetch_recent_papers
from services.semantic_scholar import fetch_papers_data
from services.hf_papers import fetch_hf_papers_index
from services.summary_provider import SemanticScholarSummaryProvider

logger = logging.getLogger(__name__)
POOL_SIZE = 500
REFRESH_INTERVAL = 3600  # 1 hour

class PaperPool:
    def __init__(self):
        self.__papers: list[PaperRecord] = []
        self.__index: dict[str, PaperRecord] = {}
        self._lock = asyncio.Lock()
        self._task: asyncio.Task | None = None

    @property
    def _papers(self) -> list[PaperRecord]:
        return self.__papers

    @_papers.setter
    def _papers(self, value: list[PaperRecord]):
        self.__papers = value
        self.__index = {r.id: r for r in value}

    @property
    def _index(self) -> dict[str, PaperRecord]:
        return self.__index

    async def start(self):
        self._task = asyncio.create_task(self._refresh_loop())

    async def stop(self):
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def get_papers(self) -> list[PaperRecord]:
        async with self._lock:
            return list(self._papers)

    async def get_paper(self, arxiv_id: str) -> PaperRecord | None:
        async with self._lock:
            return self._index.get(arxiv_id)

    async def _refresh_loop(self):
        while True:
            try:
                await self._refresh()
            except Exception as e:
                logger.error(f"Pool refresh failed: {e}")
            await asyncio.sleep(REFRESH_INTERVAL)

    async def _refresh(self):
        logger.info("Refreshing paper pool...")
        api_key = os.getenv("S2_API_KEY")

        # 1. Fetch from arXiv
        raw_papers = await fetch_recent_papers(max_results=POOL_SIZE)
        arxiv_ids = [p["id"] for p in raw_papers]

        # 2. Enrich with Semantic Scholar (batched; S2 limit is 500/request)
        s2_data = await fetch_papers_data(arxiv_ids, api_key=api_key)

        # 3. Fetch HF Papers index
        hf_index = await fetch_hf_papers_index(days=30)

        # 4. Build summary provider from S2 TLDRs
        tldr_cache = {
            aid: data["tldr"]
            for aid, data in s2_data.items()
            if data.get("tldr")
        }
        summary_provider = SemanticScholarSummaryProvider(tldr_cache)

        # 5. Assemble PaperRecord list
        records: list[PaperRecord] = []
        for raw in raw_papers:
            aid = raw["id"]
            s2 = s2_data.get(aid, {})
            hf = hf_index.get(aid)
            summary, source = summary_provider.get_summary(aid, raw["abstract"])
            records.append(PaperRecord(
                id=aid,
                title=raw["title"],
                authors=raw["authors"],
                year=raw["year"],
                arxiv_url=raw["arxiv_url"],
                pdf_url=raw["pdf_url"],
                summary=summary,
                summary_source=source,
                embedding=s2.get("embedding"),
                hf_upvotes=hf["upvotes"] if hf else 0,
                hf_url=hf["hf_url"] if hf else None,
                tags=raw["tags"],
                published_at=raw["published_at"],
                citation_count=s2.get("citation_count"),
            ))

        async with self._lock:
            self._papers = records
        logger.info(f"Pool refreshed: {len(records)} papers")

paper_pool = PaperPool()
