// frontend/src/hooks/useFeed.ts
import { useState, useEffect, useCallback } from "react";
import { api, PaperResponse, PendingSignal } from "../api";

interface UseFeedProps {
  profile: number[] | null;
  seenIds: string[];
  pendingSignals: PendingSignal[];
  onProfileUpdate: (vec: number[]) => void;
  onSeen: (id: string) => void;
  clearPendingSignals: () => void;
}

export function useFeed({ profile, seenIds, pendingSignals, onProfileUpdate, onSeen, clearPendingSignals }: UseFeedProps) {
  const [papers, setPapers] = useState<PaperResponse[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadMore = useCallback(async () => {
    if (loading) return;
    setLoading(true);
    setError(null);
    try {
      const result = await api.feed({ profile_vector: profile, seen_ids: seenIds, pending_signals: pendingSignals });
      clearPendingSignals();
      if (result.profile_vector) onProfileUpdate(result.profile_vector);
      result.papers.forEach(p => onSeen(p.id));
      setPapers(prev => [...prev, ...result.papers]);
    } catch {
      setError("Couldn't load papers — tap to retry");
    } finally {
      setLoading(false);
    }
  }, [profile, seenIds, pendingSignals, loading]);

  useEffect(() => { loadMore(); }, []); // initial load

  return { papers, loading, error, loadMore };
}
