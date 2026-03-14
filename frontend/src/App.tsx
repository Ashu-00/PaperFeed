// frontend/src/App.tsx
import { useState, useCallback } from "react";
import { Onboarding } from "./components/Onboarding";
import { Feed } from "./components/Feed";
import { SavedView } from "./components/SavedView";
import { useProfile } from "./hooks/useProfile";
import { api } from "./api";
import "./index.css";

export default function App() {
  const { onboardingDone, setProfile } = useProfile();
  const [view, setView] = useState<"feed" | "saved">("feed");
  const [savedIds, setSavedIds] = useState<string[]>(() => {
    try { return JSON.parse(localStorage.getItem("pf_saved") ?? "[]"); } catch { return []; }
  });

  const handleOnboardingComplete = useCallback(async (topics: string[]) => {
    const result = await api.onboard(topics);
    setProfile(result.profile_vector ?? new Array(768).fill(0));
  }, [setProfile]);

  const handleSave = useCallback((id: string) => {
    setSavedIds(prev => {
      const next = prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id];
      localStorage.setItem("pf_saved", JSON.stringify(next));
      return next;
    });
  }, []);

  if (!onboardingDone) return <Onboarding onComplete={handleOnboardingComplete} />;

  return (
    <>
      {view === "saved"
        ? <SavedView savedIds={savedIds} onClose={() => setView("feed")} />
        : <Feed savedIds={savedIds} onSave={handleSave} />}
      <nav style={{ position: "fixed", top: "1rem", right: "1rem", display: "flex", gap: "0.5rem" }}>
        <button onClick={() => setView(v => v === "feed" ? "saved" : "feed")}
          style={{ padding: "0.5rem 1rem", borderRadius: "2rem", border: "1px solid #333",
                   background: "#0a0a0a", color: "#f0f0f0", cursor: "pointer" }}>
          {view === "feed" ? "🔖 Saved" : "← Feed"}
        </button>
      </nav>
    </>
  );
}
