// frontend/src/hooks/useDwell.ts
import { useRef, useCallback } from "react";

interface UseDwellOptions {
  onDwell?: () => void;
  onSkip?: () => void;
  dwellMs?: number;
  skipMs?: number;
}

export function useDwell({
  onDwell, onSkip, dwellMs = 8000, skipMs = 2000,
}: UseDwellOptions) {
  const enterTimeRef = useRef<number | null>(null);
  const dwellTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const onEnter = useCallback(() => {
    enterTimeRef.current = Date.now();
    dwellTimerRef.current = setTimeout(() => {
      onDwell?.();
      dwellTimerRef.current = null;
    }, dwellMs);
  }, [onDwell, dwellMs]);

  const onLeave = useCallback(() => {
    if (dwellTimerRef.current) {
      clearTimeout(dwellTimerRef.current);
      dwellTimerRef.current = null;
      const elapsed = Date.now() - (enterTimeRef.current ?? Date.now());
      if (elapsed < skipMs) onSkip?.();
    }
    enterTimeRef.current = null;
  }, [onSkip, skipMs]);

  return { onEnter, onLeave };
}
