// frontend/src/components/Feed.tsx
import { useCallback } from "react";
import { PaperCard } from "./PaperCard";
import { useFeed } from "../hooks/useFeed";
import { useProfile } from "../hooks/useProfile";
import { useDwell } from "../hooks/useDwell";
import { api } from "../api";
import type { PaperResponse } from "../api";

function CardWithDwell({ paper, onSave, saved, addPendingSignal }: {
  paper: PaperResponse; onSave: (id: string) => void; saved: boolean;
  addPendingSignal: ReturnType<typeof useProfile>["addPendingSignal"];
}) {
  const { onEnter, onLeave } = useDwell({
    onDwell: () => addPendingSignal({ paper_id: paper.id, signal_type: "dwell", dwell_ms: 8000 }),
    onSkip: () => addPendingSignal({ paper_id: paper.id, signal_type: "skip" }),
  });
  return (
    <PaperCard paper={paper} saved={saved} onEnter={onEnter} onLeave={onLeave}
      onLike={(id) => {
        addPendingSignal({ paper_id: id, signal_type: "like" });
        api.signal({ paper_id: id, signal_type: "like" });
      }}
      onSave={onSave}
    />
  );
}

export function Feed({ savedIds, onSave }: { savedIds: string[]; onSave: (id: string) => void }) {
  const { profile, seenIds, pendingSignals, updateProfile, addSeen, clearPendingSignals, addPendingSignal } = useProfile();
  const { papers, loading, error, loadMore } = useFeed({
    profile, seenIds, pendingSignals,
    onProfileUpdate: updateProfile,
    onSeen: addSeen,
    clearPendingSignals,
  });

  const handleScroll = useCallback((e: React.UIEvent<HTMLDivElement>) => {
    const el = e.currentTarget;
    if (el.scrollHeight - el.scrollTop - el.clientHeight < 200) loadMore();
  }, [loadMore]);

  if (error && papers.length === 0) return (
    <div style={{ display: "flex", height: "100vh", alignItems: "center", justifyContent: "center" }}>
      <div style={{ textAlign: "center" }}>
        <p style={{ color: "#888" }}>{error}</p>
        <button onClick={loadMore} style={{ marginTop: "1rem", padding: "0.75rem 2rem",
          borderRadius: "2rem", border: "1px solid #333", background: "transparent",
          color: "#f0f0f0", cursor: "pointer" }}>Retry</button>
      </div>
    </div>
  );

  return (
    <div className="feed" onScroll={handleScroll}>
      {papers.map(p => (
        <CardWithDwell key={p.id} paper={p} saved={savedIds.includes(p.id)}
          onSave={onSave} addPendingSignal={addPendingSignal} />
      ))}
      {loading && (
        <div style={{ height: "100vh", display: "flex", alignItems: "center", justifyContent: "center" }}>
          <p style={{ color: "#555" }}>Loading…</p>
        </div>
      )}
    </div>
  );
}
