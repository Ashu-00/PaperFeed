// frontend/src/api.test.ts
import { describe, it, expect, vi, beforeEach } from "vitest";
import { api } from "./api";

const mockFetch = vi.fn();
beforeEach(() => {
  vi.stubGlobal("fetch", mockFetch);
  mockFetch.mockReset();
});

describe("api.feed", () => {
  it("posts to /feed and returns FeedResponse", async () => {
    mockFetch.mockResolvedValue({
      ok: true,
      json: async () => ({ papers: [], profile_vector: null }),
    });
    const result = await api.feed({
      profile_vector: null,
      seen_ids: [],
      pending_signals: [],
    });
    expect(mockFetch).toHaveBeenCalledWith(
      "/feed",
      expect.objectContaining({ method: "POST" })
    );
    expect(result.papers).toEqual([]);
  });

  it("throws on non-ok response", async () => {
    mockFetch.mockResolvedValue({ ok: false, status: 422 });
    await expect(
      api.feed({ profile_vector: null, seen_ids: [], pending_signals: [] })
    ).rejects.toThrow("422");
  });
});

describe("api.onboard", () => {
  it("posts topics and returns profile_vector", async () => {
    const vec = new Array(768).fill(0.1);
    mockFetch.mockResolvedValue({
      ok: true,
      json: async () => ({ profile_vector: vec }),
    });
    const result = await api.onboard(["nlp"]);
    expect(result.profile_vector).toHaveLength(768);
  });
});
