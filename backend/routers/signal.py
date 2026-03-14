# backend/routers/signal.py
import logging
from fastapi import APIRouter, Response
from models import SignalRequest

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/signal", status_code=204)
async def signal(req: SignalRequest):
    logger.info(f"signal paper={req.paper_id} type={req.signal_type} dwell={req.dwell_ms}")
    return Response(status_code=204)
