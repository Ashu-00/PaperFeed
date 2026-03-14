# backend/routers/paper.py
from fastapi import APIRouter, HTTPException
from models import PaperResponse
from pool import paper_pool

router = APIRouter()

@router.get("/paper/{arxiv_id}", response_model=PaperResponse)
async def get_paper(arxiv_id: str):
    record = await paper_pool.get_paper(arxiv_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Paper not found")
    return record.to_response()
