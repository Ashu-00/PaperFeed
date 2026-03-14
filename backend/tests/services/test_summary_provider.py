from services.summary_provider import SemanticScholarSummaryProvider


def test_returns_tldr_when_available():
    p = SemanticScholarSummaryProvider({"2301.00001": "Short TLDR."})
    summary, source = p.get_summary("2301.00001", "Long abstract...")
    assert summary == "Short TLDR."
    assert source == "semantic_scholar_tldr"


def test_falls_back_to_abstract():
    p = SemanticScholarSummaryProvider({})
    summary, source = p.get_summary("2301.00001", "Long abstract...")
    assert summary == "Long abstract..."
    assert source == "abstract"
