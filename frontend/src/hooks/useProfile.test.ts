// frontend/src/hooks/useProfile.test.ts
import { describe, it, expect, beforeEach } from "vitest";
import { renderHook, act } from "@testing-library/react";
import { useProfile } from "./useProfile";

beforeEach(() => localStorage.clear());

it("starts with null profile before onboarding", () => {
  const { result } = renderHook(() => useProfile());
  expect(result.current.profile).toBeNull();
  expect(result.current.onboardingDone).toBe(false);
});

it("setProfile updates localStorage and state", () => {
  const { result } = renderHook(() => useProfile());
  const vec = new Array(768).fill(0.5);
  act(() => result.current.setProfile(vec));
  expect(result.current.profile).toHaveLength(768);
  expect(result.current.onboardingDone).toBe(true);
});

it("addSeen caps at 200 with FIFO eviction", () => {
  const { result } = renderHook(() => useProfile());
  act(() => {
    for (let i = 0; i < 210; i++) result.current.addSeen(String(i));
  });
  expect(result.current.seenIds).toHaveLength(200);
  expect(result.current.seenIds[0]).toBe("10"); // oldest evicted
});

it("addPendingSignal accumulates signals", () => {
  const { result } = renderHook(() => useProfile());
  act(() => result.current.addPendingSignal({ paper_id: "a", signal_type: "like" }));
  act(() => result.current.addPendingSignal({ paper_id: "b", signal_type: "dwell", dwell_ms: 9000 }));
  expect(result.current.pendingSignals).toHaveLength(2);
});

it("clearPendingSignals empties the list", () => {
  const { result } = renderHook(() => useProfile());
  act(() => result.current.addPendingSignal({ paper_id: "a", signal_type: "like" }));
  act(() => result.current.clearPendingSignals());
  expect(result.current.pendingSignals).toHaveLength(0);
});
