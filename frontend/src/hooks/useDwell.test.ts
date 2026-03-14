// frontend/src/hooks/useDwell.test.ts
import { describe, it, expect, vi } from "vitest";
import { renderHook, act } from "@testing-library/react";
import { useDwell } from "./useDwell";

describe("useDwell", () => {
  it("calls onDwell after dwell threshold", async () => {
    vi.useFakeTimers();
    const onDwell = vi.fn();
    const { result } = renderHook(() => useDwell({ onDwell, dwellMs: 8000 }));
    act(() => result.current.onEnter());
    act(() => vi.advanceTimersByTime(8001));
    expect(onDwell).toHaveBeenCalledOnce();
    vi.useRealTimers();
  });

  it("calls onSkip when leaving before threshold", async () => {
    vi.useFakeTimers();
    const onSkip = vi.fn();
    const { result } = renderHook(() => useDwell({ onSkip, skipMs: 2000 }));
    act(() => result.current.onEnter());
    act(() => vi.advanceTimersByTime(1000));
    act(() => result.current.onLeave());
    expect(onSkip).toHaveBeenCalledOnce();
    vi.useRealTimers();
  });

  it("does not call onDwell if already left", () => {
    vi.useFakeTimers();
    const onDwell = vi.fn();
    const { result } = renderHook(() => useDwell({ onDwell, dwellMs: 8000 }));
    act(() => result.current.onEnter());
    act(() => result.current.onLeave());
    act(() => vi.advanceTimersByTime(10000));
    expect(onDwell).not.toHaveBeenCalled();
    vi.useRealTimers();
  });
});
