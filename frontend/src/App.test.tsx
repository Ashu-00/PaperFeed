// frontend/src/App.test.tsx
import { render, screen, waitFor } from "@testing-library/react";
import { vi, beforeEach } from "vitest";
import App from "./App";
import * as apiModule from "./api";

vi.mock("./api", () => ({
  api: {
    feed: vi.fn().mockResolvedValue({ papers: [], profile_vector: null }),
    onboard: vi.fn(),
    signal: vi.fn(),
    getPaper: vi.fn(),
  },
}));

beforeEach(() => localStorage.clear());

it("shows Onboarding on first visit", () => {
  render(<App />);
  expect(screen.getByText(/what ml topics/i)).toBeInTheDocument();
});

it("shows feed after onboarding is done", async () => {
  localStorage.setItem("pf_onboarding", "true");
  localStorage.setItem("pf_profile", JSON.stringify(new Array(768).fill(0)));
  render(<App />);
  await waitFor(() => expect(apiModule.api.feed).toHaveBeenCalled());
});
