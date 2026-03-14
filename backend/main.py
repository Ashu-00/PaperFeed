# backend/main.py
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from routers import onboard, feed, paper, signal

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    from pool import paper_pool
    await paper_pool.start()
    yield
    await paper_pool.stop()

app = FastAPI(title="PaperFeed API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(onboard.router)
app.include_router(feed.router)
app.include_router(paper.router)
app.include_router(signal.router)

@app.get("/health")
async def health():
    return {"status": "ok"}
