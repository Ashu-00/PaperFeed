// frontend/src/hooks/useProfile.ts
import { useState, useCallback } from "react";
import type { PendingSignal } from "../api";

const KEYS = {
  profile: "pf_profile",
  seen: "pf_seen",
  onboarding: "pf_onboarding",
};
const SEEN_CAP = 200;

function readLS<T>(key: string, fallback: T): T {
  try { const v = localStorage.getItem(key); return v ? JSON.parse(v) : fallback; }
  catch { return fallback; }
}

export function useProfile() {
  const [profile, setProfileState] = useState<number[] | null>(() => readLS(KEYS.profile, null));
  const [seenIds, setSeenIds] = useState<string[]>(() => readLS(KEYS.seen, []));
  const [onboardingDone, setOnboardingDone] = useState<boolean>(
    () => readLS(KEYS.onboarding, false)
  );
  const [pendingSignals, setPendingSignals] = useState<PendingSignal[]>([]);

  const setProfile = useCallback((vec: number[]) => {
    localStorage.setItem(KEYS.profile, JSON.stringify(vec));
    localStorage.setItem(KEYS.onboarding, "true");
    setProfileState(vec);
    setOnboardingDone(true);
  }, []);

  const updateProfile = useCallback((vec: number[]) => {
    localStorage.setItem(KEYS.profile, JSON.stringify(vec));
    setProfileState(vec);
  }, []);

  const addSeen = useCallback((id: string) => {
    setSeenIds(prev => {
      const next = [...prev, id];
      const capped = next.length > SEEN_CAP ? next.slice(next.length - SEEN_CAP) : next;
      localStorage.setItem(KEYS.seen, JSON.stringify(capped));
      return capped;
    });
  }, []);

  const addPendingSignal = useCallback((sig: PendingSignal) => {
    setPendingSignals(prev => [...prev, sig]);
  }, []);

  const clearPendingSignals = useCallback(() => setPendingSignals([]), []);

  return { profile, seenIds, onboardingDone, pendingSignals,
           setProfile, updateProfile, addSeen, addPendingSignal, clearPendingSignals };
}
