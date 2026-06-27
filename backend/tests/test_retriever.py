"""Tests for the RAG retriever's synchronous helpers."""

from app.rag.retriever import Retriever


class TestCalculateConfidence:
    def test_empty_results(self):
        retriever = Retriever(top_k=5)
        assert retriever.calculate_confidence([]) == 0.0

    def test_single_high_score(self):
        retriever = Retriever(top_k=5)
        results = [{"score": 0.95}]
        confidence = retriever.calculate_confidence(results)
        assert 0.0 < confidence <= 1.0

    def test_multiple_results(self):
        retriever = Retriever(top_k=5)
        results = [
            {"score": 0.9},
            {"score": 0.8},
            {"score": 0.7},
            {"score": 0.6},
            {"score": 0.5},
        ]
        confidence = retriever.calculate_confidence(results)
        assert 0.5 < confidence <= 1.0

    def test_low_scores(self):
        retriever = Retriever(top_k=5)
        results = [{"score": 0.1}]
        confidence = retriever.calculate_confidence(results)
        assert confidence < 0.5

    def test_full_coverage_boosts_confidence(self):
        retriever = Retriever(top_k=3)
        partial = [{"score": 0.8}]
        full = [{"score": 0.8}, {"score": 0.8}, {"score": 0.8}]
        c_partial = retriever.calculate_confidence(partial)
        c_full = retriever.calculate_confidence(full)
        assert c_full > c_partial

    def test_confidence_clamped_to_0_1(self):
        retriever = Retriever(top_k=1)
        results = [{"score": 1.0}]
        confidence = retriever.calculate_confidence(results)
        assert 0.0 <= confidence <= 1.0
