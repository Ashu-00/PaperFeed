// frontend/src/api.ts

export interface PaperResponse {
  id: string;
  title: string;
  authors: string[];
  year: number;
  arxiv_url: string;
  pdf_url: string;
  summary: string;
  summary_source: string;
  hf_upvotes: number;
  hf_models_count: number;
  hf_datasets_count: number;
  hf_url: string | null;
  tags: string[];
  published_at: string;
  citation_count: number | null;
  is_wildcard: boolean;
}

export interface PendingSignal {
  paper_id: string;
  signal_type: "like" | "save" | "dwell" | "skip";
  dwell_ms?: number;
}

export interface FeedRequest {
  profile_vector: number[] | null;
  seen_ids: string[];
  pending_signals: PendingSignal[];
}

export interface FeedResponse {
  papers: PaperResponse[];
  profile_vector: number[] | null;
}

async function post<T>(path: string, body: unknown): Promise<T> {
  const r = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok) throw new Error(String(r.status));
  return r.json();
}

export const api = {
  feed: (req: FeedRequest) => post<FeedResponse>("/feed", req),
  onboard: (topics: string[]) =>
    post<{ profile_vector: number[] | null }>("/onboard", { topics }),
  signal: (body: PendingSignal) =>
    fetch("/signal", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    }),
  getPaper: async (id: string): Promise<PaperResponse> => {
    const r = await fetch(`/paper/${id}`);
    if (!r.ok) throw new Error(String(r.status));
    return r.json();
  },
};
