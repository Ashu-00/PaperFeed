// frontend/src/hooks/useFeed.test.ts
import { describe, it, expect, vi, beforeEach } from "vitest";
import { renderHook, act, waitFor } from "@testing-library/react";
import { useFeed } from "./useFeed";
import * as apiModule from "../api";

vi.mock("../api", () => ({
  api: { feed: vi.fn(), signal: vi.fn() },
}));

const mockPaper = { id: "a", title: "T", authors: [], year: 2024,
  arxiv_url: "", pdf_url: "", summary: "S", summary_source: "abstract",
  hf_upvotes: 0, hf_models_count: 0, hf_datasets_count: 0,
  hf_url: null, tags: [], published_at: "", citation_count: null, is_wildcard: false };

beforeEach(() => vi.clearAllMocks());

it("loads papers on mount", async () => {
  vi.mocked(apiModule.api.feed).mockResolvedValue({ papers: [mockPaper], profile_vector: null });
  const { result } = renderHook(() => useFeed({
    profile: null, seenIds: [], pendingSignals: [],
    onProfileUpdate: vi.fn(), onSeen: vi.fn(), clearPendingSignals: vi.fn(),
  }));
  await waitFor(() => expect(result.current.papers).toHaveLength(1));
});

it("shows error on feed failure", async () => {
  vi.mocked(apiModule.api.feed).mockRejectedValue(new Error("500"));
  const { result } = renderHook(() => useFeed({
    profile: null, seenIds: [], pendingSignals: [],
    onProfileUpdate: vi.fn(), onSeen: vi.fn(), clearPendingSignals: vi.fn(),
  }));
  await waitFor(() => expect(result.current.error).toBeTruthy());
});
