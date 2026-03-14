# PaperFeed — Project Context for Claude

## What We're Building

**PaperFeed** — a vertical-scrolling web app (like Instagram Reels) for discovering ML/AI papers. Cards show Semantic Scholar TLDRs + Hugging Face community stats instead of raw abstracts. A personalized recommender learns from dwell time + likes/saves.

## Completed

- [x] **Brainstorming & design decisions** — stack, recommender approach, data sources chosen
- [x] **Design spec** written, reviewed (2 passes), and approved by user
  - Location: `docs/superpowers/specs/2026-03-13-paperfeed-design.md`
- [x] **Full implementation** — all 20 tasks complete, 61 tests passing (39 backend + 22 frontend)
- [ ] **Push to remote** — repo: `https://github.com/Ashu-00/PaperFeed.git`

## Next Steps (Todos)

- [x] **Write implementation plan** — `docs/superpowers/plans/2026-03-13-paperfeed.md`
- [x] **Execute implementation plan** — all 20 tasks complete
  - [x] Chunk 1: Backend scaffold (Task 1), data models (Task 2), TTL cache (Task 3)
  - [x] Chunk 2: arXiv service (Task 4), Semantic Scholar (Task 5), HF Papers (Task 6), summary provider (Task 7)
  - [x] Chunk 3: Recommender (Task 8), paper pool full (Task 9)
  - [x] Chunk 4: /onboard (Task 10), /feed (Task 11), /paper + /signal (Task 12)
  - [x] Chunk 5: Frontend scaffold (Task 13), API client (Task 14), useProfile (Task 15), useDwell (Task 16), useFeed (Task 17)
  - [x] Chunk 6: Onboarding component (Task 18), PaperCard (Task 19), Feed + SavedView + App (Task 20)

## Key Design Decisions

| Decision | Choice | Reason |
|---|---|---|
| Platform | Web app (React + Vite) | Browser-first |
| Backend | Python + FastAPI | Recommender logic, paper enrichment |
| Paper source | arXiv API | Official, free, no key needed |
| Summaries | Semantic Scholar TLDR → abstract fallback | No own API calls for summaries |
| Community data | HF Papers (unofficial API) | Upvotes, HF URL |
| Recommender | SPECTER2 embedding cosine similarity | Pre-computed by S2, no ML infra needed |
| Auth | None — anonymous, localStorage only | Simplest MVP |
| Profile updates | Bundled with `/feed` (see below) | Keeps embeddings server-side |

## Spec Clarification (Important)

The spec says "client applies the update rule independently" but also "embeddings never sent to client." These are contradictory. **Resolution:** `/feed` accepts optional `pending_signals` and returns the updated `profile_vector`. The client accumulates signals and sends them with the next feed request; the server does the 768-dim math and returns the new vector for localStorage storage.

## Tech Stack

```
backend/          Python 3.11 + FastAPI + httpx + feedparser + numpy
frontend/         React 18 + Vite + TypeScript (no heavy UI lib)
```

## File Structure (per spec)

```
whatsapp_bot/
├── CLAUDE.md
├── backend/
│   ├── main.py                    # FastAPI app + CORS + lifespan
│   ├── models.py                  # PaperRecord, PaperResponse, FeedRequest/Response, etc.
│   ├── cache.py                   # In-memory TTL cache
│   ├── pool.py                    # Background paper pool (500 papers, 1-hour refresh)
│   ├── routers/
│   │   ├── feed.py                # POST /feed  — ranked papers + profile update
│   │   ├── paper.py               # GET  /paper/{id}
│   │   ├── signal.py              # POST /signal  — stateless logging only
│   │   └── onboard.py             # POST /onboard — seed profile vector
│   └── services/
│       ├── arxiv.py               # arXiv Atom API client
│       ├── semantic_scholar.py    # S2 batch API: TLDRs, SPECTER2 embeddings, citations
│       ├── hf_papers.py           # HF daily_papers API (unofficial)
│       ├── recommender.py         # Cosine similarity ranking + wildcard injection
│       └── summary_provider.py    # Pluggable summary interface (Protocol)
├── frontend/
│   ├── src/
│   │   ├── App.tsx                # Root: routes between Onboarding / Feed / Saved
│   │   ├── api.ts                 # Typed API client (all 4 endpoints)
│   │   ├── components/
│   │   │   ├── Feed.tsx           # Scroll-snap vertical feed container
│   │   │   ├── PaperCard.tsx      # Full-viewport card (title, TLDR, HF stats, actions)
│   │   │   ├── Onboarding.tsx     # Topic picker (nlp/vision/rl/generative/robotics/graph/theory)
│   │   │   └── SavedView.tsx      # Saved papers list
│   │   └── hooks/
│   │       ├── useProfile.ts      # localStorage: profile vector + FIFO seenIds
│   │       ├── useFeed.ts         # Infinite scroll pagination + pending signals
│   │       └── useDwell.ts        # IntersectionObserver dwell timer per card
│   └── package.json
└── docs/
    └── superpowers/
        ├── specs/
        │   └── 2026-03-13-paperfeed-design.md
        └── plans/
            └── 2026-03-13-paperfeed.md
```

## API Summary

| Endpoint | Method | Description |
|---|---|---|
| `/feed` | POST | `{profile_vector, seen_ids, pending_signals}` → `{papers, profile_vector}` |
| `/paper/{id}` | GET | Enriched PaperResponse (used by Saved view) |
| `/signal` | POST | `{paper_id, signal_type, dwell_ms?}` — logs only, no response body |
| `/onboard` | POST | `{topics}` → `{profile_vector}` (null if no embeddings available) |

## Data Models (key distinction)

- **`PaperRecord`** — internal backend model, includes `embedding: list[float] | None`
- **`PaperResponse`** — API response model, **no embedding field**, adds `is_wildcard: bool`

## Recommender Weights

| Signal | decay | signal_weight |
|---|---|---|
| like / save | 0.8 | +0.2 |
| dwell >8s | 0.9 | +0.1 |
| quick skip / dwell <2s | 0.95 | -0.05 |

Profile update: `profile = L2_normalize(profile * decay + paper_embedding * signal_weight)`

## Environment Variables

```
S2_API_KEY=<Semantic Scholar API key — free registration at semanticscholar.org>
```

## Local Dev

```bash
# Backend
cd backend && pip install -r requirements.txt
S2_API_KEY=your_key uvicorn main:app --reload
# → http://localhost:8000  (CORS allows http://localhost:5173)

# Frontend
cd frontend && npm install && npm run dev
# → http://localhost:5173
```
