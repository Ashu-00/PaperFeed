# backend/models.py
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, model_validator

class PaperRecord(BaseModel):
    id: str
    title: str
    authors: list[str]
    year: int
    arxiv_url: str
    pdf_url: str
    summary: str
    summary_source: str        # "semantic_scholar_tldr" | "abstract"
    embedding: list[float] | None = None  # 768-dim SPECTER2; never sent to client
    hf_upvotes: int = 0
    hf_models_count: int = 0
    hf_datasets_count: int = 0
    hf_url: str | None = None
    tags: list[str] = []
    published_at: datetime
    citation_count: int | None = None

    def to_response(self, is_wildcard: bool = False) -> "PaperResponse":
        return PaperResponse(
            id=self.id, title=self.title, authors=self.authors,
            year=self.year, arxiv_url=self.arxiv_url, pdf_url=self.pdf_url,
            summary=self.summary, summary_source=self.summary_source,
            hf_upvotes=self.hf_upvotes, hf_models_count=self.hf_models_count,
            hf_datasets_count=self.hf_datasets_count, hf_url=self.hf_url,
            tags=self.tags, published_at=self.published_at,
            citation_count=self.citation_count, is_wildcard=is_wildcard,
        )

class PaperResponse(BaseModel):
    id: str
    title: str
    authors: list[str]
    year: int
    arxiv_url: str
    pdf_url: str
    summary: str
    summary_source: str
    hf_upvotes: int
    hf_models_count: int
    hf_datasets_count: int
    hf_url: str | None
    tags: list[str]
    published_at: datetime
    citation_count: int | None
    is_wildcard: bool = False

class PendingSignal(BaseModel):
    paper_id: str
    signal_type: Literal["like", "save", "dwell", "skip"]
    dwell_ms: int | None = None

class FeedRequest(BaseModel):
    profile_vector: list[float] | None = None
    seen_ids: list[str] = []
    pending_signals: list[PendingSignal] = []

    @model_validator(mode="after")
    def validate_and_truncate(self):
        if self.profile_vector is not None and len(self.profile_vector) != 768:
            raise ValueError(f"profile_vector must be 768 elements, got {len(self.profile_vector)}")
        if len(self.seen_ids) > 200:
            self.seen_ids = self.seen_ids[-200:]  # keep most recent
        return self

class FeedResponse(BaseModel):
    papers: list[PaperResponse]
    profile_vector: list[float] | None = None

class SignalRequest(BaseModel):
    paper_id: str
    signal_type: Literal["like", "save", "dwell", "skip"]
    dwell_ms: int | None = None

class OnboardRequest(BaseModel):
    topics: list[str]

class OnboardResponse(BaseModel):
    profile_vector: list[float] | None
