// frontend/src/components/Onboarding.test.tsx
import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { Onboarding } from "./Onboarding";

describe("Onboarding", () => {
  it("renders topic buttons", () => {
    render(<Onboarding onComplete={vi.fn()} />);
    expect(screen.getByText(/NLP/i)).toBeInTheDocument();
    expect(screen.getByText(/Vision/i)).toBeInTheDocument();
  });

  it("requires at least 3 topics before enabling Start", () => {
    render(<Onboarding onComplete={vi.fn()} />);
    const btn = screen.getByRole("button", { name: /start/i });
    expect(btn).toBeDisabled();
    fireEvent.click(screen.getByText(/NLP/i));
    fireEvent.click(screen.getByText(/Vision/i));
    fireEvent.click(screen.getByText(/RL/i));
    expect(btn).not.toBeDisabled();
  });

  it("calls onComplete with selected topics", () => {
    const onComplete = vi.fn();
    render(<Onboarding onComplete={onComplete} />);
    fireEvent.click(screen.getByText(/NLP/i));
    fireEvent.click(screen.getByText(/Vision/i));
    fireEvent.click(screen.getByText(/RL/i));
    fireEvent.click(screen.getByRole("button", { name: /start/i }));
    expect(onComplete).toHaveBeenCalledWith(expect.arrayContaining(["nlp", "vision", "rl"]));
  });
});
