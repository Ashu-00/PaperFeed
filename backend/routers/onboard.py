# backend/routers/onboard.py
import os
import numpy as np
from fastapi import APIRouter
from models import OnboardRequest, OnboardResponse
from services.semantic_scholar import fetch_top_papers_for_topic

router = APIRouter()

@router.post("/onboard", response_model=OnboardResponse)
async def onboard(req: OnboardRequest):
    api_key = os.getenv("S2_API_KEY")
    all_embeddings: list[list[float]] = []
    for topic in req.topics:
        embeddings = await fetch_top_papers_for_topic(topic, api_key=api_key)
        all_embeddings.extend(embeddings)
    if not all_embeddings:
        return OnboardResponse(profile_vector=None)
    avg = np.mean(np.array(all_embeddings, dtype=np.float32), axis=0)
    norm = np.linalg.norm(avg)
    profile = avg.tolist() if norm == 0 else (avg / norm).tolist()
    return OnboardResponse(profile_vector=profile)
