// frontend/src/components/PaperCard.test.tsx
import { render, screen, fireEvent } from "@testing-library/react";
import { PaperCard } from "./PaperCard";

vi.stubGlobal(
  "IntersectionObserver",
  vi.fn(function () {
    return { observe: vi.fn(), disconnect: vi.fn() };
  })
);

const paper = {
  id: "2301.00001", title: "Test Paper", authors: ["Alice", "Bob"], year: 2023,
  arxiv_url: "https://arxiv.org/abs/2301.00001", pdf_url: "", summary: "Great summary.",
  summary_source: "semantic_scholar_tldr", hf_upvotes: 100, hf_models_count: 5,
  hf_datasets_count: 2, hf_url: "https://huggingface.co/papers/2301.00001",
  tags: ["cs.LG"], published_at: "2023-01-01T00:00:00Z",
  citation_count: 42, is_wildcard: false,
};

it("renders title and summary", () => {
  render(<PaperCard paper={paper} onLike={vi.fn()} onSave={vi.fn()} onEnter={vi.fn()} onLeave={vi.fn()} />);
  expect(screen.getByText("Test Paper")).toBeInTheDocument();
  expect(screen.getByText("Great summary.")).toBeInTheDocument();
});

it("shows HF section when hf_url is set", () => {
  render(<PaperCard paper={paper} onLike={vi.fn()} onSave={vi.fn()} onEnter={vi.fn()} onLeave={vi.fn()} />);
  expect(screen.getByText(/100/)).toBeInTheDocument(); // upvotes
});

it("hides HF section when hf_url is null", () => {
  const noHF = { ...paper, hf_url: null, hf_upvotes: 0 };
  render(<PaperCard paper={noHF} onLike={vi.fn()} onSave={vi.fn()} onEnter={vi.fn()} onLeave={vi.fn()} />);
  expect(screen.queryByText(/upvotes/i)).not.toBeInTheDocument();
});

it("calls onLike when Like is clicked", () => {
  const onLike = vi.fn();
  render(<PaperCard paper={paper} onLike={onLike} onSave={vi.fn()} onEnter={vi.fn()} onLeave={vi.fn()} />);
  fireEvent.click(screen.getByRole("button", { name: /like/i }));
  expect(onLike).toHaveBeenCalledWith("2301.00001");
});
