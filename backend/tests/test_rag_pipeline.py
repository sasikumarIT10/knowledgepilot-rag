"""Tests for RAG pipeline helper methods."""

from app.rag.rag_pipeline import RAGPipeline, RAGResponse
from app.schemas.chat import SourceCitation


class TestBuildCitations:
    def test_empty_chunks(self):
        pipeline = RAGPipeline()
        citations = pipeline._build_citations([])
        assert citations == []

    def test_single_chunk(self):
        pipeline = RAGPipeline()
        chunks = [
            {
                "id": "c1",
                "content": "Some content here.",
                "score": 0.9,
                "metadata": {
                    "document_id": "doc-1",
                    "document_name": "Report.pdf",
                    "page_number": 3,
                },
            }
        ]
        citations = pipeline._build_citations(chunks)
        assert len(citations) == 1
        assert isinstance(citations[0], SourceCitation)
        assert citations[0].document_id == "doc-1"
        assert citations[0].document_name == "Report.pdf"
        assert citations[0].page_number == 3
        assert citations[0].relevance_score == 0.9

    def test_content_truncated_at_500(self):
        pipeline = RAGPipeline()
        long_content = "x" * 1000
        chunks = [
            {
                "id": "c2",
                "content": long_content,
                "score": 0.5,
                "metadata": {"document_id": "d1"},
            }
        ]
        citations = pipeline._build_citations(chunks)
        assert len(citations[0].content) == 500

    def test_fallback_file_name(self):
        pipeline = RAGPipeline()
        chunks = [
            {
                "id": "c3",
                "content": "text",
                "score": 0.7,
                "metadata": {"file_name": "alt_name.txt"},
            }
        ]
        citations = pipeline._build_citations(chunks)
        assert citations[0].document_name == "alt_name.txt"

    def test_missing_metadata(self):
        pipeline = RAGPipeline()
        chunks = [
            {"id": "c4", "content": "text", "score": 0.6, "metadata": {}}
        ]
        citations = pipeline._build_citations(chunks)
        assert citations[0].document_name == "Unknown"
        assert citations[0].document_id == ""


class TestSplitMessagesForGemini:
    def test_basic_split(self):
        pipeline = RAGPipeline()
        messages = [
            {"role": "system", "content": "You are an assistant."},
            {"role": "user", "content": "Hello!"},
        ]
        system, user = pipeline._split_messages_for_gemini(messages)
        assert system == "You are an assistant."
        assert user == "Hello!"

    def test_assistant_message_appended(self):
        pipeline = RAGPipeline()
        messages = [
            {"role": "system", "content": "sys"},
            {"role": "user", "content": "hi"},
            {"role": "assistant", "content": "hello back"},
        ]
        system, user = pipeline._split_messages_for_gemini(messages)
        assert system == "sys"
        assert "hello back" in user

    def test_empty_messages(self):
        pipeline = RAGPipeline()
        system, user = pipeline._split_messages_for_gemini([])
        assert system == ""
        assert user == ""


class TestNoContextResponse:
    def test_returns_rag_response(self):
        import time
        pipeline = RAGPipeline()
        resp = pipeline._no_context_response(time.time())
        assert isinstance(resp, RAGResponse)
        assert resp.confidence_score == 0.0
        assert resp.model_used == "none"
        assert resp.sources == []
        assert resp.response_time_ms >= 0


class TestRAGResponse:
    def test_defaults(self):
        resp = RAGResponse(content="Answer text")
        assert resp.content == "Answer text"
        assert resp.sources == []
        assert resp.confidence_score == 0.0
        assert resp.prompt_tokens == 0
        assert resp.retrieved_chunks == []
