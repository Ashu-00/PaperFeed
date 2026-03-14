// frontend/src/components/SavedView.tsx
import { useState, useEffect } from "react";
import { api } from "../api";
import type { PaperResponse } from "../api";

export function SavedView({ savedIds, onClose }: { savedIds: string[]; onClose: () => void }) {
  const [papers, setPapers] = useState<PaperResponse[]>([]);

  useEffect(() => {
    Promise.all(savedIds.map(id => api.getPaper(id).catch(() => null)))
      .then(results => setPapers(results.filter(Boolean) as PaperResponse[]));
  }, [savedIds]);

  return (
    <div style={{ height: "100vh", overflowY: "auto", padding: "2rem", maxWidth: "680px", margin: "0 auto" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "2rem" }}>
        <h2>Saved Papers</h2>
        <button onClick={onClose} style={{ background: "none", border: "none", color: "#888",
                                           cursor: "pointer", fontSize: "1rem" }}>← Back</button>
      </div>
      {papers.length === 0 && <p style={{ color: "#555" }}>No saved papers yet. Tap 🔖 on any card.</p>}
      {papers.map(p => (
        <div key={p.id} style={{ padding: "1rem", borderBottom: "1px solid #222", marginBottom: "1rem" }}>
          <a href={p.hf_url ?? p.arxiv_url} target="_blank" rel="noopener noreferrer"
             style={{ color: "#f0f0f0", textDecoration: "none" }}>
            <h3 style={{ fontSize: "1rem" }}>{p.title}</h3>
          </a>
          <p style={{ color: "#888", fontSize: "0.85rem", marginTop: "0.25rem" }}>
            {p.authors.slice(0, 2).join(", ")} · {p.year}
          </p>
          <p style={{ marginTop: "0.5rem", fontSize: "0.9rem", color: "#ccc" }}>{p.summary}</p>
        </div>
      ))}
    </div>
  );
}
