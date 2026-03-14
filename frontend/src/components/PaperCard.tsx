// frontend/src/components/PaperCard.tsx
import { useRef, useEffect } from "react";
import type { PaperResponse } from "../api";

interface Props {
  paper: PaperResponse;
  onLike: (id: string) => void;
  onSave: (id: string) => void;
  onEnter: () => void;
  onLeave: () => void;
  saved?: boolean;
}

export function PaperCard({ paper, onLike, onSave, onEnter, onLeave, saved }: Props) {
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const obs = new IntersectionObserver(
      ([entry]) => { entry.isIntersecting ? onEnter() : onLeave(); },
      { threshold: 0.8 }
    );
    obs.observe(el);
    return () => obs.disconnect();
  }, [onEnter, onLeave]);

  const openUrl = paper.hf_url ?? paper.arxiv_url;

  return (
    <div ref={ref} className="paper-card">
      <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: "1rem" }}>
        <div>
          <h2 style={{ fontSize: "1.4rem", lineHeight: 1.3 }}>{paper.title}</h2>
          <p style={{ color: "#888", marginTop: "0.25rem", fontSize: "0.9rem" }}>
            {paper.authors.slice(0, 3).join(", ")}{paper.authors.length > 3 ? " et al." : ""}
            {" · "}{paper.year}
            {paper.is_wildcard && <span style={{ marginLeft: "0.5rem", color: "#7c3aed" }}>✦ Discovery</span>}
          </p>
        </div>

        <div style={{ background: "#111", borderRadius: "0.75rem", padding: "1rem" }}>
          <p style={{ lineHeight: 1.6 }}>{paper.summary}</p>
          <p style={{ marginTop: "0.5rem", fontSize: "0.75rem", color: "#555" }}>
            via {paper.summary_source === "semantic_scholar_tldr" ? "Semantic Scholar" : "Abstract"}
          </p>
        </div>

        {paper.hf_url && (
          <div style={{ display: "flex", gap: "1rem", color: "#a78bfa", fontSize: "0.9rem" }}>
            <span>🤗 {paper.hf_upvotes} upvotes</span>
            {paper.hf_models_count > 0 && <span>{paper.hf_models_count} models</span>}
            {paper.hf_datasets_count > 0 && <span>{paper.hf_datasets_count} datasets</span>}
          </div>
        )}

        <div style={{ display: "flex", gap: "0.5rem", flexWrap: "wrap" }}>
          {paper.tags.map(t => (
            <span key={t} style={{ background: "#1a1a1a", padding: "0.25rem 0.75rem",
                                   borderRadius: "1rem", fontSize: "0.8rem", color: "#888" }}>{t}</span>
          ))}
        </div>
      </div>

      <div style={{ display: "flex", gap: "1rem", marginTop: "1.5rem" }}>
        <button aria-label="Like" onClick={() => onLike(paper.id)}
          style={{ flex: 1, padding: "0.75rem", borderRadius: "0.5rem", border: "1px solid #333",
                   background: "transparent", color: "#f0f0f0", cursor: "pointer", fontSize: "1rem" }}>
          ❤️ Like
        </button>
        <button aria-label="Save" onClick={() => onSave(paper.id)}
          style={{ flex: 1, padding: "0.75rem", borderRadius: "0.5rem", border: "1px solid #333",
                   background: saved ? "#1a1a2e" : "transparent", color: "#f0f0f0",
                   cursor: "pointer", fontSize: "1rem" }}>
          {saved ? "🔖 Saved" : "🔖 Save"}
        </button>
        <a href={openUrl} target="_blank" rel="noopener noreferrer"
          style={{ flex: 1, padding: "0.75rem", borderRadius: "0.5rem", border: "1px solid #333",
                   background: "transparent", color: "#f0f0f0", textDecoration: "none",
                   textAlign: "center", fontSize: "1rem" }}>
          ↗ Open
        </a>
      </div>
    </div>
  );
}
