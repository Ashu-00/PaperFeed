# backend/pool.py (stub — full implementation in Task 9)
class PaperPool:
    async def start(self): pass
    async def stop(self): pass
    async def get_papers(self): return []
    async def get_paper(self, arxiv_id: str): return None

paper_pool = PaperPool()
