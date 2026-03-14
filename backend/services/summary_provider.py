from typing import Protocol


class SummaryProvider(Protocol):
    """Protocol for pluggable summary providers.

    Returns (summary_text, source_label).
    source_label values: "semantic_scholar_tldr" | "abstract"
    Future providers: "papers_explained" | "claude_api" | etc.
    """

    def get_summary(self, paper_id: str, abstract: str) -> tuple[str, str]:
        """Get a summary for a paper.

        Args:
            paper_id: The paper ID to look up
            abstract: Fallback abstract if no summary available

        Returns:
            Tuple of (summary_text, source_label)
        """
        ...


class SemanticScholarSummaryProvider:
    """Summary provider using Semantic Scholar TLDRs with abstract fallback."""

    def __init__(self, tldr_cache: dict[str, str]):
        """Initialize with a cache of paper_id -> TLDR mappings.

        Args:
            tldr_cache: Dictionary mapping paper IDs to TLDR strings
        """
        self._cache = tldr_cache

    def get_summary(self, paper_id: str, abstract: str) -> tuple[str, str]:
        """Get a summary, preferring TLDR over abstract.

        Args:
            paper_id: The paper ID to look up
            abstract: Fallback abstract if no TLDR available

        Returns:
            Tuple of (summary_text, source_label)
        """
        tldr = self._cache.get(paper_id)
        if tldr:
            return tldr, "semantic_scholar_tldr"
        return abstract, "abstract"
