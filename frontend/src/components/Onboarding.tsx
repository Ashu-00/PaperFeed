// frontend/src/components/Onboarding.tsx
import { useState } from "react";

const TOPICS = [
  { id: "nlp", label: "NLP" },
  { id: "vision", label: "Vision" },
  { id: "rl", label: "RL" },
  { id: "generative", label: "Generative Models" },
  { id: "robotics", label: "Robotics" },
  { id: "graph", label: "Graph ML" },
  { id: "theory", label: "Theory" },
];

export function Onboarding({ onComplete }: { onComplete: (topics: string[]) => void }) {
  const [selected, setSelected] = useState<Set<string>>(new Set());

  const toggle = (id: string) => {
    setSelected((prev) => {
      const next = new Set(prev);
      if (next.has(id)) {
        next.delete(id);
      } else {
        next.add(id);
      }
      return next;
    });
  };

  const handleStart = () => {
    onComplete([...selected]);
  };

  return (
    <div
      style={{
        minHeight: "100vh",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: "2rem",
        gap: "2rem",
      }}
    >
      <h1>What ML topics interest you?</h1>
      <p style={{ color: "#888" }}>Pick at least 3 to personalize your feed</p>
      <div
        style={{
          display: "flex",
          flexWrap: "wrap",
          gap: "1rem",
          justifyContent: "center",
        }}
      >
        {TOPICS.map((t) => (
          <button
            key={t.id}
            onClick={() => toggle(t.id)}
            style={{
              padding: "0.75rem 1.5rem",
              borderRadius: "2rem",
              border: "1px solid",
              borderColor: selected.has(t.id) ? "#7c3aed" : "#333",
              background: selected.has(t.id) ? "#7c3aed" : "transparent",
              color: "#f0f0f0",
              cursor: "pointer",
              fontSize: "1rem",
            }}
          >
            {t.label}
          </button>
        ))}
      </div>
      <button
        disabled={selected.size < 3}
        onClick={handleStart}
        style={{
          padding: "1rem 3rem",
          borderRadius: "2rem",
          border: "none",
          background: selected.size >= 3 ? "#7c3aed" : "#333",
          color: "#f0f0f0",
          cursor: selected.size >= 3 ? "pointer" : "not-allowed",
          fontSize: "1.1rem",
        }}
      >
        Start Reading
      </button>
    </div>
  );
}
